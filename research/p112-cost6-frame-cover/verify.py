#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""One-sided frame cover of rank-6 trims of the P112 rank-7 root-star atoms.

Standard library only. Exact integer and F2 arithmetic. Assertions are not used,
so the census stays active under python -O.
"""
import itertools
import sys


def fail(message):
    raise SystemExit("FAIL " + message)


def check(tag, cond, info=""):
    if not cond:
        fail(tag + (": " + info if info else ""))
    print("PASS " + tag + (" | " + info if info else ""), flush=True)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def model():
    roots = []
    for i, j in itertools.combinations(range(8), 2):
        for si in (1, -1):
            for sj in (1, -1):
                row = [0] * 8
                row[i], row[j] = 2 * si, 2 * sj
                roots.append(tuple(row))
    for row in itertools.product((1, -1), repeat=8):
        if row.count(-1) % 2 == 0:
            roots.append(row)
    lines, seen = [], set()
    for root in roots:
        key = max(root, tuple(-x for x in root))
        if key not in seen:
            seen.add(key)
            lines.append(root)
    frame = set()
    for a in range(4):
        for sign in (1, -1):
            root = [0] * 8
            root[2 * a], root[2 * a + 1] = 2, 2 * sign
            frame.add(lines.index(tuple(root)))
    live = [i for i in range(120) if i not in frame]
    return lines, frame, live


def column_basis(vectors):
    pivots = {}
    for value in vectors:
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                value ^= pivots[pivot]
            else:
                pivots[pivot] = value
                break
    return tuple(pivots.values())


def masked_rank(columns, deleted):
    keep = ~deleted
    return len(column_basis(column & keep for column in columns))


def frames_of(live, ip):
    live_mask = sum(1 << i for i in live)
    adjacent = [
        sum(1 << j for j in live if j != i and ip[i][j] == 0) for i in range(120)
    ]
    found = []

    def extend(chosen, candidates):
        if len(chosen) == 8:
            found.append(sum(1 << i for i in chosen))
            return
        while candidates:
            if candidates.bit_count() < 8 - len(chosen):
                break
            bit = candidates & -candidates
            candidates ^= bit
            vertex = bit.bit_length() - 1
            extend(chosen + [vertex], candidates & adjacent[vertex])

    extend([], live_mask)
    return found


def support_quads(sup, frames):
    """For each support, the size-4 frame intersections, or None if another size occurs."""
    quads, hitbits = [], []
    for mask in sup:
        intersections = []
        hit = 0
        bad = False
        for index, frame in enumerate(frames):
            inter = mask & frame
            size = inter.bit_count()
            if size == 4:
                intersections.append(inter)
                hit |= 1 << index
            elif size != 0:
                bad = True
                break
        quads.append(None if bad else intersections)
        hitbits.append(0 if bad else hit)
    return quads, hitbits


def active_intersections(quads, hit, both):
    active = []
    walk = hit
    index = 0
    while walk:
        bit = walk & -walk
        if both & bit:
            active.append(quads[index])
        index += 1
        walk ^= bit
    return active


def frames_kept(active, deleted):
    kept = 0
    for inter in active:
        if inter & ~deleted:
            kept += 1
    return kept


def code_of(columns):
    code = [0]
    for column in columns:
        code += [word ^ column for word in code]
    del code[0]
    return code


WITNESS_LEFT = 47
WITNESS_RIGHT = 65
WITNESS_CUT = sum(
    1 << i
    for i in (
        10, 11, 24, 25, 59, 61, 65, 71, 73, 79, 83, 85,
        90, 92, 96, 102, 104, 110, 114, 116,
    )
)
WITNESS_FRAME = sum(1 << i for i in (2, 3, 16, 17, 46, 47, 52, 53))
WITNESS_FRAME_CUT = sum(1 << i for i in (16, 17, 46, 47))


def main():
    lines, punctured, live = model()
    check("lines", len(lines) == 120 and len(punctured) == 8 and len(live) == 112,
          "120 lines, 8 coordinate-frame lines punctured, 112 live")
    ip = [[sum(x * y for x, y in zip(a, b)) // 4 for b in lines] for a in lines]
    check(
        "inner-products",
        all(ip[i][i] == 2 for i in range(120))
        and {ip[i][j] for i in range(120) for j in range(i)} == {-1, 0, 1},
        "diagonal 2 and off-diagonal exactly {-1,0,1}",
    )
    nrows = [sum(((ip[i][j] + 1) % 2) << j for j in range(120)) for i in range(120)]
    supports = []
    for alpha in range(120):
        mask = sum(1 << i for i in live if ip[i][alpha] != 0)
        supports.extend((mask, mask & ~(1 << alpha)))
    check("tagged-supports", len(supports) == 240, "120 normals, untrimmed and self-trimmed")

    frames = frames_of(live, ip)
    check("frames", len(frames) == 1260 and len(set(frames)) == 1260, "1260 distinct live 8-cliques")
    incidence = [0] * 120
    for frame in frames:
        for vertex in bits(frame):
            incidence[vertex] += 1
    check("frames-per-line", {incidence[i] for i in live} == {90}, "each live line lies in 90 frames")

    quads, hitbits = support_quads(supports, frames)
    atoms = 0
    codewords = 0
    rank_hist = {}
    per_atom_best = {}
    hit_hist = {}
    attained = 0
    max_hits = 0
    witness = None

    for left_tag, left in enumerate(supports):
        if quads[left_tag] is None:
            continue
        for right_tag, right in enumerate(supports):
            if quads[right_tag] is None:
                continue
            columns = column_basis(nrows[j] & left for j in bits(right))
            if len(columns) != 7:
                continue
            atoms += 1
            both = hitbits[left_tag] & hitbits[right_tag]
            active = active_intersections(quads[left_tag], hitbits[left_tag], both)
            if len(active) != both.bit_count():
                fail("active-frame index drift at tags %d,%d" % (left_tag, right_tag))
            code = code_of(columns)
            if len(code) != 127 or len(set(code)) != 127:
                fail("rank-7 code is not 127 distinct words at tags %d,%d" % (left_tag, right_tag))
            best = -1
            for word in code:
                codewords += 1
                kept = frames_kept(active, word)
                rank = masked_rank(columns, word)
                rank_hist[rank] = rank_hist.get(rank, 0) + 1
                hit_hist[kept] = hit_hist.get(kept, 0) + 1
                if kept > best:
                    best = kept
                if kept > max_hits:
                    max_hits = kept
                if kept == 1120 and rank == 6:
                    attained += 1
            per_atom_best[best] = per_atom_best.get(best, 0) + 1
            if left_tag == WITNESS_LEFT and right_tag == WITNESS_RIGHT:
                witness = (columns, active, code, both.bit_count())

    check("atoms", atoms == 7616, "7616 ordered rank-7 root-star atoms")
    check("codewords", codewords == 967232, "127 nonzero words on every atom")
    check("rank-exactly-6", rank_hist == {6: 967232}, "every one-sided codeword trim has pairing rank 6")
    check("max-hits", max_hits == 1120, "no codeword trim meets more than 1120 frames")
    check("attained", attained == 21504, "21504 codeword trims meet exactly 1120 frames at rank 6")
    check(
        "per-atom-best",
        per_atom_best == {1080: 5824, 1110: 896, 1120: 896},
        "best frame count of each atom is 1080, 1110 or 1120",
    )
    if witness is None:
        fail("published witness tags 47 and 65 were not a rank-7 atom")
    columns, active, code, parent_hits = witness
    check("witness-parent", parent_hits == 1080, "tags 47,65 meet 1080 frames before a trim")
    check("witness-cut-is-codeword", WITNESS_CUT in code, "the 20-line witness deletion is a codeword")
    check(
        "witness-cut",
        masked_rank(columns, WITNESS_CUT) == 6 and frames_kept(active, WITNESS_CUT) == 1030,
        "that 20-line cut has rank 6 and meets 1030 frames",
    )
    low = WITNESS_CUT & -WITNESS_CUT
    check(
        "witness-proper-subset-restores-rank",
        masked_rank(columns, WITNESS_CUT ^ low) == 7,
        "dropping one line from the witness cut restores rank 7",
    )
    check(
        "witness-empty-cut",
        masked_rank(columns, 0) == 7 and frames_kept(active, 0) == 1080,
        "the untrimmed atom stays rank 7 on all 1080 frames",
    )
    check("witness-frame-exists", WITNESS_FRAME in frames, "published 8-line witness frame is a live clique")
    check(
        "witness-four-line-frame-cut",
        masked_rank(columns, WITNESS_FRAME_CUT) == 7
        and frames_kept(active, WITNESS_FRAME_CUT) == 1077
        and (supports[WITNESS_LEFT] & WITNESS_FRAME) == WITNESS_FRAME_CUT,
        "deleting the four frame lines keeps rank 7 and drops 1080 frames to 1077",
    )
    # A corrupted ceiling must be rejected by the same comparison the census uses.
    check(
        "control-rejects-low-ceiling",
        not (max_hits <= 1119),
        "a claimed maximum of 1119 is false for this census",
    )
    ratio_num, ratio_den = 6, 1120
    # 10080 * 6 / 1120 = 54 exactly, since 10080 / 1120 = 9.
    check("bound", 10080 * ratio_num == 54 * ratio_den and ratio_den == max_hits,
          "frame-substitution bound is exactly 54")
    print(
        "PASS_P112_COST6_FRAME_COVER atoms=7616 codewords=967232 rank6=967232 "
        "max_hits=1120 attained=21504 bound=54 ratio=6/1120",
        flush=True,
    )


if __name__ == "__main__":
    try:
        main()
    except SystemExit as exc:
        if exc.code not in (0, None):
            print(exc, file=sys.stderr)
        raise
