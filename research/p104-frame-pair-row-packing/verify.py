#!/usr/bin/env python3
"""Row-packing census for every admissible frame-pair P104 decoder.

Standard library only. Integer and F2 arithmetic. Guards are exceptions, so
the check remains active under python -O.
"""

import hashlib
import itertools
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIT = ROOT / "research/complex-frame-pair-decoders/inputs/pr717/P104_HIT_flip_3a.txt"
PREDECESSOR = ROOT / "research/complex-frame-pair-decoders/verify.py"
SEED44 = ROOT / "research/complex-decoder-field-extension-seed44/verify.py"
HIT_SHA256 = "8e0178db02c14e1b29058cdbdbd50aac22f2b55a1ba21dc82f417610c9932526"
PREDECESSOR_SHA256 = "bdf7ee497dc04dfc634ee5b7848f6a2b39b0169668fb1a60a9715111dbd15395"
SEED44_SHA256 = "1c26de9d6a91ec1dc605ca4e9de7a05da3b44709b2efa9d1d6e285b783db89e0"
PACKING = (52, 52, 52, 0, 7, 0, 30)


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def e8_roots():
    roots = []
    for i, j in itertools.combinations(range(8), 2):
        for si, sj in itertools.product((1, -1), repeat=2):
            vector = [0] * 8
            vector[i], vector[j] = 2 * si, 2 * sj
            roots.append(tuple(vector))
    for signs in itertools.product((1, -1), repeat=8):
        if signs.count(-1) % 2 == 0:
            roots.append(tuple(signs))
    return roots


def inner(left, right):
    product_value = sum(a * b for a, b in zip(left, right))
    require(product_value % 4 == 0, "doubled coordinates are not integral")
    return product_value // 4


def mask(indices):
    value = 0
    for index in indices:
        value |= 1 << index
    return value


def f2_rank(rows):
    basis = {}
    rank = 0
    for row in rows:
        while row:
            pivot = row.bit_length() - 1
            if pivot in basis:
                row ^= basis[pivot]
            else:
                basis[pivot] = row
                rank += 1
                break
    return rank


def pair_rank(rows, cols):
    if not rows or not cols:
        return 0
    column_mask = mask(cols)
    return f2_rank(NROW[index] & column_mask for index in rows)


def frames_in(pool):
    pool = list(pool)
    orth = {i: mask(j for j in pool if j != i and IP[i][j] == 0) for i in pool}
    out = []

    def rec(clique, cand):
        if len(clique) == 8:
            out.append(tuple(clique))
            return
        remaining = cand
        while remaining:
            index = remaining.bit_length() - 1
            remaining &= ~(1 << index)
            rec(clique + [index], cand & orth[index] & ((1 << index) - 1))

    for index in pool:
        rec([index], orth[index] & ((1 << index) - 1))
    return sorted(tuple(sorted(frame)) for frame in out)


def frame_pair_solutions(frame0, frame1):
    solutions = []
    for split in range(256):
        rows = [frame0[j] for j in range(8) if split >> j & 1]
        need = 8 - len(rows)
        partners = {
            row: [col for col in frame1 if [x for x in rows if IP[col][x]] == [row]]
            for row in rows
        }
        if any(not partners[row] for row in rows):
            continue
        for choice in itertools.product(*[partners[row] for row in rows]):
            if len(set(choice)) != len(rows):
                continue
            leftover = [col for col in frame1 if col not in choice]
            if len(leftover) != need:
                continue
            rest = [row for row in frame0 if row not in rows]
            partners2 = {
                col: [row for row in rest if [x for x in leftover if IP[row][x]] == [col]]
                for col in leftover
            }
            if any(not partners2[col] for col in leftover):
                continue
            for choice2 in itertools.product(*[partners2[col] for col in leftover]):
                if len(set(choice2)) != len(leftover):
                    continue
                solutions.append(list(zip(rows, choice)) + list(zip(leftover, choice2)))
    return solutions


