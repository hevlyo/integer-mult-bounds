#!/usr/bin/env python3
"""Sharp copy cost of an antipodal ninth term on the pinned PR717 P104 hit.

Standard library only. Integer, F2 and rational arithmetic. Guards are
exceptions, so the check remains active under python -O.
"""

import hashlib
import re
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIT = ROOT / "research/complex-frame-pair-decoders/inputs/pr717/P104_HIT_flip_3a.txt"
PREDECESSOR = ROOT / "research/complex-frame-pair-decoders/verify.py"
HIT_SHA256 = "8e0178db02c14e1b29058cdbdbd50aac22f2b55a1ba21dc82f417610c9932526"
PREDECESSOR_SHA256 = "bdf7ee497dc04dfc634ee5b7848f6a2b39b0169668fb1a60a9715111dbd15395"


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def e8_roots():
    roots = []
    for i, j in combinations(range(8), 2):
        for si, sj in product((1, -1), repeat=2):
            vector = [0] * 8
            vector[i], vector[j] = 2 * si, 2 * sj
            roots.append(tuple(vector))
    for signs in product((1, -1), repeat=8):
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


def rational_rank(columns):
    width = len(columns)
    height = len(columns[0])
    matrix = [[columns[col][row] for col in range(width)] for row in range(height)]
    rank = 0
    for col in range(width):
        pivot = next((row for row in range(rank, height) if matrix[row][col] != 0), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        scale = matrix[rank][col]
        matrix[rank] = [entry / scale for entry in matrix[rank]]
        for row in range(height):
            if row != rank and matrix[row][col] != 0:
                factor = matrix[row][col]
                matrix[row] = [entry - factor * base for entry, base in zip(matrix[row], matrix[rank])]
        rank += 1
    return rank


def exact_identity(left_columns, right_columns, live):
    width = len(left_columns)
    for row in range(len(live)):
        for col in range(len(live)):
            total = sum(left_columns[term][row] * right_columns[term][col] for term in range(width))
            if total != 2 * IP[live[row]][live[col]]:
                return False
    return True


def support(column, live):
    return [live[index] for index, entry in enumerate(column) if entry != 0]


def term_cost(left, right, live):
    return pair_rank(support(left, live), support(right, live))


def coordinates(lines, column_lines):
    column_mask = mask(column_lines)
    raw = [NROW[line] & column_mask for line in lines]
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
        require(reduced == 0, "pairing row escaped its declared span")
        return value

    return len(order), [coordinate(vector) for vector in raw], raw


def hyperplane_census(vectors, dimension):
    best = 0
    best_functional = None
    for functional in range(1, 1 << dimension):
        inside = sum(1 for vector in vectors if bin(vector & functional).count("1") % 2 == 0)
        if inside > best:
            best = inside
            best_functional = functional
    return best, best_functional


def build_extension(base_left, base_right, term, perturbation, live):
    left = []
    right = []
    original = [Fraction(entry) for entry in base_left[term]]
    partner = [Fraction(entry, 2) for entry in base_right[term]]
    plus = [original[index] + perturbation[index] for index in range(len(live))]
    minus = [original[index] - perturbation[index] for index in range(len(live))]
    left.extend((plus, minus))
    right.extend((partner, partner))
    for other in range(8):
        if other == term:
            continue
        left.append([Fraction(entry) for entry in base_left[other]])
        right.append([Fraction(entry) for entry in base_right[other]])
    return left, right


def active_costs(left, right, live):
    costs = []
    for column, partner in zip(left, right):
        if any(entry != 0 for entry in column) and any(entry != 0 for entry in partner):
            costs.append(term_cost(column, partner, live))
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
    clique = clique_from_predecessor(PREDECESSOR)
    puncture = set(FRAME0 + [P112[index] for index in clique])
    require(len(puncture) == 16, "P104 puncture is not 16 lines")
    live = [index for index in range(NL) if index not in puncture]
    require(len(live) == 104, "live set is not 104 lines")
    hit_left_rows, hit_right_rows = load_hit(HIT)
    # Store columns as live-indexed lists.
    base_left = [[hit_left_rows[row][term] for row in range(104)] for term in range(8)]
    base_right = [[hit_right_rows[row][term] for row in range(104)] for term in range(8)]
    require(
        exact_identity(base_left, base_right, live),
        "pinned hit is not an exact all-pairs decoder on this live order",
    )
    base_costs = [term_cost(base_left[term], base_right[term], live) for term in range(8)]
    require(base_costs == [7] * 8, "pinned hit costs are not eight sevens: %s" % base_costs)
    require(rational_rank([[Fraction(entry) for entry in column] for column in base_left]) == 8,
            "eight left columns do not have rank 8")

    packing_max = []
    for term in range(8):
        row_lines = support(base_left[term], live)
        column_lines = support(base_right[term], live)
        dimension, vectors, raw = coordinates(row_lines, column_lines)
        require(dimension == 7, "term %d pairing rank is not 7" % term)
        require(len(raw) == 52 and len(set(raw)) == 52 and 0 not in vectors,
                "term %d does not have 52 distinct nonzero pairing rows" % term)
        maximum, functional = hyperplane_census(vectors, dimension)
        require(maximum == 30 and functional is not None, "term %d hyperplane maximum is %s" % (term, maximum))
        require(all(pair_rank([line], column_lines) == 1 for line in row_lines),
                "term %d has a singleton of pairing rank other than 1" % term)
        packing_max.append(maximum)
        # Attain cost 57 by isolating the first support line.
        position = {line: index for index, line in enumerate(live)}
        keep = row_lines[0]
        perturbation = [0] * 104
        for line in row_lines:
            if line != keep:
                perturbation[position[line]] = base_left[term][position[line]]
        left, right = build_extension(base_left, base_right, term, perturbation, live)
        require(exact_identity(left, right, live), "singleton extension of term %d is not exact" % term)
        costs = active_costs(left, right, live)
        require(sorted(costs) == [1, 7, 7, 7, 7, 7, 7, 7, 7],
                "singleton extension of term %d costs %s" % (term, costs))
        require(rational_rank(left) == 9, "singleton extension of term %d stays inside the original column space" % term)

    # Three named witnesses on term 0, plus the empty-support boundary and two failures.
    term = 0
    row_lines = support(base_left[term], live)
    column_lines = support(base_right[term], live)
    position = {line: index for index, line in enumerate(live)}
    dimension, vectors, _raw = coordinates(row_lines, column_lines)
    _maximum, functional = hyperplane_census(vectors, dimension)
    outside = [row_lines[index] for index, vector in enumerate(vectors)
               if bin(vector & functional).count("1") % 2 == 1]
    inside = [line for line in row_lines if line not in set(outside)]
    require(len(outside) == 22 and len(inside) == 30, "maximum hyperplane split is not 22/30")
    require(pair_rank(inside, column_lines) == 6, "30-line section does not have pairing rank 6")
    require(pair_rank(row_lines, column_lines) == 7, "full row support lost rank 7")

    cut = [0] * 104
    for line in outside:
        cut[position[line]] = base_left[term][position[line]]
    cut_left, cut_right = build_extension(base_left, base_right, term, cut, live)
    require(exact_identity(cut_left, cut_right, live), "22-line antipodal cut is not exact")
    cut_costs = active_costs(cut_left, cut_right, live)
    require(sorted(cut_costs) == [6] + [7] * 8, "22-line cut costs %s" % cut_costs)
    require(rational_rank(cut_left) == 9, "22-line cut does not raise left rank to 9")

    half_left, half_right = build_extension(base_left, base_right, term, [0] * 104, live)
    require(exact_identity(half_left, half_right, live), "root-span halving is not exact")
    half_costs = active_costs(half_left, half_right, live)
    require(half_costs == [7] * 9, "halving costs %s" % half_costs)
    require(rational_rank(half_left) == 8, "halving left the root column space")

    # Cancelling every row entry removes the ninth column and restores cost 56.
    full_cancel = [0] * 104
    for line in row_lines:
        full_cancel[position[line]] = base_left[term][position[line]]
    boundary_left, boundary_right = build_extension(base_left, base_right, term, full_cancel, live)
    require(exact_identity(boundary_left, boundary_right, live), "full cancellation is not exact")
    require(active_costs(boundary_left, boundary_right, live) == [7] * 8,
            "full cancellation did not return to eight cost-7 terms")

    # An outside-support spike on top of a singleton split stays exact and at least 57.
    outside_line = next(line for line in live if line not in set(row_lines))
    spike = [0] * 104
    keep = row_lines[0]
    for line in row_lines:
        if line != keep:
            spike[position[line]] = base_left[term][position[line]]
    spike[position[outside_line]] = 1
    spike_left, spike_right = build_extension(base_left, base_right, term, spike, live)
    require(exact_identity(spike_left, spike_right, live), "outside spike is not exact")
    spike_costs = active_costs(spike_left, spike_right, live)
    require(len(spike_costs) == 9 and sum(spike_costs) >= 57, "outside spike costs %s" % spike_costs)

    # Failure: adding the perturbation to only one factor breaks the identity.
    broken_left = [column[:] for column in base_left]
    broken_right = [column[:] for column in base_right]
    broken_left[term] = [base_left[term][index] + cut[index] for index in range(104)]
    require(not exact_identity(broken_left, broken_right, live),
            "a one-sided perturbation was incorrectly still exact")

    # Failure: deleting one support line does not drop the complement to rank 6.
    shortened = [line for line in row_lines if line != row_lines[0]]
    require(pair_rank(shortened, column_lines) == 7, "one-line deletion dropped the pairing rank")

    # Failure: corrupting one hit entry destroys the eight-term identity.
    corrupted = [column[:] for column in base_left]
    corrupted[0][0] = corrupted[0][0] + 1
    require(not exact_identity(corrupted, base_right, live), "a corrupted hit entry remained exact")

    # The dimension-count obstruction used by the written proof.
    require(all(value == 30 for value in packing_max), "hyperplane maxima differ across terms")
    require((2 ** 1 - 1) + (2 ** 6 - 1) == 64 and 30 < 51, "dim 1+6 counting hypothesis")
    require((2 ** 2 - 1) + (2 ** 5 - 1) == 34 < 52, "dim 2+5 counting hypothesis")
    require((2 ** 3 - 1) + (2 ** 4 - 1) == 22 < 52, "dim 3+4 counting hypothesis")

    print(
        "PASS_P104_ANTIPODAL_NINTH_TERM terms=8 rows=52 span=7 hyperplane_max=30 "
        "floor=57 attained=57 halving=63 cut=62 outside_rank=9 controls=3"
    )


if __name__ == "__main__":
    main()
