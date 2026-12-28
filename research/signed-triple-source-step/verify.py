#!/usr/bin/env python3
"""Charged coefficient-±3 source step on the signed 3×3 connector obstruction.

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

UNIT_WORD = (
    ("B", 0, -1), ("B", 0, -1), ("A", 2, -1), ("B", 0, +1),
    ("B", 1, -1), ("A", 1, -1), ("A", 2, +1), ("B", 2, -1),
    ("A", 0, -1), ("B", 0, +1), ("B", 1, +1), ("A", 1, +1),
    ("B", 2, +1), ("A", 0, +1),
)

# One triple on B0, three unit companions, two opposite units on B1 and B2.
# Source additions 10, six unit readouts, 16 additions and 14 dispatches.
TRIPLE_WORD = (
    ("A", 1, +1), ("T", 0, -1), ("B", 0, +1), ("A", 2, -1),
    ("B", 0, +1), ("B", 1, -1), ("A", 0, -1), ("A", 2, +1),
    ("B", 2, +1), ("A", 1, -1), ("B", 0, +1), ("B", 1, +1),
    ("A", 0, +1), ("B", 2, -1),
)

UNIT_PRICES = (4, 10, 16, 28, 40, 52)  # B0,B1,B2,A0,A1,A2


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
    require(kind in ("A", "B", "T") and index in (0, 1, 2) and sign in (-1, 1),
            "operation outside the charged alphabet")
    if kind == "B":
        apply_map(state, "B" + str(index), index, 6, sign)
    elif kind == "T":
        # One application of B_index, added three times. Not three recomputes.
        apply_map(state, "B" + str(index), index, 6, 3 * sign)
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
    target addition. A triple pays the same scratch protocol for one B map,
    plus two extra additions of that same image.
    """
    dispatches = computes = uncomputes = additions = 0
    triples = 0
    computes_by = [0, 0, 0, 0, 0, 0]
    for kind, index, sign in word:
        require(kind in ("A", "B", "T") and index in (0, 1, 2) and sign in (-1, 1),
                "operation outside the charged alphabet")
        dispatches += 1
        computes += 1
        uncomputes += 1
        if kind == "T":
            additions += 3
            triples += 1
            computes_by[index] += 1
        elif kind == "B":
            additions += 1
            computes_by[index] += 1
        else:
            additions += 1
            computes_by[3 + index] += 1
    leaves = sum(count * price for count, price in zip(computes_by, UNIT_PRICES))
    return {
        "dispatches": dispatches,
        "compute_maps": computes,
        "uncompute_maps": uncomputes,
        "additions": additions,
        "triples": triples,
        "leaves": leaves,
        "computes_by": tuple(computes_by),
    }


def coefficient_trace(word, modulus=None):
    q = [0, 0, 0]
    rows = [[0, 0, 0] for _ in range(3)]
    sign_sums = [0, 0, 0]
    for kind, index, sign in word:
        require(kind in ("A", "B", "T") and sign in (-1, 1), "bad trace operation")
        if kind == "B":
            q[index] += sign
        elif kind == "T":
            q[index] += 3 * sign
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


def unique_permutations(moves):
    seen = set()
    for seq in permutations(moves):
        if seq not in seen:
            seen.add(seq)
            yield seq


def walk_states(seq):
    q = [0, 0, 0]
    states = [(0, 0, 0)]
    for column, delta in seq:
        q[column] += delta
        states.append(tuple(q))
    return tuple(states), tuple(q)


def difference_set(states):
    found = set()
    for left in states:
        for right in states:
            found.add(tuple(right[k] - left[k] for k in range(3)))
    return found


def realizes_two_readouts(matrix, states):
    diffs = difference_set(states)
    return all(tuple(row) in diffs for row in matrix)


def shape_a_moves(column, sign):
    others = [j for j in range(3) if j != column]
    moves = [(column, 3 * sign)] + [(column, -sign)] * 3
    for other in others:
        moves.extend([(other, 1), (other, -1)])
    return tuple(moves)


def shape_b_moves(column):
    others = [j for j in range(3) if j != column]
    moves = [(column, 3), (column, -3)]
    for other in others:
        moves.extend([(other, 1), (other, -1)])
    return tuple(moves)


def census_shape_a():
    hits = []
    sequences = 0
    by_column = [0, 0, 0]
    for column in range(3):
        for sign in (-1, 1):
            for seq in unique_permutations(shape_a_moves(column, sign)):
                sequences += 1
                states, final = walk_states(seq)
                require(final == (0, 0, 0), "shape-A walk did not restore")
                if realizes_two_readouts(CANONICAL, states):
                    hits.append(seq)
                    by_column[column] += 1
    return sequences, hits, tuple(by_column)