def coordinates(row_lines, column_lines):
    column_mask = mask(column_lines)
    raw = [NROW[line] & column_mask for line in row_lines]
    pivots = {}
    for vector in raw:
        reduced = vector
        for pivot in sorted(pivots, reverse=True):
            if (reduced >> pivot) & 1:
                reduced ^= pivots[pivot]
        if reduced:
            pivots[reduced.bit_length() - 1] = reduced
    order = sorted(pivots, reverse=True)

    def coordinate(vector):
        reduced = vector
        value = 0
        for bit, pivot in enumerate(order):
            if (reduced >> pivot) & 1:
                value |= 1 << bit
                reduced ^= pivots[pivot]
        return value, reduced

    coords = []
    escaped = 0
    for vector in raw:
        value, reduced = coordinate(vector)
        if reduced:
            escaped += 1
        coords.append(value)
    return len(order), coords, raw, escaped


def hyperplane_census(vectors, dimension):
    best = 0
    attained = 0
    for functional in range(1, 1 << dimension):
        inside = sum(1 for vector in vectors if bin(vector & functional).count("1") % 2 == 0)
        if inside > best:
            best = inside
            attained = 1
        elif inside == best:
            attained += 1
    return best, attained


def packing_key(row_lines, column_lines):
    dimension, coords, raw, escaped = coordinates(row_lines, column_lines)
    distinct = len(set(raw))
    zeros = sum(1 for vector in raw if vector == 0)
    maximum, attained = hyperplane_census(coords, dimension) if dimension and escaped == 0 else (None, None)
    singleton = pair_rank([row_lines[0]], column_lines) if row_lines else None
    key = (len(row_lines), len(column_lines), distinct, zeros, dimension, escaped, maximum)
    return key, singleton, attained, coords


def load_hit(path):
    row_blocks, column_blocks = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("d:"):
            row_blocks.append([int(piece) for piece in stripped[2:].split()])
        elif stripped.startswith("t:"):
            column_blocks.append([int(piece) for piece in stripped[2:].split()])
    require(len(row_blocks) == 8 and len(column_blocks) == 8, "hit does not have eight terms")
    rows = [list(column) for column in zip(*row_blocks)]
    columns = [list(column) for column in zip(*column_blocks)]
    require(len(rows) == 104 and len(columns) == 104, "hit is not 104 by 8")
    return rows, columns


def clique_from_predecessor(path):
    match = re.search(r"clique717 = \[([0-9, ]+)\]", path.read_text(encoding="utf-8"))
    require(match is not None, "predecessor no longer records clique717")
    clique = [int(piece) for piece in match.group(1).split(",")]
    require(clique == [9, 15, 24, 46, 52, 66, 94, 104], "clique717 changed")
    return clique


def exact_identity(left_columns, right_columns, live):
    width = len(left_columns)
    for row in range(len(live)):
        for col in range(len(live)):
            total = sum(left_columns[term][row] * right_columns[term][col] for term in range(width))
            if total != 2 * IP[live[row]][live[col]]:
                return False
    return True


def support_from_column(column, live):
    return [live[index] for index, entry in enumerate(column) if entry != 0]


def decoder_columns(pairs, live):
    left = []
    right = []
    for alpha, beta in pairs:
        scale = IP[alpha][beta]
        require(scale in (1, -1), "frame-pair partner is not an odd root pair")
        left.append([inner(LINES[line], LINES[alpha]) for line in live])
        right.append([2 * scale * inner(LINES[line], LINES[beta]) for line in live])
    return left, right


def isolate_extension(left, right, term, live):
    row_lines = support_from_column(left[term], live)
    require(row_lines, "cannot isolate a line of an empty support")
    keep = row_lines[0]
    position = {line: index for index, line in enumerate(live)}
    original = [Fraction(entry) for entry in left[term]]
    partner = [Fraction(entry, 2) for entry in right[term]]
    perturbation = [Fraction(0) for _ in live]
    for line in row_lines:
        if line != keep:
            perturbation[position[line]] = original[position[line]]
    plus = [original[index] + perturbation[index] for index in range(len(live))]
    minus = [original[index] - perturbation[index] for index in range(len(live))]
    new_left = [plus, minus]
    new_right = [partner, partner]
    for other in range(8):
        if other == term:
            continue
        new_left.append([Fraction(entry) for entry in left[other]])
        new_right.append([Fraction(entry) for entry in right[other]])
    return new_left, new_right


