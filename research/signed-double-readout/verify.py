#!/usr/bin/env python3
"""Doubled readout on the signed 3x3 connector obstruction.

Imports neither the predecessor verifier nor its generator. Python 3.10+ and
the standard library suffice. Leaves PYTHONOPTIMIZE unset.
"""
import hashlib
import itertools
from pathlib import Path

ROOT = Path(__file__).resolve().parent

CANON = ((1, 1, 1), (1, 1, -1), (1, -1, 0))
PRICES = (4, 10, 16, 28, 40, 52)  # B0, B1, B2, A0, A1, A2
WITNESS = (
    ("R", 0, 1),
    ("B", 0, -1),
    ("A", 2, -1),
    ("B", 1, -1),
    ("A", 0, -1),
    ("A", 1, -1),
    ("B", 0, 1),
    ("A", 2, 1),
    ("B", 1, 1),
    ("B", 2, -1),
    ("A", 0, -1),
    ("A", 1, 1),
    ("B", 2, 1),
)
UNIT14 = (
    ("B", 0, -1), ("B", 0, -1), ("A", 2, -1), ("B", 0, 1), ("B", 1, -1),
    ("A", 1, -1), ("A", 2, 1), ("B", 2, -1), ("A", 0, -1), ("B", 0, 1),
    ("B", 1, 1), ("A", 1, 1), ("B", 2, 1), ("A", 0, 1),
)
COVER_DIGEST = "bbeff2d1e327435db64934be224f1d6a1e198551cb0b9d8c019affd62d5348f1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def paths_by_multiset():
    found = {}
    sequences = set(itertools.permutations((0, 0, 1, 1, 2, 2)))
    for sequence in sequences:
        for signs in itertools.product((-1, 1), repeat=3):
            state = (0, 0, 0)
            states = [state]
            moves = []
            used = [0, 0, 0]
            for source in sequence:
                sign = signs[source] if used[source] == 0 else -signs[source]
                used[source] += 1
                state = tuple(state[k] + (sign if k == source else 0) for k in range(3))
                states.append(state)
                moves.append((source, sign))
            if state == (0, 0, 0):
                found[tuple(moves)] = tuple(states)
    return found


def paths_by_dfs():
    found = {}

    def visit(counts, first, state, states, moves):
        if sum(counts) == 6:
            require(state == (0, 0, 0), "DFS source path did not close")
            found[tuple(moves)] = tuple(states)
            return
        for source in range(3):
            if counts[source] == 2:
                continue
            signs = (-1, 1) if counts[source] == 0 else (-first[source],)
            for sign in signs:
                next_counts = list(counts)
                next_first = list(first)
                if next_counts[source] == 0:
                    next_first[source] = sign
                next_counts[source] += 1
                successor = tuple(
                    state[k] + (sign if k == source else 0) for k in range(3))
                visit(next_counts, next_first, successor,
                      states + [successor], moves + [(source, sign)])

    visit([0, 0, 0], [0, 0, 0], (0, 0, 0), [(0, 0, 0)], [])
    return found


def unit_differences(states):
    found = set()
    for start in range(7):
        for end in range(7):
            found.add(tuple(states[end][k] - states[start][k] for k in range(3)))
    return found


def triple_rows(states):
    """Rows realizable by one coefficient ±2 and two units whose coefficients sum to 0."""
    found = [set() for _ in range(3)]
    for anchor, left, right in itertools.product(range(7), repeat=3):
        base = tuple(
            2 * states[anchor][k] - states[left][k] - states[right][k]
            for k in range(3))
        for scale, vector in ((1, base), (-1, tuple(-item for item in base))):
            for row in range(3):
                if vector == CANON[row]:
                    found[row].add((scale, anchor, left, right))
    return found


def classify(paths):
    unit_hits = []
    covers = []
    by_output = [[] for _ in range(3)]
    for moves, states in paths.items():
        differences = unit_differences(states)
        if all(row in differences for row in CANON):
            unit_hits.append(moves)
        triples = triple_rows(states)
        admitted = [
            row for row in range(3)
            if triples[row] and all(CANON[other] in differences for other in range(3) if other != row)
        ]
        if admitted:
            covers.append(moves)
            for row in admitted:
                by_output[row].append(moves)
    return unit_hits, covers, by_output


def cover_digest(moves):
    blob = "\n".join(
        ",".join(f"{source}:{sign}" for source, sign in word)
        for word in sorted(moves))
    return hashlib.sha256(blob.encode()).hexdigest()


def inputs(width=7):
    return [{(index, ()): 1} for index in range(width)]


