#!/usr/bin/env python3
"""Charged coefficient-±2 source step on the signed 3×3 connector obstruction.

Does not import predecessor checkers. Proof checks raise ValueError, so they
remain active under python -O. PYTHONOPTIMIZE is not required or set.
"""

from itertools import permutations, product
import hashlib


CANONICAL = (
    (1, 1, 1),
    (1, 1, -1),
    (1, -1, 0),
)

# Ross Richardson's published 14-query unit repair, replayed as the baseline.
UNIT_WORD = (
    ("B", 0, -1), ("B", 0, -1), ("A", 2, -1), ("B", 0, +1),
    ("B", 1, -1), ("A", 1, -1), ("A", 2, +1), ("B", 2, -1),
    ("A", 0, -1), ("B", 0, +1), ("B", 1, +1), ("A", 1, +1),
    ("B", 2, +1), ("A", 0, +1),
)

# The first two unit B0- calls become one double. Their intermediate vertex
# is not a readout, so the visited readout states are unchanged.
DOUBLE_WORD = (
    ("D", 0, -1), ("A", 2, -1), ("B", 0, +1),
    ("B", 1, -1), ("A", 1, -1), ("A", 2, +1), ("B", 2, -1),
    ("A", 0, -1), ("B", 0, +1), ("B", 1, +1), ("A", 1, +1),
    ("B", 2, +1), ("A", 0, +1),
)

UNIT_MOVES = ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def apply_map(state, operator, source, target, coefficient):
    require(coefficient != 0, "a zero coefficient is not an operation")
    for (origin, monomial), value in list(state[source].items()):
        key = (origin, (operator,) + monomial)
        updated = state[target].get(key, 0) + coefficient * value
        if updated:
            state[target][key] = updated
        else:
            state[target].pop(key, None)


def step(state, kind, index, sign):
    require(kind in ("A", "B", "D") and index in (0, 1, 2) and sign in (-1, 1),
            "operation outside the charged alphabet")
    if kind == "B":
        apply_map(state, "B" + str(index), index, 6, sign)
    elif kind == "D":
        # One application of B_index, added twice. Not the composition B then B.
        apply_map(state, "B" + str(index), index, 6, 2 * sign)
    else:
        apply_map(state, "A" + str(index), 6, 3 + index, sign)


def initial_state():
    return [{(i, ()): 1} for i in range(7)]


def replay(word, state=None):
    state = initial_state() if state is None else [dict(row) for row in state]
    for kind, index, sign in word:
        step(state, kind, index, sign)
    return state


def inverse_word(word):
    return tuple((kind, index, -sign) for kind, index, sign in reversed(word))


def wanted(matrix):
    state = initial_state()
    for i, row in enumerate(matrix):
        for j, coefficient in enumerate(row):
            require(coefficient in (-1, 0, 1), "matrix entry outside {-1,0,1}")
            if coefficient:
                state[3 + i][(j, ("A" + str(i), "B" + str(j)))] = coefficient
    return state


def charge(word):
    """Unfolded complete-call counts.

    A unit query pays one dispatch, one compute map, one uncompute map and one
    target addition. A double pays the same scratch protocol for one B map,
    plus a second addition of that same image. It does not recompute B on the
    forward pass and it is not a free scalar.
    """
    dispatches = computes = uncomputes = additions = 0
    for kind, index, sign in word:
        require(kind in ("A", "B", "D") and index in (0, 1, 2) and sign in (-1, 1),
                "operation outside the charged alphabet")
        dispatches += 1
        computes += 1
        uncomputes += 1
        additions += 2 if kind == "D" else 1
    return {
        "dispatches": dispatches,
        "compute_maps": computes,
        "uncompute_maps": uncomputes,
        "additions": additions,
    }


def coefficient_trace(word, modulus=None):
    q = [0, 0, 0]
    rows = [[0, 0, 0] for _ in range(3)]
    sign_sums = [0, 0, 0]
    for kind, index, sign in word:
        require(kind in ("A", "B", "D") and sign in (-1, 1), "bad trace operation")
        if kind == "B":
            q[index] += sign
        elif kind == "D":
            q[index] += 2 * sign
        else:
            sign_sums[index] += sign
            for column in range(3):
                rows[index][column] += sign * q[column]
        if modulus is not None:
            q = [value % modulus for value in q]
    if modulus is not None:
        rows = [[value % modulus for value in row] for row in rows]
        sign_sums = [value % modulus for value in sign_sums]
    return rows, q, sign_sums


