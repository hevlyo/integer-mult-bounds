#!/usr/bin/env python3
"""Independent checker for a charged coefficient-±3 readout.

Does not import the signed-connector predecessor or any other research package.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent

CANON = ((1, 1, 1), (1, 1, -1), (1, -1, 0))
UNIT_WORD = (
    ("B", 0, -1), ("B", 0, -1), ("A", 2, -1), ("B", 0, 1), ("B", 1, -1),
    ("A", 1, -1), ("A", 2, 1), ("B", 2, -1), ("A", 0, -1), ("B", 0, 1),
    ("B", 1, 1), ("A", 1, 1), ("B", 2, 1), ("A", 0, 1),
)
TRIPLE_WORD = (
    ("T", 0, 1), ("B", 0, -1), ("A", 2, -1), ("B", 1, -1), ("A", 0, -1),
    ("A", 1, -1), ("B", 0, 1), ("A", 2, 1), ("B", 1, 1), ("B", 2, -1),
    ("A", 0, -1), ("A", 1, 1), ("B", 2, 1), ("A", 0, -1),
)
LEAF_PRICES = (4, 10, 16, 28, 40, 52)  # B0,B1,B2,A0,A1,A2
EXPECTED_COVERS = 192
EXPECTED_BY_OUTPUT = (72, 72, 48)
EXPECTED_TRIPLE_ROWS = (600, 600, 672)
EXPECTED_DIGEST = "a2877a0f6be654685fcbf05730efbdb3f734225bd11cce640fe3eb53106a44b3"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def add_scaled(target, source_row, scale):
    for key, coefficient in source_row.items():
        value = target.get(key, 0) + scale * coefficient
        if value:
            target[key] = value
        else:
            target.pop(key, None)


def inputs(n=7):
    return [{(i, ()): 1} for i in range(n)]


def apply_query(state, kind, index, sign):
    require(kind in ("A", "B", "T") and type(index) is int and 0 <= index < 3,
            "invalid query")
    require(sign in (-1, 1), "invalid sign")
    if kind == "B":
        source, target, scale = index, 6, sign
        operator = "B" + str(index)
    elif kind == "A":
        source, target, scale = 6, index + 3, sign
        operator = "A" + str(index)
    else:
        source, target, scale = 6, index + 3, 3 * sign
        operator = "A" + str(index)
    increment = {}
    for (origin, monomial), coefficient in state[source].items():
        increment[(origin, (operator,) + monomial)] = coefficient
    add_scaled(state[target], increment, scale)


def replay(word, state=None):
    state = inputs() if state is None else [dict(row) for row in state]
    for kind, index, sign in word:
        apply_query(state, kind, index, sign)
    return state


def reverse_word(word):
    return tuple((kind, index, -sign) for kind, index, sign in reversed(word))


def wanted(rows):
    state = inputs()
    for i, row in enumerate(rows):
        for j, coefficient in enumerate(row):
            if coefficient:
                state[i + 3][(j, ("A" + str(i), "B" + str(j)))] = coefficient
    return state


def check_word(rows, word):
    actual = replay(word)
    require(actual == wanted(rows), "wrong complete free-operator map")
    require(replay(reverse_word(word), actual) == inputs(), "wrong inverse")


def source_states(moves):
    states = [(0, 0, 0)]
    q = [0, 0, 0]
    counts = [0, 0, 0]
    first = [0, 0, 0]
    for j, sign in moves:
        require(sign in (-1, 1) and 0 <= j < 3, "invalid source move")
        if counts[j] == 0:
            first[j] = sign
        else:
            require(counts[j] == 1 and sign == -first[j], "source signs must oppose")
        counts[j] += 1
        q[j] += sign
        states.append(tuple(q))
    require(counts == [2, 2, 2] and tuple(q) == (0, 0, 0), "source path did not close")
    return tuple(states)


def enumerate_paths_dfs():
    completed = []

    def visit(counts, first, q, moves):
        if sum(counts) == 6:
            require(q == (0, 0, 0), "dfs path did not close")
            completed.append(tuple(moves))
            return
        for j in range(3):
            if counts[j] == 2:
                continue
            signs = (-1, 1) if counts[j] == 0 else (-first[j],)
            for sign in signs:
                c, f, r = list(counts), list(first), list(q)
                if c[j] == 0:
                    f[j] = sign
                c[j] += 1
                r[j] += sign
                visit(c, f, tuple(r), moves + [(j, sign)])

    visit([0, 0, 0], [0, 0, 0], (0, 0, 0), [])
    require(len(completed) == len(set(completed)) == 720, "dfs census is not 720 paths")
    return completed


def enumerate_paths_perm():
    completed = []
    for labels in set(itertools.permutations((0, 0, 1, 1, 2, 2))):
        for first_signs in itertools.product((-1, 1), repeat=3):
            seen = [0, 0, 0]
            moves = []
            q = [0, 0, 0]
            ok = True
            for j in labels:
                sign = first_signs[j] if seen[j] == 0 else -first_signs[j]
                seen[j] += 1
                q[j] += sign
                moves.append((j, sign))
            if tuple(q) != (0, 0, 0) or seen != [2, 2, 2]:
                ok = False
            if ok:
                completed.append(tuple(moves))
    require(len(completed) == len(set(completed)) == 720, "perm census is not 720 paths")
    return completed


def unit_realizes(states, row):
    wanted_row = tuple(row)
    opposite = tuple(-x for x in wanted_row)
    for start in states:
        for end in states:
            delta = tuple(end[j] - start[j] for j in range(3))
            if delta == wanted_row or delta == opposite:
                return True
    return False


def triple_realizes(states, row):
    wanted_row = tuple(row)
    opposite = tuple(-x for x in wanted_row)
    for hub in states:
        for a in states:
            for b in states:
                for c in states:
                    got = tuple(3 * hub[j] - a[j] - b[j] - c[j] for j in range(3))
                    if got == wanted_row or got == opposite:
                        return True
    return False


def additions(word):
    total = 0
    for kind, _index, _sign in word:
        total += 3 if kind == "T" else 1
    return total


def dispatches(word):
    return len(word)


def leaf_bill(word):
    computes = [0, 0, 0, 0, 0, 0]
    for kind, index, _sign in word:
        slot = index if kind == "B" else index + 3
        computes[slot] += 1
    return sum(n * p for n, p in zip(computes, LEAF_PRICES)), computes


def transform_matrix_and_word(rows, word, rp, cp, signs):
    matrix = tuple(
        tuple(rows[rp[i]][cp[j]] * signs[i] * signs[3 + j] for j in range(3))
        for i in range(3)
    )
    out = []
    for kind, index, sign in word:
        perm, offset = (rp, 0) if kind in ("A", "T") else (cp, 3)
        new = perm.index(index)
        out.append((kind, new, sign * signs[offset + new]))
    return matrix, tuple(out)


def orbit_words(rows, word):
    result = {}
    for rp in itertools.permutations(range(3)):
        for cp in itertools.permutations(range(3)):
            for signs in itertools.product((-1, 1), repeat=6):
                matrix, transformed = transform_matrix_and_word(rows, word, rp, cp, signs)
                result.setdefault(matrix, transformed)
    return result


def dense_execute(word, matrices, data, modulus=None):
    data = [list(v) for v in data]
    if modulus is not None:
        data = [[x % modulus for x in row] for row in data]

    def matvec(matrix, vector):
        return [sum(a * b for a, b in zip(row, vector)) for row in matrix]

    def norm(vector):
        return vector if modulus is None else [x % modulus for x in vector]

    for kind, index, sign in word:
        if kind == "B":
            source, target, scale, op = index, 6, sign, index
        elif kind == "A":
            source, target, scale, op = 6, index + 3, sign, index + 3
        else:
            source, target, scale, op = 6, index + 3, 3 * sign, index + 3
        value = matvec(matrices[op], data[source])
        data[target] = norm([a + scale * b for a, b in zip(data[target], value)])
    return data


def dense_wanted(rows, matrices, data, modulus=None):
    data = [list(v) for v in data]
    if modulus is not None:
        data = [[x % modulus for x in row] for row in data]
    for i, row in enumerate(rows):
        acc = [0] * len(data[0])
        for j, coefficient in enumerate(row):
            if not coefficient:
                continue
            source = [sum(a * b for a, b in zip(col, data[j])) for col in matrices[j]]
            imaged = [sum(a * b for a, b in zip(col, source)) for col in matrices[i + 3]]
            acc = [x + coefficient * y for x, y in zip(acc, imaged)]
        data[i + 3] = [x + y for x, y in zip(data[i + 3], acc)]
        if modulus is not None:
            data[i + 3] = [x % modulus for x in data[i + 3]]
    return data


def random_matrices(rng, size):
    return [[[rng.randrange(-2, 3) for _ in range(size)] for _ in range(size)]
            for _ in range(6)]


def random_data(rng, size):
    return [[rng.randrange(-3, 4) for _ in range(size)] for _ in range(7)]


def expect_failure(fn, message):
    try:
        fn()
    except ValueError:
        return
    raise ValueError("control did not fail: " + message)


def census():
    dfs = enumerate_paths_dfs()
    perm = enumerate_paths_perm()
    require(set(dfs) == set(perm), "path generators disagree")
    unit_covers = 0
    triple_rows = [0, 0, 0]
    covers = []
    by_output = [0, 0, 0]
    both = 0
    for moves in dfs:
        states = source_states(moves)
        units = [unit_realizes(states, row) for row in CANON]
        triples = [triple_realizes(states, row) for row in CANON]
        if all(units):
            unit_covers += 1
        for i in range(3):
            if triples[i]:
                triple_rows[i] += 1
        owners = [i for i in range(3) if triples[i] and all(units[k] for k in range(3) if k != i)]
        if owners:
            covers.append((moves, tuple(owners)))
            if len(owners) > 1:
                both += 1
            for i in owners:
                by_output[i] += 1
    require(unit_covers == 0, "a 12-addition unit path covered the obstruction")
    require(tuple(triple_rows) == EXPECTED_TRIPLE_ROWS, "triple-row census drifted")
    require(len(covers) == EXPECTED_COVERS, "cover count drifted")
    require(tuple(by_output) == EXPECTED_BY_OUTPUT, "per-output cover count drifted")
    require(both == 0, "a covering path admitted two triple slots")
    digest = hashlib.sha256(
        json.dumps([[list(map(list, moves)), list(owners)] for moves, owners in
                    sorted(covers)], separators=(",", ":")).encode()
    ).hexdigest()
    require(digest == EXPECTED_DIGEST, "cover digest drifted")
    return {
        "paths": 720,
        "unit_covers": unit_covers,
        "triple_rows": triple_rows,
        "covers": len(covers),
        "by_output": by_output,
        "digest": digest,
        "witness_path": covers[0][0],
    }


def count_shape_floor():
    # Unit sources restore only with even counts, at least two per nonzero column,
    # so source additions are at least 6. Dirt cancellation on a row that uses one
    # ±3 readout needs at least three unit companions, hence six additions there.
    cheaper_than_unit = []
    cheaper_than_triple = []
    for triples in range(0, 4):
        min_units = 6 if triples == 0 else (7 if triples == 1 else 3 * triples)
        for unit_reads in range(min_units, 16):
            total = 6 + 3 * triples + unit_reads
            if total < 14:
                cheaper_than_unit.append((triples, unit_reads, total))
            if triples >= 1 and total < 16:
                cheaper_than_triple.append((triples, unit_reads, total))
    require(cheaper_than_unit == [(0, 6, 12), (0, 7, 13)],
            "unexpected sub-14 count shapes: " + repr(cheaper_than_unit))
    require(cheaper_than_triple == [],
            "a triple-using shape beat 16 additions: " + repr(cheaper_than_triple))
    return 16


def one_source_control():
    unit = (("B", 0, 1), ("A", 0, 1), ("B", 0, -1), ("A", 0, -1))
    rows = ((1, 0, 0), (0, 0, 0), (0, 0, 0))
    check_word(rows, unit)
    require(additions(unit) == 4 and dispatches(unit) == 4, "one-source unit ledger")
    restored = (("B", 0, 1), ("T", 0, 1), ("A", 0, -1), ("A", 0, -1),
                ("B", 0, -1), ("A", 0, -1))
    check_word(rows, restored)
    require(additions(restored) == 8 and additions(restored) > additions(unit),
            "one-source triple should be legal and strictly costlier")
    lone = (("T", 0, 1),)
    expect_failure(lambda: check_word(rows, lone), "lone triple")
    require(additions(unit) < 3 + 3, "one-source triple cannot beat four additions")
    return {"unit_additions": 4, "triple_additions": 8, "triple_row_floor": 6}


def controls():
    check_word(CANON, UNIT_WORD)
    check_word(CANON, TRIPLE_WORD)
    dropped = tuple(op for op in TRIPLE_WORD if op != ("T", 0, 1))
    expect_failure(lambda: check_word(CANON, dropped), "deleted triple")
    flipped = tuple((k, i, -s if k == "T" else s) for k, i, s in TRIPLE_WORD)
    expect_failure(lambda: check_word(CANON, flipped), "flipped triple")
    two_companions = tuple(
        op for i, op in enumerate(TRIPLE_WORD) if not (op == ("A", 0, -1) and i == 13)
    )
    expect_failure(lambda: check_word(CANON, two_companions), "two companions")
    doubled_as_triple = tuple(("T", i, s) if (k, i) == ("A", 0) else (k, i, s)
                              for k, i, s in UNIT_WORD)
    expect_failure(lambda: check_word(CANON, doubled_as_triple), "unit word relabelled")
    return 6


def dense_checks():
    rng = random.Random(53)
    cases = 0
    for size in (1, 2):
        for _ in range(8):
            matrices = random_matrices(rng, size)
            data = random_data(rng, size)
            got = dense_execute(TRIPLE_WORD, matrices, data)
            want = dense_wanted(CANON, matrices, data)
            require(got == want, "dense dirty replay failed")
            restored = dense_execute(reverse_word(TRIPLE_WORD), matrices, got)
            require(restored == data, "dense inverse failed")
            cases += 1
            dropped = tuple(op for op in TRIPLE_WORD if op != ("T", 0, 1))
            want3 = dense_wanted(CANON, matrices, data, modulus=3)
            full_mod3 = dense_execute(TRIPLE_WORD, matrices, data, modulus=3)
            require(full_mod3 == want3, "full word failed in characteristic three")
    witness_matrices = [[[1 if r == c else 0 for c in range(1)] for r in range(1)]
                        for _ in range(6)]
    witness_data = [[1], [1], [1], [0], [0], [0], [1]]
    dropped = tuple(op for op in TRIPLE_WORD if op != ("T", 0, 1))
    dropped_z = dense_execute(dropped, witness_matrices, witness_data)
    want_z = dense_wanted(CANON, witness_matrices, witness_data)
    require(dropped_z != want_z, "deleted triple still matched over Z")
    require(dropped_z[3] != want_z[3], "deleted triple left no integer dirt")
    dropped_mod3 = dense_execute(dropped, witness_matrices, witness_data, modulus=3)
    want3 = dense_wanted(CANON, witness_matrices, witness_data, modulus=3)
    require(dropped_mod3 == want3,
            "characteristic-three collapse of the deleted-triple word failed")
    return cases


def selected_kappa_unchanged():
    record = json.loads((REPO / "certificates/selected-result.json").read_text())
    require(record["kappa"] == "836330098538459/500000000000000000",
            "selected kappa changed")
    return record["kappa"]


def main():
    check_word(CANON, UNIT_WORD)
    check_word(CANON, TRIPLE_WORD)
    require(additions(UNIT_WORD) == 14 and dispatches(UNIT_WORD) == 14, "unit ledger")
    require(additions(TRIPLE_WORD) == 16 and dispatches(TRIPLE_WORD) == 14, "triple ledger")
    unit_leaves, unit_computes = leaf_bill(UNIT_WORD)
    triple_leaves, triple_computes = leaf_bill(TRIPLE_WORD)
    require(unit_leaves == 308, "unit leaf bill")
    require(triple_leaves == 356, "triple leaf bill")
    require(unit_computes == [4, 2, 2, 2, 2, 2], "unit computes")
    require(triple_computes == [2, 2, 2, 4, 2, 2], "triple computes")
    floor = count_shape_floor()
    report = census()
    family = orbit_words(CANON, TRIPLE_WORD)
    require(len(family) == 288, "orbit size")
    for matrix, word in family.items():
        check_word(matrix, word)
        require(additions(word) == 16, "orbit addition bill")
    n_controls = controls()
    one = one_source_control()
    dense = dense_checks()
    kappa = selected_kappa_unchanged()
    print(
        "PASS_SIGNED_TRIPLE_READOUT "
        f"paths={report['paths']} covers={report['covers']} "
        f"by_output={','.join(map(str, report['by_output']))} "
        f"triple_rows={','.join(map(str, report['triple_rows']))} "
        f"additions=16 dispatches=14 unit_additions=14 leaves={triple_leaves} "
        f"unit_leaves={unit_leaves} floor={floor} orbit={len(family)} "
        f"dense={dense} controls={n_controls} digest={report['digest']} "
        f"kappa={kappa} no_new_kappa"
    )


if __name__ == "__main__":
    main()