def census_shape_a_independent():
    """Remaining-count recursion, not stored multiset permutations."""
    hits = 0
    sequences = 0

    def visit(remaining, q, states, column, sign):
        nonlocal hits, sequences
        if sum(remaining) == 0:
            sequences += 1
            require(tuple(q) == (0, 0, 0), "independent walk did not restore")
            if realizes_two_readouts(CANONICAL, states):
                hits += 1
            return
        for index, left in enumerate(remaining):
            if left == 0:
                continue
            # Decode move index: 0 = triple, 1 = companion units,
            # then two unit signs on each other column.
            if index == 0:
                delta_col, delta = column, 3 * sign
            elif index == 1:
                delta_col, delta = column, -sign
            else:
                other = [j for j in range(3) if j != column][(index - 2) // 2]
                delta = 1 if (index - 2) % 2 == 0 else -1
                delta_col = other
            nxt = list(remaining)
            nxt[index] -= 1
            nq = list(q)
            nq[delta_col] += delta
            visit(nxt, nq, states + (tuple(nq),), column, sign)

    for column in range(3):
        for sign in (-1, 1):
            # remaining: triple, companions, then + and - on the two other columns
            visit([1, 3, 1, 1, 1, 1], [0, 0, 0], ((0, 0, 0),), column, sign)
    return sequences, hits


def census_shape_b():
    hits = 0
    sequences = 0
    for column in range(3):
        for seq in unique_permutations(shape_b_moves(column)):
            sequences += 1
            states, final = walk_states(seq)
            require(final == (0, 0, 0), "shape-B walk did not restore")
            if realizes_two_readouts(CANONICAL, states):
                hits += 1
    return sequences, hits


def unit_paths():
    completed = []

    def visit(counts, first, q, states):
        if sum(counts) == 6:
            require(tuple(q) == (0, 0, 0), "unit path did not close")
            completed.append(tuple(states))
            return
        for column in range(3):
            if counts[column] == 2:
                continue
            signs = (-1, 1) if counts[column] == 0 else (-first[column],)
            for sign in signs:
                nxt_counts = list(counts)
                nxt_first = list(first)
                if nxt_counts[column] == 0:
                    nxt_first[column] = sign
                nxt_counts[column] += 1
                nq = list(q)
                nq[column] += sign
                visit(nxt_counts, nxt_first, nq, states + (tuple(nq),))

    visit([0, 0, 0], [0, 0, 0], [0, 0, 0], ((0, 0, 0),))
    require(len(completed) == 720, "unit-path census is not 720")
    return completed


def transform(row_perm, col_perm, row_sign, col_sign):
    matrix = [[0, 0, 0] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            matrix[row_perm[i]][col_perm[j]] = (
                row_sign[i] * col_sign[j] * CANONICAL[i][j]
            )
    word = []
    for kind, index, sign in TRIPLE_WORD:
        if kind in ("B", "T"):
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
        require(kind in ("A", "B", "T") and sign in (-1, 1), "bad numeric operation")
        if kind == "A":
            image = matvec(factors_a[index], connector)
            outputs[index] = add(outputs[index], image, sign)
        else:
            image = matvec(factors_b[index], sources[index])
            repeats = 3 if kind == "T" else 1
            for _ in range(repeats):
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
    require(unit_charge["dispatches"] == 14 and unit_charge["additions"] == 14
            and unit_charge["leaves"] == 308, "unit charge changed")

    rows, final_q, sign_sums = coefficient_trace(TRIPLE_WORD)
    require(rows == [list(row) for row in CANONICAL], "triple word missed the canonical matrix")
    require(final_q == [0, 0, 0] and sign_sums == [0, 0, 0],
            "triple word left connector or readout dirt")
    require(replay(TRIPLE_WORD) == wanted(CANONICAL), "triple free-module replay failed")
    require(replay(inverse_word(TRIPLE_WORD), replay(TRIPLE_WORD)) == initial_state(),
            "triple inverse failed")
    triple_charge = charge(TRIPLE_WORD)
    require(triple_charge == {
        "dispatches": 14,
        "compute_maps": 14,
        "uncompute_maps": 14,
        "additions": 16,
        "triples": 1,
        "leaves": 308,
        "computes_by": (4, 2, 2, 2, 2, 2),
    }, "triple charge is not the 16-addition / 308-leaf witness")
    require(triple_charge["additions"] > unit_charge["additions"],
            "triple witness did not raise the addition bill")
    require(charge((("T", 0, -1),))["compute_maps"] == 1, "triple recomputed its map")
    require(charge((("T", 0, -1),))["additions"] == 3, "triple addition charge changed")

    deleted = tuple(op for op in TRIPLE_WORD if op[0] != "T")
    expect_mismatch(deleted, CANONICAL)
    replaced = tuple(("B", 0, -1) if op[0] == "T" else op for op in TRIPLE_WORD)
    expect_mismatch(replaced, CANONICAL)
    flipped = tuple((kind, index, -sign) if kind == "T" else (kind, index, sign)
                    for kind, index, sign in TRIPLE_WORD)
    expect_mismatch(flipped, CANONICAL)
    two_companions = []
    dropped = 0
    for op in TRIPLE_WORD:
        if op == ("B", 0, +1) and dropped < 1:
            dropped += 1
            continue
        two_companions.append(op)
    expect_mismatch(tuple(two_companions), CANONICAL)

    try:
        step(initial_state(), "T", 0, 2)
    except ValueError as exc:
        require("outside the charged alphabet" in str(exc), "wrong rejection of a non-sign")
    else:
        raise ValueError("coefficient outside ±1 was accepted as a sign")
    try:
        step(initial_state(), "D", 0, 1)
    except ValueError as exc:
        require("outside the charged alphabet" in str(exc), "wrong rejection of a ±2 step")
    else:
        raise ValueError("a coefficient-±2 source step was accepted")

    f3_rows, f3_q, _ = coefficient_trace(TRIPLE_WORD, modulus=3)
    require(f3_q == [0, 0, 0], "characteristic-three connector residue changed")
    deleted_f3, deleted_q, _ = coefficient_trace(deleted, modulus=3)
    require(deleted_f3 == f3_rows and deleted_q == [0, 0, 0],
            "in characteristic three the triple should be erasable")
    require(f3_rows == reduced_matrix(CANONICAL, 3),
            "characteristic-three residue of the witness changed")
    check_numeric(TRIPLE_WORD, CANONICAL)
    check_numeric(UNIT_WORD, CANONICAL)

    unit = unit_paths()
    require(not any(realizes_two_readouts(CANONICAL, states) for states in unit),
            "a 12-query unit word realizes the canonical matrix")

    sequences_a, hits_a, by_column = census_shape_a()
    require(sequences_a == 40320, "shape-A census is not 40320")
    require(len(hits_a) == 2432, "shape-A hit count changed")
    require(by_column == (960, 960, 512), "shape-A column split changed")
    independent_seq, independent_hits = census_shape_a_independent()
    require(independent_seq == sequences_a and independent_hits == len(hits_a),
            "independent shape-A census disagreed")
    sequences_b, hits_b = census_shape_b()
    require(sequences_b == 2160 and hits_b == 0, "shape-B census changed")

    digest = hashlib.sha256(repr(sorted(hits_a)).encode()).hexdigest()

    words = orbit()
    require(len(words) == 288, "obstruction orbit is not 288 matrices")
    require(CANONICAL in words, "canonical matrix left its orbit")
    orbit_digest = hashlib.sha256(repr(sorted(words)).encode()).hexdigest()
    unit_sets = [difference_set(states) for states in unit]
    for matrix, word in words.items():
        require(all(any(entry % 2 for entry in (row[j] for row in matrix))
                    for j in range(3)), "orbit matrix missed an odd column")
        require(all(any(row) for row in matrix), "orbit matrix missed a row")
        require(len(word) == 14 and charge(word)["additions"] == 16,
                "orbit word is not a 16-addition charge")
        require(not any(all(tuple(row) in diffs for row in matrix) for diffs in unit_sets),
                "orbit matrix has a 12-query unit realization")
        traced, q_end, signs = coefficient_trace(word)
        require(traced == [list(row) for row in matrix], "orbit coefficient trace failed")
        require(q_end == [0, 0, 0] and signs == [0, 0, 0], "orbit dirt remained")
        require(replay(word) == wanted(matrix), "orbit free-module replay failed")
        require(replay(inverse_word(word), replay(word)) == initial_state(),
                "orbit inverse failed")

    print(
        "PASS_SIGNED_TRIPLE_SOURCE_STEP"
        " orbit=288 paths=720 shape_a=40320 hits=2432 by_column=960,960,512"
        " shape_b=2160 shape_b_hits=0 additions=16 dispatches=14"
        " unit_additions=14 leaves=308 unit_leaves=308 floor=16"
        " digest=" + digest +
        " orbit_digest=" + orbit_digest +
        " kappa=836330098538459/500000000000000000 no_new_kappa"
    )


if __name__ == "__main__":
    main()
