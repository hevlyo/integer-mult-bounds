#!/usr/bin/env python3
"""Exact eight-call floor for every rank-one frame in one four-role lattice.

The check is standard-library arithmetic. It does not write files.
"""

from itertools import product

PASS = (
    "PASS_LATTICE_RANK_ONE_CLASS_FLOOR "
    "classes=5 floor=8 minimizers=64 direct_calls=8 "
    "excluded_classes=3 controls=8 no_new_kappa"
)


def need(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def rank_and_trace(bits):
    """Rank and trace of a row-major 4x4 matrix over F2, packed in 16 bits."""
    rows = [(bits >> (4 * i)) & 15 for i in range(4)]
    rank = 0
    column = 0
    while rank < 4 and column < 4:
        pivot = next((i for i in range(rank, 4) if (rows[i] >> column) & 1), None)
        if pivot is None:
            column += 1
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(4):
            if i != rank and (rows[i] >> column) & 1:
                rows[i] ^= rows[rank]
        rank += 1
        column += 1
    trace = sum((bits >> (5 * i)) & 1 for i in range(4))
    return rank, trace


def rho_table():
    table = [0] * 65536
    for bits in range(65536):
        rank, trace = rank_and_trace(bits)
        # Smallest m >= rank with m ≡ trace (mod 2). Each rank-one idempotent
        # has rank 1 and odd trace, so a sum of m of them obeys this.
        table[bits] = rank + ((rank - trace) & 1)
        need(table[bits] % 2 == trace % 2, "rho parity")
        need(table[bits] >= rank and table[bits] - rank in (0, 1), "rho gap")
    return table


# Target parities in the basis (A, B, P). Roles are 0..3.
PA = (1 << 0) | (1 << 15)       # diag(1, 0, 0, 1)
PB = (1 << 5) | (1 << 10)       # diag(0, 1, 1, 0)
PP = (1 << 0) | (1 << 5) | (1 << 10) | (1 << 15)


def floor_over_q(rho, target_a, target_b, target_p):
    best = 99
    count = 0
    for mask in range(65536):
        total = (
            rho[target_a ^ mask]
            + rho[target_b ^ mask]
            + rho[target_p ^ mask]
            + rho[mask]
        )
        if total < best:
            best = total
            count = 1
        elif total == best:
            count += 1
    return best, count


def polynomial_det_identity():
    """(2a+p)(2b+p) - p^2 = 2(p(a+b) + 2ab) as integer polynomials.

    Both sides have total degree 2, so agreement on {0,1,2}^3 is identity.
    """
    for a, b, p in product(range(3), repeat=3):
        cleared = (2 * a + p) * (2 * b + p) - p * p
        doubled = 2 * (p * (a + b) + 2 * a * b)
        need(cleared == doubled, "determinant identity")


def monomials(terms):
    acc = {}
    for coeff, powers in terms:
        key = tuple(sorted(powers))
        acc[key] = acc.get(key, 0) + coeff
    return {powers: coeff for powers, coeff in acc.items() if coeff}


def poly_mul(left, right):
    return monomials(
        (c1 * c2, p1 + p2)
        for p1, c1 in left.items()
        for p2, c2 in right.items()
    )


def poly_add(left, right, scale=1):
    return monomials(
        [(c, p) for p, c in left.items()]
        + [(scale * c, p) for p, c in right.items()]
    )


def lin(name, coeff, constant=0):
    terms = [(coeff, (name,))]
    if constant:
        terms.append((constant, ()))
    return monomials(terms)


def impossible_odd_mixed_classes():
    """pi(a+b) + 2ab is odd on classes (1,0,1) and (0,1,1).

    Both classes have odd a+b. Substituting that common shape
    a+b = 2(u+v)+1 and pi = 2w+1 makes every nonconstant coefficient even
    and the constant term odd, so the value cannot be zero.
    """
    a, b, p = lin("a", 1), lin("b", 1), lin("p", 1)
    value = poly_add(poly_mul(p, poly_add(a, b)), poly_mul(a, b), 2)
    linear = poly_mul(p, poly_add(a, b))
    need(poly_add(value, linear, -1) == monomials([(2, ("a", "b"))]), "difference is 2ab")
    # a+b = 2s+1 and pi = 2w+1. Both excluded classes have this shape of a+b.
    s, w = lin("s", 2), lin("w", 2)
    a_plus_b = poly_add(s, monomials([(1, ())]))
    pi = poly_add(w, monomials([(1, ())]))
    expanded = poly_mul(pi, a_plus_b)
    # The 2ab term is even, so it cannot cancel the odd constant above.
    need(all(coeff % 2 == 0 for powers, coeff in expanded.items() if powers), "shape is even off the constant")
    need(expanded.get((), 0) % 2 == 1, "shape has odd constant")


def impossible_class_110():
    """No integers a ≡ b ≡ 1 and pi ≡ 0 satisfy pi(a+b) + 2ab = 0."""
    one = monomials([(1, ())])
    u, v = lin("u", 1), lin("v", 1)
    a, b, pi = poly_add(lin("u", 2), one), poly_add(lin("v", 2), one), lin("w", 2)
    original = poly_add(poly_mul(pi, poly_add(a, b)), poly_mul(a, b), 2)
    bracket = poly_add(poly_mul(pi, poly_add(poly_add(u, v), one)), poly_mul(a, b))
    need(original == poly_add(monomials([]), bracket, 2), "class 110 value is twice the bracket")
    # (2u+1)(2v+1) = 1 + even, and the remaining bracket term is visibly a multiple of 2.
    product = poly_mul(a, b)
    need(product.get((), 0) % 2 == 1, "bracket product has odd constant")
    need(all(coeff % 2 == 0 for powers, coeff in product.items() if powers), "bracket product is otherwise even")
    rest = poly_mul(pi, poly_add(poly_add(u, v), one))
    need(rest and all(coeff % 2 == 0 for coeff in rest.values()), "remaining bracket term is even")


def rank_one_witnesses():
    """One lattice point in each surviving class, checked by the determinant equation."""
    witnesses = {
        (0, 0, 0): (0, 0, 2),     # 2P
        (1, 0, 0): (1, 0, 0),     # A
        (0, 1, 0): (0, 1, 0),     # B
        (0, 0, 1): (0, 0, 1),     # P
        (1, 1, 1): (1, 1, -1),    # Q = A + B - P
    }
    for parity, (a, b, p) in witnesses.items():
        need((a & 1, b & 1, p & 1) == parity, "witness parity")
        need(p * (a + b) + 2 * a * b == 0, "witness is rank one")
        need((a, b, p) != (0, 0, 0), "witness is nonzero")
    return witnesses


def idempotent_census(rho):
    found = []
    seen = set()
    traces = set()
    for x in range(1, 16):
        for y in range(16):
            if bin(x & y).count("1") % 2 != 1:
                continue
            bits = 0
            for i in range(4):
                if (x >> i) & 1 == 0:
                    continue
                for j in range(4):
                    if (y >> j) & 1:
                        bits |= 1 << (4 * i + j)
            rank, trace = rank_and_trace(bits)
            need(rank == 1 and trace % 2 == 1 and rho[bits] == 1, "idempotent shape")
            traces.add(trace)
            square = 0
            for i in range(4):
                for j in range(4):
                    acc = 0
                    for k in range(4):
                        acc ^= ((bits >> (4 * i + k)) & 1) & ((bits >> (4 * k + j)) & 1)
                    square |= acc << (4 * i + j)
            need(square == bits, "idempotent square")
            seen.add(bits)
            found.append(bits)
    need(len(found) == 120 and len(seen) == 120, "expected 120 rank-one idempotents")
    need(traces == {1, 3}, "idempotent traces are the odd values 1 and 3")
    # All-ones has dot product 0, so it is not a legal projector. Trace would be 0.
    ones = 0xFFFF
    need(ones not in seen, "all-ones was accepted")
    need(rank_and_trace(ones) == (1, 4) and rho[ones] == 2, "all-ones rho")


def algebra_mul(left, right):
    acc = set()
    for a1, b1, p1 in left:
        for a2, b2, p2 in right:
            term = (a1 + a2, b1 + b2, p1 + p2)
            if term in acc:
                acc.remove(term)
            else:
                acc.add(term)
    return frozenset(acc)


def algebra_add(left, right):
    return left.symmetric_difference(right)


ZERO = frozenset()
ONE = frozenset([(0, 0, 0)])
A = frozenset([(1, 0, 0)])
B = frozenset([(0, 1, 0)])
P = frozenset([(0, 0, 1)])
Q = frozenset([(1, 1, -1)])
TWO_P = frozenset([(0, 0, 2)])


def eye():
    return tuple(tuple(ONE if i == j else ZERO for j in range(4)) for i in range(4))


def coordinate_factor(label, role):
    rows = [list(row) for row in eye()]
    rows[role][role] = label
    return tuple(tuple(row) for row in rows)


def mat_mul(left, right):
    out = []
    for i in range(4):
        row = []
        for j in range(4):
            acc = ZERO
            for k in range(4):
                acc = algebra_add(acc, algebra_mul(left[i][k], right[k][j]))
            row.append(acc)
        out.append(tuple(row))
    return tuple(out)


def direct_word():
    # Two coordinate calls per role. Exponents add because the projectors are disjoint.
    return (
        (A, 0), (P, 0),
        (A, 1), (Q, 1),
        (B, 2), (P, 2),
        (B, 3), (Q, 3),
    )


def group_sum(left, right):
    (a1, b1, p1), = left
    (a2, b2, p2), = right
    return frozenset([(a1 + a2, b1 + b2, p1 + p2)])


def target_diagonal():
    return (group_sum(A, P), group_sum(A, Q), group_sum(B, P), group_sum(B, Q))


def multiply_word(calls):
    acc = eye()
    for label, role in calls:
        acc = mat_mul(coordinate_factor(label, role), acc)
    return acc


def assert_diagonal(matrix, diagonal):
    for i in range(4):
        for j in range(4):
            expected = diagonal[i] if i == j else ZERO
            need(matrix[i][j] == expected, "direct word mismatch at %d,%d" % (i, j))


def splitting_examples(rho):
    """rho(X) + rho(X+M) >= rho(M), with equality at X = 0.

    Column proof: every column of M is a column of X plus a column of X+M,
    so the image of M sits in the sum of those images. Trace adds in F2, and
    rho is the least integer of the correct parity above the rank.
    """
    samples = [0, PA, PB, PP, 1, 0xFFFF, (1 << 1), (1 << 4) | (1 << 1)]
    for mask in range(65536):
        need(rho[0] + rho[mask] == rho[mask], "X=0 misses rho")
    parity_gaps = 0
    for mask in samples:
        for other in range(256):
            need(rho[other] + rho[other ^ mask] >= rho[mask], "splitting sample")
        rank_m, _ = rank_and_trace(mask)
        # A rank-1 trace-0 matrix has rank-sum 1 against 0, while rho is 2.
        if rank_m == 1 and rho[mask] == 2:
            need(rank_m < rho[mask], "parity gap sample")
            parity_gaps += 1
    need(parity_gaps >= 1, "no parity-gap sample")


def fictional_class_witness(rho):
    """Class (1,0,1) is unrealizable in Lambda, but its relaxation total is 6."""
    extra = PA
    mask = 0
    total = (
        rho[PA ^ mask ^ extra]
        + rho[PB ^ mask]
        + rho[PP ^ mask ^ extra]
        + rho[mask]
        + rho[extra]
    )
    need(total == 6, "fictional class witness")
    need(total < 8, "fictional class did not undercut")


def main():
    polynomial_det_identity()
    impossible_odd_mixed_classes()
    impossible_class_110()
    witnesses = rank_one_witnesses()
    need(len(witnesses) == 5, "class count")
    rho = rho_table()
    best, count = floor_over_q(rho, PA, PB, PP)
    need(best == 8 and count == 64, "four-label floor")
    zero_best, _ = floor_over_q(rho, 0, 0, 0)
    need(zero_best == 0, "zero target floor")
    one = 1 << 0
    single_best, _ = floor_over_q(rho, one, 0, 0)
    need(single_best == 1, "single-role floor")
    idempotent_census(rho)
    direct_q = (1 << 5) | (1 << 15)
    direct_total = rho[PA ^ direct_q] + rho[PB ^ direct_q] + rho[PP ^ direct_q] + rho[direct_q]
    need(direct_total == 8, "direct mask is not minimal")
    produced = multiply_word(direct_word())
    assert_diagonal(produced, target_diagonal())
    calls = list(direct_word())
    shortened = multiply_word(calls[:-1])
    need(shortened != produced, "dropped call still matched")
    replaced = list(calls)
    replaced[1] = (TWO_P, 0)
    need(multiply_word(replaced) != produced, "class-zero label substituted for P")
    splitting_examples(rho)
    fictional_class_witness(rho)
    need(PA ^ PP == PB, "target parity relation")
    print(PASS)


if __name__ == "__main__":
    main()
