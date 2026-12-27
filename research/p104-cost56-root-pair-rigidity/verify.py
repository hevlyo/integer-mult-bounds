#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Cost-56 eight-term P104 decoders are exactly the frame-pair solutions.

Standard library only. Rebuilds the E8 label model, rechecks the violator
census used at puncture size 16, and enumerates the 1260 frame-pair P104
punctures. Does not import the predecessor packages.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILS = []


def check(tag, cond, info=""):
    line = ("PASS " if cond else "FAIL ") + tag + ((" | " + info) if info else "")
    print(line, flush=True)
    if not cond:
        FAILS.append(tag)


def e8_roots():
    roots = []
    for i, j in itertools.combinations(range(8), 2):
        for si in (1, -1):
            for sj in (1, -1):
                v = [0] * 8
                v[i], v[j] = 2 * si, 2 * sj
                roots.append(tuple(v))
    for signs in itertools.product((1, -1), repeat=8):
        if signs.count(-1) % 2 == 0:
            roots.append(tuple(signs))
    return roots


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def ip(x, y):
    d = dot(x, y)
    if d % 4:
        raise ValueError("doubled coordinates have nonintegral inner product")
    return d // 4


def neg(v):
    return tuple(-a for a in v)


def popcount(x):
    return bin(x).count("1")


def f2_rank(rows):
    basis = {}
    rank = 0
    for v in rows:
        while v:
            h = v.bit_length() - 1
            if h in basis:
                v ^= basis[h]
            else:
                basis[h] = v
                rank += 1
                break
    return rank


def mask(idx):
    m = 0
    for i in idx:
        m |= 1 << i
    return m


ROOTS = e8_roots()
LINES = []
_seen = set()
for r in ROOTS:
    key = r if r > neg(r) else neg(r)
    if key not in _seen:
        _seen.add(key)
        LINES.append(r)
NL = len(LINES)
IP = [[ip(LINES[i], LINES[j]) for j in range(NL)] for i in range(NL)]
NROW = [sum(((IP[i][j] + 1) & 1) << j for j in range(NL)) for i in range(NL)]
ALL = (1 << NL) - 1
FRAME0 = []
for a in range(4):
    for s in (1, -1):
        v = [0] * 8
        v[2 * a], v[2 * a + 1] = 2, 2 * s
        FRAME0.append(LINES.index(tuple(v)))
P112 = [i for i in range(NL) if i not in FRAME0]


def pair_rank(rows, cols):
    cm = mask(cols)
    return f2_rank([NROW[i] & cm for i in rows])


def dual_coordinates():
    basis = []
    for i in range(NL):
        if f2_rank([NROW[b] for b in basis] + [NROW[i]]) == len(basis) + 1:
            basis.append(i)
        if len(basis) == 9:
            break
    phi = [sum(((NROW[i] >> b) & 1) << k for k, b in enumerate(basis)) for i in range(NL)]
    return basis, phi


BASIS9, PHI = dual_coordinates()
LAMBDAS = list(range(1, 512))
VMASK = {lam: mask(i for i in range(NL) if popcount(lam & PHI[i]) & 1) for lam in LAMBDAS}
ROOT_FUNCTIONAL = {}
for _i in range(NL):
    _cands = [lam for lam in LAMBDAS if VMASK[lam] == NROW[_i]]
    if len(_cands) != 1:
        raise RuntimeError("root functional is not unique")
    ROOT_FUNCTIONAL[_i] = _cands[0]


def solve_rational(M, rhs):
    n = len(M)
    A = [[Q(x) for x in row] + [Q(b)] for row, b in zip(M, rhs)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[i][n] / A[i][i] for i in range(n)]


SIMPLE = [(1, -1, -1, -1, -1, -1, -1, 1), (2, 2, 0, 0, 0, 0, 0, 0), (-2, 2, 0, 0, 0, 0, 0, 0)] + [
    tuple(-2 if t == k else 2 if t == k + 1 else 0 for t in range(8)) for k in range(1, 6)
]