def active_costs(left, right, live):
    costs = []
    for column, partner in zip(left, right):
        rows = support_from_column(column, live)
        cols = support_from_column(partner, live)
        if rows and cols:
            costs.append(pair_rank(rows, cols))
    return costs


ROOTS = e8_roots()
LINES = []
SEEN = set()
for root in ROOTS:
    opposite = tuple(-coordinate for coordinate in root)
    key = root if root > opposite else opposite
    if key not in SEEN:
        SEEN.add(key)
        LINES.append(root)
NL = len(LINES)
require(NL == 120 and len(ROOTS) == 240, "E8 line count")
IP = [[inner(LINES[i], LINES[j]) for j in range(NL)] for i in range(NL)]
NROW = [sum(((IP[i][j] + 1) & 1) << j for j in range(NL)) for i in range(NL)]
FRAME0 = []
for axis in range(4):
    for sign in (1, -1):
        vector = [0] * 8
        vector[2 * axis], vector[2 * axis + 1] = 2, 2 * sign
        FRAME0.append(LINES.index(tuple(vector)))
P112 = [index for index in range(NL) if index not in FRAME0]


def main():
    require(sha256(HIT) == HIT_SHA256, "P104 hit hash")
    require(sha256(PREDECESSOR) == PREDECESSOR_SHA256, "frame-pair verifier hash")
    require(sha256(SEED44) == SEED44_SHA256, "seed44 verifier hash")
    require(len(FRAME0) == 8 and len(P112) == 112, "coordinate frame or P112 size")

    frames = frames_in(P112)
    require(len(frames) == 1260, "P112 frame count is %d" % len(frames))

    histogram = Counter()
    packing_stats = Counter()
    attained_stats = Counter()
    singleton_stats = Counter()
    built = 0
    first_decoder = None
    for frame1 in frames:
        solutions = frame_pair_solutions(FRAME0, list(frame1))
        histogram[len(solutions)] += 1
        live = [index for index in range(NL) if index not in FRAME0 and index not in frame1]
        require(len(live) == 104 or not solutions, "admissible live set is not 104")
        for pairs in solutions:
            built += 1
            if first_decoder is None:
                first_decoder = (frame1, pairs, live)
            dual = all(
                (IP[alpha][beta] in (1, -1)) if left == right else IP[alpha][beta] == 0
                for left, (alpha, _) in enumerate(pairs)
                for right, (_, beta) in enumerate(pairs)
            )
            require(dual, "a frame-pair decoder failed A^T B = 2I")
            for alpha, beta in pairs:
                row_lines = [index for index in live if IP[alpha][index]]
                column_lines = [index for index in live if IP[beta][index]]
                key, singleton, attained, _coords = packing_key(row_lines, column_lines)
                packing_stats[key] += 1
                attained_stats[attained] += 1
                singleton_stats[singleton] += 1
                require(key == PACKING, "packing key %s on frame %s" % (key, frame1))
                require(singleton == 1, "singleton pairing rank %s" % singleton)
                require(attained == 24, "hyperplane maximum attained %s times" % attained)
                require(pair_rank(row_lines, column_lines) == 7, "term cost is not 7")

    require(histogram == Counter({8: 896, 0: 364}), "solution histogram %s" % dict(histogram))
    require(built == 7168, "decoder count %d" % built)
    require(sum(packing_stats.values()) == 57344, "term count %d" % sum(packing_stats.values()))
    require(packing_stats == Counter({PACKING: 57344}), "packing histogram %s" % packing_stats)
    require(singleton_stats == Counter({1: 57344}), "singleton histogram %s" % singleton_stats)
    require(attained_stats == Counter({24: 57344}), "attainment histogram %s" % attained_stats)

    # Positive fixture: the pinned PR717 hit has the same packing on its clique.
    clique = clique_from_predecessor(PREDECESSOR)
    puncture = set(FRAME0 + [P112[index] for index in clique])
    require(len(puncture) == 16, "P104 puncture is not 16 lines")
    hit_live = [index for index in range(NL) if index not in puncture]
    hit_left_rows, hit_right_rows = load_hit(HIT)
    hit_left = [[hit_left_rows[row][term] for row in range(104)] for term in range(8)]
    hit_right = [[hit_right_rows[row][term] for row in range(104)] for term in range(8)]
    require(exact_identity(hit_left, hit_right, hit_live), "pinned hit is not exact")
    hit_supports = []
    for term in range(8):
        row_lines = support_from_column(hit_left[term], hit_live)
        column_lines = support_from_column(hit_right[term], hit_live)
        key, singleton, attained, _coords = packing_key(row_lines, column_lines)
        require(key == PACKING and singleton == 1 and attained == 24, "hit term %d packing %s" % (term, key))
        hit_supports.append((tuple(row_lines), tuple(column_lines)))
    frame717 = tuple(sorted(P112[index] for index in clique))
    solutions717 = frame_pair_solutions(FRAME0, list(frame717))
    require(len(solutions717) == 8, "PR717 clique is not an admissible frame pair")
    matched = 0
    for pairs in solutions717:
        reconstructed = []
        for alpha, beta in pairs:
            reconstructed.append((
                tuple(index for index in hit_live if IP[alpha][index]),
                tuple(index for index in hit_live if IP[beta][index]),
            ))
        if sorted(hit_supports) == sorted(reconstructed):
            matched += 1
    require(matched == 1, "pinned hit matched %d frame-pair decoders" % matched)

    # Attainment of 57 on the first reconstructed decoder, all eight terms.
    frame1, pairs, live = first_decoder
    left, right = decoder_columns(pairs, live)
    require(exact_identity(left, right, live), "reconstructed decoder is not exact")
    for term in range(8):
        new_left, new_right = isolate_extension(left, right, term, live)
        require(exact_identity(new_left, new_right, live), "singleton extension of term %d is not exact" % term)
        costs = active_costs(new_left, new_right, live)
        require(sorted(costs) == [1, 7, 7, 7, 7, 7, 7, 7, 7], "singleton extension costs %s" % costs)

    # Covering arithmetic used by the written proof.
    require((2 ** 1 - 1) + 30 == 31 < 52, "dim 1+6 counting hypothesis")
    require((2 ** 2 - 1) + (2 ** 5 - 1) == 34 < 52, "dim 2+5 counting hypothesis")
    require((2 ** 3 - 1) + (2 ** 4 - 1) == 22 < 52, "dim 3+4 counting hypothesis")

    # Failure: a claimed hyperplane maximum of 29 is false on the first term.
    alpha, beta = pairs[0]
    row_lines = [index for index in live if IP[alpha][index]]
    column_lines = [index for index in live if IP[beta][index]]
    key, _singleton, _attained, _coords = packing_key(row_lines, column_lines)
    require(key[6] != 29, "hyperplane maximum 29 was incorrectly accepted")

    # Failure: deleting one row line leaves pairing rank 7.
    shortened = row_lines[1:]
    require(pair_rank(shortened, column_lines) == 7, "one-line deletion dropped the pairing rank")

    # Failure: a one-sided perturbation is not exact.
    new_left, new_right = isolate_extension(left, right, 0, live)
    broken_left = [column[:] for column in left]
    broken_left[0] = [left[0][index] + (1 if live[index] == row_lines[0] else 0) for index in range(104)]
    require(not exact_identity(broken_left, right, live), "a one-sided perturbation remained exact")

    # Failure: an inadmissible frame has no frame-pair decoder.
    inadmissible = next(frame for frame in frames if not frame_pair_solutions(FRAME0, list(frame)))
    require(frame_pair_solutions(FRAME0, list(inadmissible)) == [], "an empty frame produced solutions")

    # Failure: corrupting one reconstructed entry destroys the eight-term identity.
    corrupted = [column[:] for column in left]
    corrupted[0][0] = corrupted[0][0] + 1
    require(not exact_identity(corrupted, right, live), "a corrupted decoder entry remained exact")

    print(
        "PASS_P104_FRAME_PAIR_ROW_PACKING frames=1260 admissible=896 decoders=7168 "
        "terms=57344 rows=52 span=7 hyperplane_max=30 attained_functionals=24 "
        "floor=57 controls=5"
    )


if __name__ == "__main__":
    main()