def unit_difference_sets():
    found = []
    for order in permutations(UNIT_MOVES):
        q = [0, 0, 0]
        states = [(0, 0, 0)]
        for column, sign in order:
            q[column] += sign
            states.append(tuple(q))
        require(tuple(q) == (0, 0, 0), "unit path did not restore the connector")
        differences = set()
        for left in states:
            for right in states:
                differences.add(tuple(right[i] - left[i] for i in range(3)))
        found.append(differences)
    return found


def unit_realizable(matrix, difference_sets):
    rows = [tuple(row) for row in matrix]
    return any(all(row in differences for row in rows) for differences in difference_sets)


def transform(row_perm, col_perm, row_sign, col_sign):
    matrix = [[0, 0, 0] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            value = row_sign[i] * col_sign[j] * CANONICAL[i][j]
            matrix[row_perm[i]][col_perm[j]] = value
    word = []
    for kind, index, sign in DOUBLE_WORD:
        if kind in ("B", "D"):
            word.append((kind, col_perm[index], sign * col_sign[index]))
        else:
            word.append((kind, row_perm[index], sign * row_sign[index]))
    return tuple(tuple(row) for row in matrix), tuple(word)


def orbit():
    words = {}
    generated = 0
    for row_perm in permutations(range(3)):
        for col_perm in permutations(range(3)):
            for row_sign in product((-1, 1), repeat=3):
                for col_sign in product((-1, 1), repeat=3):
                    generated += 1
                    matrix, word = transform(row_perm, col_perm, row_sign, col_sign)
                    words.setdefault(matrix, word)
    require(generated == 2304, "signed permutation group has the wrong order")
    return words


def matvec(matrix, vector):
    return tuple(matrix[r][0] * vector[0] + matrix[r][1] * vector[1] for r in range(2))


def matmul(left, right):
    return tuple(
        tuple(sum(left[i][k] * right[k][j] for k in range(2)) for j in range(2))
        for i in range(2)
    )


def add(left, right, scale=1):
    return tuple(left[i] + scale * right[i] for i in range(2))


def numeric_replay(word, sources, outputs, connector, factors_b, factors_a):
    sources = [vector for vector in sources]
    outputs = [vector for vector in outputs]
    connector = connector
    for kind, index, sign in word:
        require(kind in ("A", "B", "D") and sign in (-1, 1), "bad numeric operation")
        if kind == "A":
            image = matvec(factors_a[index], connector)
            outputs[index] = add(outputs[index], image, sign)
        else:
            image = matvec(factors_b[index], sources[index])
            connector = add(connector, image, sign)
            if kind == "D":
                connector = add(connector, image, sign)
    return sources, outputs, connector


def check_numeric(word, matrix):
    factors_b = (
        ((1, 1), (0, 1)),
        ((1, 0), (1, 1)),
        ((0, 1), (1, 0)),
    )
    factors_a = (
        ((1, 2), (0, 1)),
        ((0, 1), (1, 1)),
        ((1, 1), (1, 0)),
    )
    require(matmul(factors_a[0], factors_b[1]) != matmul(factors_b[1], factors_a[0]),
            "numeric factors unexpectedly commute")
    sources = ((3, 1), (0, 2), (5, 7))
    outputs = ((4, 0), (1, 1), (8, 9))
    connector = (2, 6)
    final_sources, final_outputs, final_connector = numeric_replay(
        word, sources, outputs, connector, factors_b, factors_a)
    require(tuple(final_sources) == sources, "numeric source was modified")
    require(final_connector == connector, "numeric connector was not restored")
    for i, row in enumerate(matrix):
        expected = outputs[i]
        for j, coefficient in enumerate(row):
            if coefficient:
                image = matvec(factors_a[i], matvec(factors_b[j], sources[j]))
                expected = add(expected, image, coefficient)
        require(final_outputs[i] == expected, "numeric output row mismatch")
    restored = numeric_replay(
        inverse_word(word), final_sources, final_outputs, final_connector,
        factors_b, factors_a)
    require(restored == (list(sources), list(outputs), connector),
            "numeric inverse failed")


def expect_mismatch(word, matrix):
    rows, final_q, sign_sums = coefficient_trace(word)
    require(rows != [list(row) for row in matrix] or final_q != [0, 0, 0]
            or sign_sums != [0, 0, 0], "control word unexpectedly succeeded")


def reduced_matrix(matrix, modulus):
    return [[value % modulus for value in row] for row in matrix]


def main():
    require(coefficient_trace(UNIT_WORD)[0] == [list(row) for row in CANONICAL],
            "published unit repair does not realize the canonical matrix")
    require(replay(UNIT_WORD) == wanted(CANONICAL), "unit free-module replay failed")
    require(replay(inverse_word(UNIT_WORD), replay(UNIT_WORD)) == initial_state(),
            "unit inverse failed")
    unit_charge = charge(UNIT_WORD)
    require(unit_charge == {
        "dispatches": 14, "compute_maps": 14, "uncompute_maps": 14, "additions": 14,
    }, "unit charge changed")

    rows, final_q, sign_sums = coefficient_trace(DOUBLE_WORD)
    require(rows == [list(row) for row in CANONICAL], "double word missed the canonical matrix")
    require(final_q == [0, 0, 0] and sign_sums == [0, 0, 0],
            "double word left connector or readout dirt")
    require(replay(DOUBLE_WORD) == wanted(CANONICAL), "double free-module replay failed")
    require(replay(inverse_word(DOUBLE_WORD), replay(DOUBLE_WORD)) == initial_state(),
            "double inverse failed")
    double_charge = charge(DOUBLE_WORD)
    require(double_charge == {
        "dispatches": 13, "compute_maps": 13, "uncompute_maps": 13, "additions": 14,
    }, "double charge is not one saved query plus one extra addition")
    for key in ("dispatches", "compute_maps", "uncompute_maps"):
        require(double_charge[key] == unit_charge[key] - 1, "no strict saving in " + key)
    require(double_charge["additions"] == unit_charge["additions"],
            "addition count changed")
    require(charge((("D", 0, -1),))["compute_maps"] == 1, "double recomputed its map")
    free_dispatch = dict(double_charge)
    free_dispatch["dispatches"] = 0
    require(free_dispatch != double_charge, "a free dispatch was accepted")

    deleted = tuple(op for op in DOUBLE_WORD if op[0] != "D")
    expect_mismatch(deleted, CANONICAL)
    replaced = tuple(("B", 0, -1) if op[0] == "D" else op for op in DOUBLE_WORD)
    expect_mismatch(replaced, CANONICAL)
    try:
        step(initial_state(), "D", 0, 2)
    except ValueError as exc:
        require("outside the charged alphabet" in str(exc), "wrong rejection of coefficient 2 sign")
    else:
        raise ValueError("coefficient outside ±1 was accepted as a sign")
    try:
        step(initial_state(), "C", 0, 1)
    except ValueError as exc:
        require("outside the charged alphabet" in str(exc), "wrong rejection of a third kind")
    else:
        raise ValueError("an extra operation kind was accepted")

    f2_rows, f2_q, f2_signs = coefficient_trace(DOUBLE_WORD, modulus=2)
    require(f2_rows == reduced_matrix(CANONICAL, 2) and f2_q == [0, 0, 0],
            "characteristic-two specialization of this word changed")
    deleted_f2, deleted_q, _ = coefficient_trace(deleted, modulus=2)
    require(deleted_f2 == f2_rows and deleted_q == [0, 0, 0],
            "in characteristic two the double should be erasable")
    check_numeric(DOUBLE_WORD, CANONICAL)
    check_numeric(UNIT_WORD, CANONICAL)

    difference_sets = unit_difference_sets()
    require(len(difference_sets) == 720, "unit-path census is not 720")
    require(not unit_realizable(CANONICAL, difference_sets),
            "a 12-query unit word realizes the canonical matrix")

    words = orbit()
    require(len(words) == 288, "obstruction orbit is not 288 matrices")
    require(CANONICAL in words, "canonical matrix left its orbit")
    digest = hashlib.sha256(repr(sorted(words)).encode()).hexdigest()
    for matrix, word in words.items():
        require(all(any(entry % 2 for entry in (row[j] for row in matrix))
                    for j in range(3)), "orbit matrix missed an odd column")
        require(all(any(row) for row in matrix), "orbit matrix missed a row")
        require(len(word) == 13 and charge(word) == double_charge, "orbit word is not a 13-charge")
        require(not unit_realizable(matrix, difference_sets),
                "orbit matrix has a 12-query unit realization")
        traced, final_q, sign_sums = coefficient_trace(word)
        require(traced == [list(row) for row in matrix], "orbit coefficient trace failed")
        require(final_q == [0, 0, 0] and sign_sums == [0, 0, 0], "orbit dirt remained")
        require(replay(word) == wanted(matrix), "orbit free-module replay failed")
        require(replay(inverse_word(word), replay(word)) == initial_state(),
                "orbit inverse failed")

    print(
        "PASS_SIGNED_DOUBLE_SOURCE_STEP"
        " orbit=288 queries=13 unit_queries=14 paths=720"
        " dispatches=13 compute_maps=13 uncompute_maps=13 additions=14"
        " digest=" + digest
    )


if __name__ == "__main__":
    main()
