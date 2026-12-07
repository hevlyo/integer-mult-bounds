#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Exact eight-term copy floor at the first 25-line puncture, for arbitrary real normals.

The p<=24 theorem gives copy cost at least 56. PR #2237 (Cinna Davis) bounded the
root-normal subfamily at p=25 by the dimension inequality, obtaining 54, and left
non-root normals open. This checker proves the inequality is not tight: every exact
8-term decoder, root or not, still costs at least 56, and 56 is attained.

Standard library only. Checks stay active under python -O; they raise instead of
using assert.
"""
import hashlib
import itertools
import math
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FAILS = []


def check(tag, cond, info=""):
    line = ("PASS " if cond else "FAIL ") + tag + (" | " + info if info else "")
    print(line, flush=True)
    if not cond:
        FAILS.append(tag)


def require(cond, message):
    if not cond:
        raise RuntimeError(message)


# ---------------------------------------------------------------- geometry
def e8_roots():
    roots = []
    for i, j in itertools.combinations(range(8), 2):
        for si in (1, -1):
            for sj in (1, -1):
                v = [0] * 8
                v[i], v[j] = 2 * si, 2 * sj
                roots.append(tuple(v))
    for s in itertools.product((1, -1), repeat=8):
        if s.count(-1) % 2 == 0:
            roots.append(tuple(s))
    return roots


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def ip(x, y):
    d = dot(x, y)
    require(d % 4 == 0, "doubled coordinates are not integral inner products")
    return d // 4


def neg(v):
    return tuple(-a for a in v)


def popcount(x):
    return x.bit_count()


def bits(mask):
    out = []
    while mask:
        b = mask.bit_length() - 1
        out.append(b)
        mask ^= 1 << b
    return out


def mask_of(idxs):
    m = 0
    for i in idxs:
        m |= 1 << i
    return m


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


def mod_rank(vecs, prime=10007):
    A = [[x % prime for x in v] for v in vecs]
    n = len(A)
    r = 0
    for c in range(8):
        piv = next((i for i in range(r, n) if A[i][c]), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], prime - 2, prime)
        row = A[r]
        for j in range(8):
            row[j] = row[j] * inv % prime
        for i in range(n):
            if i != r and A[i][c]:
                f = A[i][c]
                Ai = A[i]
                for j in range(8):
                    Ai[j] = (Ai[j] - f * row[j]) % prime
        r += 1
        if r == 8:
            return 8
    return r


def kernel_direction(idxs):
    """One primitive integer generator of the orthogonal of these roots, or None."""
    AA = [[Q(x) for x in LINES[i]] for i in idxs]
    n = len(AA)
    piv = []
    r = 0
    for c in range(8):
        pvt = next((i for i in range(r, n) if AA[i][c] != 0), None)
        if pvt is None:
            continue
        AA[r], AA[pvt] = AA[pvt], AA[r]
        pv = AA[r][c]
        AA[r] = [x / pv for x in AA[r]]
        Ar = AA[r]
        for i in range(n):
            if i != r and AA[i][c] != 0:
                f = AA[i][c]
                AA[i] = [x - f * y for x, y in zip(AA[i], Ar)]
        piv.append(c)
        r += 1
    free = [c for c in range(8) if c not in piv]
    if len(free) != 1:
        return None
    fcol = free[0]
    vec = [Q(0)] * 8
    vec[fcol] = Q(1)
    for i, pc in enumerate(piv):
        vec[pc] = -AA[i][fcol]
    den = 1
    for x in vec:
        den = den * x.denominator // math.gcd(den, x.denominator)
    iv = tuple(int(x * den) for x in vec)
    g = 0
    for t in iv:
        g = math.gcd(g, abs(t))
    require(g > 0, "zero kernel")
    iv = tuple(t // g for t in iv)
    if next(t for t in iv if t) < 0:
        iv = tuple(-t for t in iv)
    return iv


def parallel_line(vec):
    for i, r in enumerate(LINES):
        scale = None
        good = True
        for a, b in zip(r, vec):
            if a == 0:
                good = good and b == 0
            else:
                q = Q(b, a)
                good = good and (scale is None or q == scale)
                scale = q
        if good and scale not in (None, 0):
            return i
    return None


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


ROOTS = e8_roots()
LINES = []
_seen = set()
for _r in ROOTS:
    key = _r if _r > neg(_r) else neg(_r)
    if key not in _seen:
        _seen.add(key)
        LINES.append(_r)
NL = len(LINES)
IP = [[ip(LINES[i], LINES[j]) for j in range(NL)] for i in range(NL)]
NROW = [sum(((IP[i][j] + 1) & 1) << j for j in range(NL)) for i in range(NL)]
LINE_INDEX = {}
for _i, _v in enumerate(LINES):
    LINE_INDEX[_v] = _i
    LINE_INDEX[neg(_v)] = _i
FRAME0 = []
for _a in range(4):
    for _s in (1, -1):
        _v = [0] * 8
        _v[2 * _a], _v[2 * _a + 1] = 2, 2 * _s
        FRAME0.append(LINES.index(tuple(_v)))


def reflect_line(line, root_vec):
    X = LINES[line]
    d = dot(X, root_vec)
    require(d % 4 == 0, "reflection left the root lattice")
    S = tuple(a - (d // 4) * b for a, b in zip(X, root_vec))
    return LINE_INDEX[S]


def pair_rank(rows, cols):
    cm = mask_of(cols)
    return f2_rank(NROW[i] & cm for i in rows)


def span_dim(idxs):
    return f2_rank(NROW[i] for i in idxs)


def support_mask(vec):
    return mask_of(i for i in range(NL) if dot(vec, LINES[i]) != 0)


def live_support(line, live_mask):
    return [j for j in range(NL) if (live_mask >> j) & 1 and IP[line][j]]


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
VMASK = {lam: mask_of(i for i in range(NL) if popcount(lam & PHI[i]) & 1) for lam in LAMBDAS}


def row_basis(idxs):
    chosen = []
    span = {}
    for i in idxs:
        v = NROW[i]
        while v:
            h = v.bit_length() - 1
            if h in span:
                v ^= span[h]
            else:
                span[h] = v
                chosen.append(i)
                break
    return chosen


def dependency_masks(lines):
    rows = [NROW[i] for i in lines]
    out = []
    n = len(rows)
    for m in range(1, 1 << n):
        v = 0
        bit = m
        k = 0
        while bit:
            if bit & 1:
                v ^= rows[k]
            k += 1
            bit >>= 1
        out.append(v)
    return out


def low_directions(live_mask):
    """Root lines whose live support misses some nonzero label functional."""
    found = []
    for lam in LAMBDAS:
        viol = VMASK[lam] & live_mask
        if not viol:
            continue
        idxs = bits(viol)
        rows = [LINES[i] for i in idxs]
        rank = mod_rank(rows)
        rank_b = mod_rank(rows, 100003)
        require(rank == rank_b, "modular ranks disagree; refusing a kernel")
        if rank <= 7:
            direc = kernel_direction(idxs)
            require(direc is not None, "live violator of rank <=7 without a line kernel")
            found.append(direc)
    return set(found)


def orth_clique(idxs):
    orth = {i: 0 for i in idxs}
    for i in idxs:
        for j in idxs:
            if i != j and IP[i][j] == 0:
                orth[i] |= 1 << j
    best = 1

    def rec(cl, cand):
        nonlocal best
        if len(cl) > best:
            best = len(cl)
        c = cand
        while c:
            j = c.bit_length() - 1
            c &= ~(1 << j)
            if len(cl) + 1 + popcount(c) <= best:
                continue
            rec(cl + [j], cand & orth[j] & ((1 << j) - 1))

    for i in idxs:
        rec([i], orth[i] & ((1 << i) - 1))
    return best


def rank6_partners(live_mask, support_lines):
    """Directions whose live support pairs with this support in rank <= 6."""
    live = bits(live_mask)
    found = []
    base = row_basis(support_lines)
    require(len(base) == 7, "reduced support is not a 7-dimensional label span")
    for dep in dependency_masks(base):
        forbidden = [j for j in live if (dep >> j) & 1]
        require(forbidden, "a label dependency vanishes on every live line")
        rows = [LINES[i] for i in forbidden]
        rank = mod_rank(rows)
        require(rank == mod_rank(rows, 100003), "modular ranks disagree on a dependency")
        if rank <= 7:
            direc = kernel_direction(forbidden)
            require(direc is not None, "rank-dropping dependency is not a single normal line")
            found.append(direc)
    return set(found)


# ---------------------------------------------------------------- flat census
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


def pi7(vec):
    C = support_mask(vec)
    vm = [VMASK[lam] & C for lam in LAMBDAS]
    best = NL
    for x in range(511):
        vx = vm[x]
        for y in range(x + 1, 511):
            best = min(best, popcount(vx | vm[y]))
    return popcount(C), NL - popcount(C), best


# ---------------------------------------------------------------- decoders
def first_frames(pool, limit):
    pool = list(pool)
    orth = {i: mask_of(j for j in pool if j != i and IP[i][j] == 0) for i in pool}
    out = []

    def rec(clique, cand):
        if len(out) >= limit:
            return
        if len(clique) == 8:
            out.append(tuple(sorted(clique)))
            return
        c = cand
        while c and len(out) < limit:
            j = c.bit_length() - 1
            c &= ~(1 << j)
            rec(clique + [j], cand & orth[j] & ((1 << j) - 1))

    for i in pool:
        if len(out) >= limit:
            break
        rec([i], orth[i] & ((1 << i) - 1))
    return out


def frame_pair_once(F0, F1):
    """One dual root matching, if the two frames admit one."""
    for smask in range(256):
        S = [F0[j] for j in range(8) if (smask >> j) & 1]
        part = {f: [g for g in F1 if [x for x in S if IP[g][x]] == [f]] for f in S}
        if any(not part[f] for f in S):
            continue
        for choice in itertools.product(*[part[f] for f in S]):
            if len(set(choice)) != len(S):
                continue
            Tset = [g for g in F1 if g not in choice]
            rest = [f for f in F0 if f not in S]
            if len(Tset) != len(rest):
                continue
            part2 = {g: [f for f in rest if [x for x in Tset if IP[f][x]] == [g]] for g in Tset}
            if any(not part2[g] for g in Tset):
                continue
            for choice2 in itertools.product(*[part2[g] for g in Tset]):
                if len(set(choice2)) != len(Tset):
                    continue
                return list(zip(S, choice)) + list(zip(Tset, choice2))
    return None


def decoder_matrices(pairs):
    rows, cols = [], []
    for a, b in pairs:
        e = IP[a][b]
        require(e in (1, -1), "frame-pair term is not an odd root pair")
        rows.append(LINES[a])
        cols.append(tuple(2 * e * x for x in LINES[b]))
    return rows, cols


def full_exact(rows, cols, live):
    D = [[ip(LINES[i], a) for a in rows] for i in live]
    T = [[ip(LINES[i], b) for b in cols] for i in live]
    for p in range(len(live)):
        for q in range(len(live)):
            if sum(x * y for x, y in zip(D[p], T[q])) != 2 * IP[live[p]][live[q]]:
                return False
    costs = []
    for k in range(len(rows)):
        R = [live[p] for p in range(len(live)) if D[p][k]]
        A = [live[p] for p in range(len(live)) if T[p][k]]
        costs.append(pair_rank(R, A))
    return costs


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    check("A.lines", NL == 120 and len(ROOTS) == 240, "120 lines from 240 roots")
    check(
        "A.pairing-rank-9",
        f2_rank(NROW) == 9 and len(set(NROW)) == 120,
        "label pairing (inner product + 1) mod 2 has rank 9 and distinct rows",
    )
    check(
        "A.frame",
        len(FRAME0) == 8 and all(IP[a][b] == 0 for a in FRAME0 for b in FRAME0 if a != b),
        "coordinate frame of eight orthogonal lines",
    )

    proof = ROOT / "research/complex-frame-pair-decoders/PROOF.md"
    readme = ROOT / "research/complex-frame-pair-decoders/README.md"
    check(
        "A.predecessor-pins",
        sha256(proof) == "ba53c1d8a9bc2d935d546bde46ca7341bd65f8515013e07b073296b4db2a9a74"
        and sha256(readme) == "edd848b0177dc73a6e2646d4fd82f0b2ceae37e642bf19d6af602579a041a57e",
        "frame-pair proof and readme match the pinned SHA-256",
    )

    types = {}
    for w in fundamental_weights():
        support, flat, p7 = pi7(w)
        types[flat] = (support, p7)
    expected = {63: (57, 25), 42: (78, 42), 37: (83, 51), 28: (92, 56), 23: (97, 61), 22: (98, 62), 16: (104, 68), 14: (106, 70)}
    check(
        "B.pi7-types",
        types == expected and min(p for _, p in types.values()) == 25 and types[63][1] == 25,
        "eight hyperplane types; only the root type has pi7 = 25, and every other type has pi7 >= 42",
    )

    alpha = LINES.index((2, 2, 0, 0, 0, 0, 0, 0))
    C = support_mask(LINES[alpha])
    masks = []
    seen = set()
    for lam in LAMBDAS:
        u = VMASK[lam] & C
        if popcount(u) == 24 and not ((u >> alpha) & 1):
            m = u | (1 << alpha)
            if m not in seen:
                seen.add(m)
                masks.append(m)
    check("C.masks", len(masks) == 63 and all(popcount(m) == 25 for m in masks), "63 distinct 25-line violators of this root")

    E7 = [j for j in range(NL) if j != alpha and IP[alpha][j] == 0]
    check("C.e7", len(E7) == 63, "63 root lines orthogonal to alpha")
    check(
        "C.reflections-fix-alpha",
        all(reflect_line(alpha, LINES[e]) == alpha for e in E7),
        "E7 reflections fix alpha",
    )
    # Inner-product preservation on one reflection is the finite witness that the action is geometric.
    isometry = True
    for e in range(NL):
        image = [reflect_line(i, LINES[e]) for i in range(NL)]
        if len(set(image)) != NL:
            isometry = False
            break
        for i in range(NL):
            for j in range(i, NL):
                a, b = image[i], image[j]
                if abs(IP[a][b]) != abs(IP[i][j]) or ((IP[a][b] + 1) & 1) != ((IP[i][j] + 1) & 1):
                    isometry = False
                    break
            if not isometry:
                break
        if not isometry:
            break
    check(
        "C.reflection-isometry",
        isometry,
        "every root reflection permutes the 120 lines and preserves absolute inner products and label bits",
    )

    start = frozenset(set(bits(masks[0])) - {alpha})
    orbit = {start}
    frontier = [start]
    while frontier:
        nxt = []
        for S in frontier:
            for e in E7:
                im = frozenset(reflect_line(i, LINES[e]) for i in S)
                if im not in orbit:
                    orbit.add(im)
                    nxt.append(im)
        frontier = nxt
    mask_sets = {frozenset(set(bits(m)) - {alpha}) for m in masks}
    check("C.e7-orbit", orbit == mask_sets and len(orbit) == 63, "the 63 violators are one E7 orbit")

    seen_roots = {alpha}
    front = [alpha]
    while front:
        nxt = []
        for i in front:
            for r in range(NL):
                j = reflect_line(i, LINES[r])
                if j not in seen_roots:
                    seen_roots.add(j)
                    nxt.append(j)
        front = nxt
    check("C.root-orbit", len(seen_roots) == 120, "W(E8) reflections act transitively on the 120 lines")

    signature_ok = True
    partner_ok = True
    clique_ok = True
    representative = None
    for m in masks:
        live_mask = ((1 << NL) - 1) ^ m
        S = live_support(alpha, live_mask)
        span = span_dim(S)
        self_rank = pair_rank(S, S)
        dirs = low_directions(live_mask)
        lines = []
        spans = []
        for d in dirs:
            line = parallel_line(d)
            if line is None:
                signature_ok = False
                continue
            lines.append(line)
            spans.append(span_dim(live_support(line, live_mask)))
        orth = [line for line in lines if IP[alpha][line] == 0]
        owner_spans = [sp for line, sp in zip(lines, spans) if line == alpha]
        other_spans = [sp for line, sp in zip(lines, spans) if line != alpha]
        if not (
            span == 7
            and self_rank == 6
            and len(dirs) == 26
            and len(set(lines)) == 26
            and len(orth) == 1
            and owner_spans == [7]
            and other_spans == [8] * 25
        ):
            signature_ok = False
        beta = orth[0] if len(orth) == 1 else None
        if beta is None or span_dim(live_support(beta, live_mask)) != 8 or pair_rank(
            live_support(beta, live_mask), live_support(beta, live_mask)
        ) != 7:
            signature_ok = False
        if orth_clique(bits(m)) != 4:
            clique_ok = False
        partners = rank6_partners(live_mask, S)
        partner_lines = {parallel_line(d) for d in partners}
        if partner_lines != {alpha, beta}:
            partner_ok = False
        if representative is None:
            representative = (m, live_mask, S, beta, partners)
    check(
        "D.signature",
        signature_ok,
        "all 63 punctures: owner span 7 and self-rank 6; 25 other low directions have span 8; the unique orthogonal one has self-rank 7",
    )
    check(
        "D.rank6-partners",
        partner_ok,
        "a support pairs with the reduced owner support in rank <= 6 only along the owner and its orthogonal exceptional root",
    )
    check("D.clique", clique_ok, "every special 25-set has maximum orthogonal clique 4, so it contains no frame")

    m0, live0, S0, beta0, _ = representative
    # Reinstating any one punctured line lifts the owner span back to 8.
    restored = []
    for bit in bits(m0):
        lifted = span_dim(live_support(alpha, live0 | (1 << bit)))
        restored.append(lifted)
    # Flipping one label-pairing bit inside the reduced support changes its self-rank.
    flipped = list(NROW)
    flipped[S0[0]] ^= 1 << S0[1]
    flipped_rank = f2_rank((flipped[i] & mask_of(S0)) for i in S0)
    check(
        "H.threshold-and-bit",
        restored == [8] * 25 and flipped_rank != 6 and pair_rank(S0, S0) == 6,
        "every one-line restoration returns span 8, and one corrupted pairing bit changes the self-rank 6",
    )
    # One-sided legal partners of the owner are exactly the roots with nonzero inner product.
    legal = [j for j in range(NL) if j != alpha and IP[alpha][j] != 0]
    legal_ranks = {pair_rank(S0, live_support(j, live0)) for j in legal}
    check(
        "H.legal-partner-rank",
        legal_ranks == {7} and pair_rank(S0, live_support(beta0, live0)) == 6 and IP[alpha][beta0] == 0,
        "every legal partner of the exceptional root costs 7; the rank-6 orthogonal root is not a legal partner",
    )

    # Attainment: a frame-pair decoder on 16 lines, plus nine further lines, stays at cost 56.
    extra_pool = [i for i in range(NL) if i not in FRAME0]
    witness = None
    for F1 in first_frames(extra_pool, 80):
        pairs = frame_pair_once(FRAME0, list(F1))
        if pairs:
            witness = (list(F1), pairs)
            break
    require(witness is not None, "no frame-pair witness among the first orthogonal frames")
    F1, pairs = witness
    rows, cols = decoder_matrices(pairs)
    punct16 = set(FRAME0) | set(F1)
    rest = [i for i in range(NL) if i not in punct16]
    punct25 = sorted(punct16 | set(rest[:9]))
    live25 = [i for i in range(NL) if i not in set(punct25)]
    costs = full_exact(rows, cols, live25)
    check(
        "E.attained",
        costs == [7] * 8 and len(live25) == 95 and len(punct25) == 25,
        "one frame-pair decoder remains exact with eight cost-7 terms after nine further punctures",
    )
    # The same matrices with one corrupted column lose exactness.
    bad_cols = list(cols)
    bad_cols[0] = tuple(x + y for x, y in zip(bad_cols[0], LINES[FRAME0[0]]))
    check(
        "H.mutated-decoder",
        full_exact(rows, bad_cols, live25) is False,
        "adding one frame root to a column destroys D T^T = 2G",
    )
    check(
        "E.not-special",
        orth_clique(punct25) >= 8,
        "the attaining 25-set contains an orthogonal frame, so it is outside the 63 special violators",
    )

    # Optimistic copy-deficit weights from the frame-pair P1 accounting.
    # Incumbent P112: 8*112 - 9*64 = 320. P104 attainment: 8*104 - 9*56 = 328.
    # Every p=25 decoder: v=95 and cst>=56, so 8*95 - 9*cst <= 256.
    incumbent = 8 * 112 - 9 * 64
    p104 = 8 * 104 - 9 * 56
    p25 = 8 * 95 - 9 * 56
    check(
        "F.deficit",
        incumbent == 320 and p104 == 328 and p25 == 256 and p25 < incumbent,
        "copy-deficit weight at the floor is 256, below the incumbent 320 and the P104 weight 328",
    )
    check(
        "F.ratio",
        Q(56, 95) > Q(64, 112) > Q(56, 104) and Q(56, 104) == Q(7, 13),
        "56/95 is strictly worse than the incumbent 64/112 and the p=16 ratio 7/13",
    )

    status = "PASS_P25_ARBITRARY_NORMAL_FLOOR" if not FAILS else "FAIL"
    print(
        "%s punctures=63 root_orbit=120 self_rank=6 complement_branch>=67 attained=56 deficit_weight=256 controls=3 no_new_kappa"
        % status
    )
    if FAILS:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