def reduce(value, modulus):
    if modulus is None:
        return value
    return value % modulus


def shear(state, operator, source, target, sign, modulus=None):
    require(source != target, "aliased shear ports")
    for (origin, monomial), coefficient in list(state[source].items()):
        key = (origin, (operator,) + monomial)
        value = reduce(state[target].get(key, 0) + sign * coefficient, modulus)
        if value:
            state[target][key] = value
        else:
            state[target].pop(key, None)


def apply(word, state=None, modulus=None):
    state = inputs() if state is None else [dict(row) for row in state]
    for kind, index, sign in word:
        require(kind in ("A", "B", "R") and index in (0, 1, 2) and sign in (-1, 1),
                "invalid query")
        if kind == "B":
            shear(state, "B" + str(index), index, 6, sign, modulus)
        else:
            # R is the same image added twice: one computed monomial, two additions.
            repeats = 2 if kind == "R" else 1
            for _ in range(repeats):
                shear(state, "A" + str(index), 6, index + 3, sign, modulus)
    return state


def wanted(rows, modulus=None):
    state = inputs()
    for output, row in enumerate(rows):
        for source, coefficient in enumerate(row):
            if coefficient:
                key = (source, ("A" + str(output), "B" + str(source)))
                value = reduce(coefficient, modulus)
                if value:
                    state[output + 3][key] = value
    return state


def inverse(word):
    return tuple((kind, index, -sign) for kind, index, sign in reversed(word))


def ledger(word):
    dispatches = computes = uncomputes = additions = 0
    for kind, _index, _sign in word:
        dispatches += 1
        computes += 1
        uncomputes += 1
        additions += 2 if kind == "R" else 1
    return dispatches, computes, uncomputes, additions


def leaves(word):
    total = 0
    for kind, index, _sign in word:
        slot = index if kind == "B" else 3 + index
        total += PRICES[slot]
    return total


def expand_double(word):
    expanded = []
    for kind, index, sign in word:
        if kind == "R":
            expanded.extend((("A", index, sign), ("A", index, sign)))
        else:
            expanded.append((kind, index, sign))
    return tuple(expanded)


def conjugate(word, row_perm, column_perm, signs):
    converted = []
    for kind, index, sign in word:
        if kind == "B":
            image = column_perm.index(index)
            converted.append((kind, image, sign * signs[3 + image]))
        else:
            image = row_perm.index(index)
            converted.append((kind, image, sign * signs[image]))
    return tuple(converted), tuple(
        tuple(CANON[row_perm[i]][column_perm[j]] * signs[i] * signs[3 + j]
              for j in range(3))
        for i in range(3))


def shape_scan():
    """Necessary count shapes. The all-twos unit shape is separated, not accepted."""
    minimum_dispatch = None
    minimum_additions = None
    minimum_double_leaves = None
    unit_leaves = None
    for counts in itertools.product((2, 4, 6, 8), repeat=3):
        for units in itertools.product((2, 4, 6), repeat=3):
            for doubles in itertools.product((0, 1, 2), repeat=3):
                dispatches = sum(counts) + sum(units) + sum(doubles)
                additions = sum(counts) + sum(units) + 2 * sum(doubles)
                leaf = sum(count * price for count, price in zip(counts + units, PRICES))
                leaf += sum(extra * PRICES[3 + index] for index, extra in enumerate(doubles))
                unit_shape = counts == (2, 2, 2) and units == (2, 2, 2) and doubles == (0, 0, 0)
                if unit_shape:
                    require(dispatches == 12 and additions == 12 and leaf == 300,
                            "unit support shape changed")
                    continue
                if doubles == (0, 0, 0):
                    if unit_leaves is None or leaf < unit_leaves:
                        unit_leaves = leaf
                if minimum_dispatch is None or dispatches < minimum_dispatch:
                    minimum_dispatch = dispatches
                if minimum_additions is None or additions < minimum_additions:
                    minimum_additions = additions
                if any(doubles):
                    if minimum_double_leaves is None or leaf < minimum_double_leaves:
                        minimum_double_leaves = leaf
    return minimum_dispatch, minimum_additions, unit_leaves, minimum_double_leaves