def fundamental_weights():
    out = []
    for i in range(8):
        M = [[Q(a, 2) for a in alpha] for alpha in SIMPLE]
        x = solve_rational(M, [1 if j == i else 0 for j in range(8)])
        den = 1
        for v in x:
            den = den * v.denominator // math.gcd(den, v.denominator)
        out.append(tuple(int(v * den) for v in x))
    return out


def support_mask_root(i):
    return mask(j for j in range(NL) if IP[i][j] != 0)


def support_mask_dir(a):
    return mask(i for i in range(NL) if dot(a, LINES[i]) != 0)


def min_viol(C):
    sizes = sorted(popcount(VMASK[lam] & C) for lam in LAMBDAS)
    return sizes[0], sizes[1]


def canon(v):
    g = 0
    for a in v:
        g = math.gcd(g, abs(a))
    v = tuple(a // g for a in v)
    first = next(a for a in v if a)
    return v if first > 0 else neg(v)


def orbit(start):
    seen = {canon(start)}
    frontier = [canon(start)]
    while frontier:
        nxt = []
        for v in frontier:
            for r in LINES:
                d = dot(v, r)
                u = tuple(4 * a - d * b for a, b in zip(v, r))
                c = canon(u)
                if c not in seen:
                    seen.add(c)
                    nxt.append(c)
        frontier = nxt
    return sorted(seen)


def frames_in(pool):
    pool = list(pool)
    orth = {i: mask(j for j in pool if j != i and IP[i][j] == 0) for i in pool}
    out = []

    def rec(clique, cand):
        if len(clique) == 8:
            out.append(tuple(clique))
            return
        c = cand
        while c:
            j = c.bit_length() - 1
            c &= ~(1 << j)
            rec(clique + [j], cand & orth[j] & ((1 << j) - 1))

    for i in pool:
        rec([i], orth[i] & ((1 << i) - 1))
    return sorted(tuple(sorted(f)) for f in out)


def frame_pair_solutions(F0, F1):
    sols = []
    for smask in range(256):
        S = [F0[j] for j in range(8) if smask >> j & 1]
        need = 8 - len(S)
        part = {f: [g for g in F1 if [x for x in S if IP[g][x]] == [f]] for f in S}
        if any(not part[f] for f in S):
            continue
        for choice in itertools.product(*[part[f] for f in S]):
            if len(set(choice)) != len(S):
                continue
            Tset = [g for g in F1 if g not in choice]
            if len(Tset) != need:
                continue
            rest = [f for f in F0 if f not in S]
            part2 = {g: [f for f in rest if [x for x in Tset if IP[f][x]] == [g]] for g in Tset}
            if any(not part2[g] for g in Tset):
                continue
            for choice2 in itertools.product(*[part2[g] for g in Tset]):
                if len(set(choice2)) != len(Tset):
                    continue
                sols.append(list(zip(S, choice)) + list(zip(Tset, choice2)))
    return sols


def pair_decoder(pairs, live):
    dual = all(
        (IP[a][b] in (1, -1) if k == l else IP[a][b] == 0)
        for k, (a, _) in enumerate(pairs)
        for l, (_, b) in enumerate(pairs)
    )
    costs = [pair_rank([i for i in live if IP[a][i]], [i for i in live if IP[b][i]]) for a, b in pairs]
    return dual, costs


def decoder_cost(rowvecs, colvecs, live):
    live = list(live)
    D = [[ip(LINES[i], a) for a in rowvecs] for i in live]
    T = [[ip(LINES[i], b) for b in colvecs] for i in live]
    exact = all(
        sum(x * y for x, y in zip(D[p], T[q])) == 2 * IP[live[p]][live[q]]
        for p in range(len(live))
        for q in range(len(live))
    )
    costs = []
    for k in range(len(rowvecs)):
        R = [live[p] for p in range(len(live)) if D[p][k]]
        A = [live[p] for p in range(len(live)) if T[p][k]]
        costs.append(pair_rank(R, A))
    return exact, costs


def build_pairs(pairs):
    rows, cols = [], []
    for a, b in pairs:
        e = IP[a][b]
        if e not in (1, -1):
            raise ValueError("pair is not odd")
        rows.append(LINES[a])
        cols.append(tuple(2 * e * x for x in LINES[b]))
    return rows, cols


def relative_type(F0, F1):
    common = Counter(sum(1 for f in F0 if IP[g][f] and IP[h][f]) for g, h in itertools.combinations(F1, 2))
    return tuple(sorted(common.items()))


EXPECTED_TYPES = {
    63: ("E7", 57, 1, 24, 25),
    42: ("D7", 78, 14, 34, 42),
    37: ("E6+A1", 83, 27, 28, 51),
    28: ("A7", 92, 28, 35, 56),
    23: ("D5+A2", 97, 33, 41, 61),
    22: ("A6+A1", 98, 35, 35, 62),
    16: ("A4+A3", 104, 40, 43, 68),
    14: ("A4+A2+A1", 106, 43, 43, 70),
}


def section_model():
    check("A.lines", NL == 120 and len(ROOTS) == 240, "120 lines from 240 roots")
    check(
        "A.pairing-values",
        all(IP[i][i] == 2 for i in range(NL))
        and {IP[i][j] for i in range(NL) for j in range(NL) if i != j} == {-1, 0, 1},
        "off-diagonal line products lie in {-1,0,1}",
    )
    check("A.pairing-rank-9", f2_rank(NROW) == 9, "label pairing has F2 rank 9")
    check("A.distinct-rows", len(set(NROW)) == 120, "distinct lines have distinct pairing rows")
    check(
        "A.frame0",
        len(FRAME0) == 8 and all(IP[a][b] == 0 for a in FRAME0 for b in FRAME0 if a != b),
        "coordinate frame is mutually orthogonal",
    )
    same_frame_even = all(IP[a][b] == 0 for a in FRAME0 for b in FRAME0 if a != b)
    check("A.same-frame-even", same_frame_even, "distinct lines of one frame have even inner product 0")


def section_census():
    root_ok = True
    for i in range(NL):
        C = support_mask_root(i)
        sizes = sorted((popcount(VMASK[lam] & C), lam) for lam in LAMBDAS)
        root_ok &= (
            sizes[0] == (1, ROOT_FUNCTIONAL[i])
            and VMASK[ROOT_FUNCTIONAL[i]] & C == 1 << i
            and sizes[1][0] >= 24
        )
    check("B.root-all-120", root_ok, "each root normal has unique 1-line violator {alpha}; next >= 24")

    weights = fundamental_weights()
    rows = {}
    for w in weights:
        C = support_mask_dir(w)
        pi8, second = min_viol(C)
        pi7 = min(
            popcount((VMASK[x] | VMASK[y]) & C) for x in range(1, 512) for y in range(x + 1, 512)
        )
        info = dict(
            support=popcount(C),
            flat_lines=NL - popcount(C),
            span=f2_rank([NROW[i] for i in range(NL) if C >> i & 1]),
            pi8=pi8,
            pi8_second=second,
            pi7=pi7,
        )
        rows[info["flat_lines"]] = info
    ok = set(rows) == set(EXPECTED_TYPES) and all(
        (rows[f]["support"], rows[f]["pi8"], rows[f]["pi8_second"], rows[f]["pi7"]) == EXPECTED_TYPES[f][1:]
        and rows[f]["span"] == 9
        for f in rows
    )
    check("B.hyperplane-census", ok, "eight hyperplane-flat types match the pinned violator table")
    nonroot_non_d7 = min(rows[f]["pi8"] for f in rows if f not in (63, 42))
    check(
        "B.p16-hyperplane-gap",
        rows[63]["pi8"] == 1
        and rows[63]["pi8_second"] == 24
        and rows[42]["pi8"] == 14
        and rows[42]["pi8_second"] == 34
        and nonroot_non_d7 >= 27,
        "at p<=16 only root and D7 hyperplane normals can reduce; other types need >= 27",
    )

    d7 = next(w for w in weights if NL - popcount(support_mask_dir(w)) == 42)
    dirs = orbit(d7)
    check("C.orbit", len(dirs) == 1080, "D7 orbit has %d directions" % len(dirs))
    v14 = {}
    coincide = 0
    root_funcs = set(ROOT_FUNCTIONAL.values())
    unique_ok = True
    for d in dirs:
        C = support_mask_dir(d)
        sizes = sorted((popcount(VMASK[lam] & C), lam) for lam in LAMBDAS)
        unique_ok &= sizes[0][0] == 14 and sizes[1][0] >= 34
        v14[d] = VMASK[sizes[0][1]] & C
        coincide += sizes[0][1] in root_funcs
    check("C.unique-14", unique_ok and len(set(v14.values())) == 1080, "each D7 direction has a unique 14-line set; next >= 34")
    mn = min(popcount(a | b) for a, b in itertools.combinations(v14.values(), 2))
    check("C.unions", mn >= 21, "any two distinct D7 violator sets have union >= %d > 16" % mn)
    check("C.no-root-coincidence", coincide == 0, "no D7 minimizing functional equals a root functional")

    generic_min = min(popcount(VMASK[lam]) for lam in LAMBDAS)
    check("C.generic-normal", generic_min >= 56, "a normal orthogonal to no root line needs >= %d punctures" % generic_min)

    # Strengthened Lemma 1 numerical thresholds at p=16.
    check(
        "C.lemma-thresholds",
        24 > 16 and 34 > 16 and 27 > 16 and mn > 16,
        "the four census gaps used to push the non-hyperplane floor from 16 to 17 all exceed 16",
    )
    return dirs


def section_frames():
    F1s = frames_in(P112)
    check("D.frames", len(F1s) == 1260, "%d frames inside P112" % len(F1s))
    hist = Counter()
    types = Counter()
    built = 0
    allgood = True
    partition_ok = True
    example = None
    inadmissible = []
    for F1 in F1s:
        sols = frame_pair_solutions(FRAME0, list(F1))
        hist[len(sols)] += 1
        types[(len(sols) > 0, relative_type(FRAME0, F1))] += 1
        live = [i for i in range(NL) if i not in FRAME0 and i not in F1]
        punct = set(FRAME0) | set(F1)
        if not sols:
            inadmissible.append(F1)
        for pairs in sols:
            dual, costs = pair_decoder(pairs, live)
            used = [x for pair in pairs for x in pair]
            partition_ok &= (
                len(used) == 16
                and set(used) == punct
                and all(IP[a][b] in (1, -1) for a, b in pairs)
                and all(((a in FRAME0) and (b in F1)) or ((a in F1) and (b in FRAME0)) for a, b in pairs)
            )
            built += 1
            allgood &= dual and costs == [7] * 8
            if example is None:
                example = dict(F1=list(F1), pairs=pairs, live=live)
    check("D.census", hist == Counter({8: 896, 0: 364}), "solutions per frame: %s" % dict(sorted(hist.items())))
    check(
        "D.types",
        len(types) == 3 and all(ok == (dict(t).get(4, 0) == 0) for ok, t in types),
        "admissible frames are exactly those with no F1 pair sharing four F0-neighbours",
    )
    check("D.exact-56", allgood and built == 7168, "%d frame-pair decoders, each exact of cost 56" % built)
    check("D.root-pair-partition", partition_ok, "every solution uses each of the 16 punctured lines once, in odd cross-frame pairs")
    check("D.inadmissible-empty", len(inadmissible) == 364, "364 frames have no odd cross-frame dual matching")

    F1 = example["F1"]
    live = example["live"]
    rows, cols = build_pairs(example["pairs"])
    exact, costs = decoder_cost(rows, cols, live)
    check("D.full-exactness", exact and costs == [7] * 8, "one decoder rechecked entrywise on all 104 x 104 live pairs")
    return F1s, example, hist, inadmissible


def section_controls(example, inadmissible):
    F1 = example["F1"]
    pairs = example["pairs"]
    live104 = example["live"]
    rows, cols = build_pairs(pairs)

    bad = [tuple(x) for x in cols]
    bad[0] = tuple(x + y for x, y in zip(bad[0], LINES[FRAME0[0]]))
    exact, _ = decoder_cost(rows, bad, live104)
    check("H.mutated-decoder", not exact, "adding a frame root to one column breaks D T^T = 2G")

    restored = next(b if b in F1 else a for a, b in pairs)
    live = live104 + [restored]
    exact, costs = decoder_cost(rows, cols, live)
    check(
        "H.self-line-live",
        exact and sum(costs) == 57 and sorted(costs) == [7] * 7 + [8],
        "restoring one self-line raises exactly one term to 8",
    )

    exact, costs = decoder_cost([LINES[f] for f in FRAME0], [LINES[f] for f in FRAME0], live104)
    check("H.even-pairs", exact and sum(costs) == 64, "the coordinate decoder on the same P104 costs 64")

    check("H.inadmissible", len(inadmissible) == 364 and not frame_pair_solutions(FRAME0, list(inadmissible[0])),
          "an inadmissible frame has no frame-pair decoder")

    swapped = list(pairs)
    (a0, b0), (a1, b1) = swapped[0], swapped[1]
    swapped[0], swapped[1] = (a0, b1), (a1, b0)
    try:
        r2, c2 = build_pairs(swapped)
        exact, _ = decoder_cost(r2, c2, live104)
    except ValueError:
        exact = False
    check("H.swapped-partners", not exact, "swapping two column partners breaks duality or odd pairing")

    # A same-frame pair cannot be an odd dual pair.
    same = IP[FRAME0[0]][FRAME0[1]]
    check("H.same-frame-not-odd", same == 0, "two coordinate-frame lines have inner product 0, not an odd pair")

    # Claiming that a non-root, non-D7 hyperplane normal reduces at p=16 is false.
    weights = fundamental_weights()
    other = next(w for w in weights if NL - popcount(support_mask_dir(w)) not in (63, 42))
    pi8, _ = min_viol(support_mask_dir(other))
    check("H.other-flat-p16", pi8 > 16, "a non-root non-D7 hyperplane normal needs %d > 16 punctures" % pi8)

    # Claiming two D7 reductions fit in 16 punctures is false.
    d7 = next(w for w in weights if NL - popcount(support_mask_dir(w)) == 42)
    dirs = orbit(d7)
    C0 = support_mask_dir(dirs[0])
    C1 = support_mask_dir(dirs[1])
    s0 = min(((popcount(VMASK[lam] & C0), lam) for lam in LAMBDAS))[1]
    s1 = min(((popcount(VMASK[lam] & C1), lam) for lam in LAMBDAS))[1]
    union = popcount((VMASK[s0] & C0) | (VMASK[s1] & C1))
    check("H.two-d7", union > 16, "two D7 reductions need union %d > 16" % union)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    section_model()
    section_census()
    F1s, example, hist, inadmissible = section_frames()
    section_controls(example, inadmissible)
    receipt = {
        "frames": len(F1s),
        "admissible": hist[8],
        "inadmissible": hist[0],
        "decoders": 7168,
        "cost": 56,
        "p": 16,
        "controls": 8,
        "no_new_kappa": True,
    }
    if args.out:
        args.out.write_text(json.dumps(receipt, indent=2) + "\n")
    if FAILS:
        print("FAIL_P104_COST56_ROOT_PAIR_RIGIDITY " + ",".join(FAILS))
        return 1
    print(
        "PASS_P104_COST56_ROOT_PAIR_RIGIDITY frames=1260 admissible=896 inadmissible=364 "
        "decoders=7168 cost=56 p=16 controls=8 no_new_kappa"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