def one_source_controls():
    unit = (("B", 0, 1), ("A", 0, 1), ("B", 0, -1), ("A", 0, -1))
    doubled = (("B", 0, 1), ("R", 0, 1), ("A", 0, -1), ("B", 0, -1), ("A", 0, -1))
    lone = (("R", 0, 1),)
    target = wanted(((1, 0, 0), (0, 0, 0), (0, 0, 0)))
    require(apply(unit) == target, "1x1 unit schedule failed")
    require(apply(doubled) == target, "1x1 doubled schedule failed")
    require(apply(lone) != target, "a lone double readout realized an odd entry")
    require(ledger(unit) == (4, 4, 4, 4), "1x1 unit ledger")
    require(ledger(doubled) == (5, 5, 5, 6), "1x1 doubled ledger")
    require(apply(inverse(doubled), apply(doubled)) == inputs(), "1x1 inverse failed")


def main():
    multiset = paths_by_multiset()
    dfs = paths_by_dfs()
    require(len(multiset) == len(dfs) == 720, "expected 720 closed six-step paths")
    require(multiset == dfs, "path generators disagree")
    unit_hits, covers, by_output = classify(multiset)
    require(unit_hits == [], "a six-step unit path realized the canonical matrix")
    require(len(covers) == 192, "covering-path count")
    require([len(group) for group in by_output] == [72, 72, 48],
            "per-output covering counts")
    require(sum(len(group) for group in by_output) == len(covers),
            "a path admitted the double on two outputs")
    require(cover_digest(covers) == COVER_DIGEST, "covering-path digest")
    witness_moves = tuple((index, sign) for kind, index, sign in WITNESS if kind == "B")
    require(witness_moves in by_output[0], "witness is not a row-0 cover")
    require(apply(WITNESS) == wanted(CANON), "witness free replay failed")
    require(apply(inverse(WITNESS), apply(WITNESS)) == inputs(), "witness inverse failed")
    require(ledger(WITNESS) == (13, 13, 13, 14), "witness uniform ledger")
    require(leaves(WITNESS) == 328, "witness compute-once leaves")
    require(apply(UNIT14) == wanted(CANON), "published 14-query word failed")
    require(ledger(UNIT14) == (14, 14, 14, 14) and leaves(UNIT14) == 308,
            "published word ledger")
    expanded = expand_double(WITNESS)
    require(len(expanded) == 14 and apply(expanded) == apply(WITNESS),
            "unfusing the double did not recover a 14-query unit word")
    cut = tuple(op for op in WITNESS if op[0] != "R")
    cut_state = apply(cut)
    full_state = apply(WITNESS)
    require(cut_state != wanted(CANON), "deleting the double still worked over Z")
    for output in range(3, 6):
        delta = {}
        for key in set(cut_state[output]) | set(full_state[output]):
            gap = cut_state[output].get(key, 0) - full_state[output].get(key, 0)
            if gap:
                delta[key] = gap
        if output == 3:
            require(delta == {(6, ("A0",)): -2}, "dirt defect is not exactly -2")
        else:
            require(delta == {}, "deleting the double changed another output")
    require(apply(WITNESS, modulus=2) == wanted(CANON, modulus=2),
            "characteristic-two collapse of the witness")
    require(apply(cut, modulus=2) == wanted(CANON, modulus=2),
            "deleting the double changed the characteristic-two image")
    flipped = tuple(
        ("R", index, -sign) if kind == "R" else (kind, index, sign)
        for kind, index, sign in WITNESS)
    require(apply(flipped) != wanted(CANON), "sign-flipped double was accepted")
    half = tuple(
        ("A", index, sign) if kind == "R" else (kind, index, sign)
        for kind, index, sign in WITNESS)
    require(apply(half) != wanted(CANON), "one addition was accepted as a double")
    orbit = {}
    for row_perm in itertools.permutations(range(3)):
        for column_perm in itertools.permutations(range(3)):
            for signs in itertools.product((-1, 1), repeat=6):
                word, matrix = conjugate(WITNESS, row_perm, column_perm, signs)
                orbit.setdefault(matrix, word)
    require(len(orbit) == 288, "canonical orbit size")
    for matrix, word in orbit.items():
        require(apply(word) == wanted(matrix), "orbit replay failed")
        require(ledger(word) == (13, 13, 13, 14), "orbit ledger")
    dispatch, additions, unit_leaf, double_leaf = shape_scan()
    require((dispatch, additions, unit_leaf, double_leaf) == (13, 14, 308, 328),
            "count-shape bounds")
    one_source_controls()
    print(
        "PASS_SIGNED_DOUBLE_READOUT "
        f"paths=720 covers=192 by_output=72,72,48 "
        f"dispatches=13 additions=14 leaves=328 unit_leaves=308 orbit=288 "
        f"digest={COVER_DIGEST}")


if __name__ == "__main__":
    main()
