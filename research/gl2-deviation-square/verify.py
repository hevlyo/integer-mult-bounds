#!/usr/bin/env python3
"""Length-two GL2(F2) deviations equal their length-four squares.

The paid coefficients alpha(a)=[a]+1 and alpha(b)=[b]+1 satisfy
alpha(a)**2 = alpha(b)**2 = 0, alpha(a)alpha(b) = (alpha(a)alpha(b))**2 and
alpha(b)alpha(a) = (alpha(b)alpha(a))**2. The commutator [ab]+[ba] is therefore
a length-four product. No linear functional kills every product of three or
more factors while surviving on that commutator. Standard library only.
"""

from itertools import product

A = ((1, 1), (0, 1))
B = ((1, 0), (1, 1))
EYE = ((1, 0), (0, 1))


def require(ok, message):
    if not ok:
        raise SystemExit("FAIL: " + message)


def matmul(left, right):
    return tuple(
        tuple((left[i][0] & right[0][j]) ^ (left[i][1] & right[1][j]) for j in range(2))
        for i in range(2)
    )


def close_group():
    found = [EYE]
    seen = {EYE}
    queue = [EYE]
    while queue:
        current = queue.pop()
        for generator in (A, B):
            nxt = matmul(generator, current)
            if nxt not in seen:
                seen.add(nxt)
                found.append(nxt)
                queue.append(nxt)
    require(len(found) == 6, "GL2(F2) did not close at six elements")
    return found


def multiply_masks(elements):
    index = {element: i for i, element in enumerate(elements)}

    def multiply(left, right):
        out = 0
        for i, left_element in enumerate(elements):
            if (left >> i) & 1:
                for j, right_element in enumerate(elements):
                    if (right >> j) & 1:
                        out ^= 1 << index[matmul(left_element, right_element)]
        return out

    return multiply


def word(multiply, factors):
    value = factors[0]
    for factor in factors[1:]:
        value = multiply(value, factor)
    return value


def gaussian(vectors, width):
    rows = []
    for raw in vectors:
        value = raw
        for pivot_col, pivot_row in rows:
            if (value >> pivot_col) & 1:
                value ^= pivot_row
        if value == 0:
            continue
        pivot_col = next(col for col in range(width) if (value >> col) & 1)
        rows = [
            (col, row ^ value if (row >> pivot_col) & 1 else row)
            for col, row in rows
        ]
        rows.append((pivot_col, value))
        rows.sort()
    return [row for _, row in rows]


def in_span(vector, basis, width):
    value = vector
    for row in basis:
        pivot_col = next(col for col in range(width) if (row >> col) & 1)
        if (value >> pivot_col) & 1:
            value ^= row
    return value == 0


def products(multiply, alpha, length):
    masks = []
    for letters in product(("a", "b"), repeat=length):
        masks.append(word(multiply, [alpha[letter] for letter in letters]))
    return masks


def ideal_dimensions(width, multiply):
    even = [mask for mask in range(1 << width) if bin(mask).count("1") % 2 == 0]
    basis_j = gaussian(even, width)
    basis2 = gaussian([multiply(x, y) for x in basis_j for y in basis_j], width)
    basis3 = gaussian([multiply(x, y) for x in basis2 for y in basis_j], width)
    return len(basis_j), len(basis2), len(basis3)


def main():
    elements = close_group()
    index = {element: i for i, element in enumerate(elements)}
    multiply = multiply_masks(elements)
    identity = 1 << index[EYE]
    require(matmul(A, A) == EYE and matmul(B, B) == EYE, "generator order")
    swap = matmul(A, matmul(B, A))
    require(swap == matmul(B, matmul(A, B)) and swap not in (EYE, A, B), "aba = bab")
    ab = matmul(A, B)
    ba = matmul(B, A)
    require(len({EYE, A, B, ab, ba, swap}) == 6, "address elements collapsed")

    alpha = {
        "a": (1 << index[A]) ^ identity,
        "b": (1 << index[B]) ^ identity,
    }
    require(multiply(alpha["a"], alpha["a"]) == 0, "alpha(a) is not nilpotent")
    require(multiply(alpha["b"], alpha["b"]) == 0, "alpha(b) is not nilpotent")
    ab_coeff = multiply(alpha["a"], alpha["b"])
    ba_coeff = multiply(alpha["b"], alpha["a"])
    require(ab_coeff != ba_coeff, "the two orders already commute")
    ab_square = word(multiply, [alpha["a"], alpha["b"], alpha["a"], alpha["b"]])
    ba_square = word(multiply, [alpha["b"], alpha["a"], alpha["b"], alpha["a"]])
    require(ab_coeff == ab_square, "alpha(a)alpha(b) is not its own square")
    require(ba_coeff == ba_square, "alpha(b)alpha(a) is not its own square")
    commutator = ab_coeff ^ ba_coeff
    require(commutator == ((1 << index[ab]) ^ (1 << index[ba])), "commutator is not [ab]+[ba]")
    require(commutator == (ab_square ^ ba_square), "commutator is not a length-four sum")

    span2 = gaussian(products(multiply, alpha, 2), 6)
    span3 = gaussian(products(multiply, alpha, 3), 6)
    span4 = gaussian(products(multiply, alpha, 4), 6)
    longer = gaussian(
        [mask for length in range(3, 8) for mask in products(multiply, alpha, length)],
        6,
    )
    require(len(span2) == 2 and span2 == span4, "length two and length four spans differ")
    require(len(span3) == 2, "odd-length span")
    require(not any(in_span(mask, span3, 6) for mask in span2), "even span met the odd span")
    require(len(gaussian(span2 + span3, 6)) == 4, "even and odd spans are not complementary")
    # Coefficient of ab plus coefficient of s kills every length-three product
    # and retains the commutator. It pairs that value with the length-four square.
    ab_bit = 1 << index[ab]
    swap_bit = 1 << index[swap]
    phi = ab_bit ^ swap_bit

    def dot(mask):
        return bin(phi & mask).count("1") % 2

    require(dot(commutator) == 1, "phi missed the commutator")
    require(dot(ab_coeff) == 1 and dot(ba_coeff) == 0, "phi misread the two orders")
    require(all(dot(mask) == 0 for mask in products(multiply, alpha, 3)), "phi saw a length-three product")
    require(dot(ab_square) == dot(ab_coeff), "phi disagreed on the square")

    # The one-register word aba is the swap, and its linear truncation is not.
    aba = word(multiply, [1 << index[A], 1 << index[B], 1 << index[A]])
    require(aba == (1 << index[swap]), "aba did not multiply to the swap")
    linear = identity ^ alpha["b"]  # alpha(a)+alpha(b)+alpha(a) = alpha(b)
    require(aba != linear, "aba agreed with the linear truncation")

    # A swapped tail is not a square. This is the failure control for a checker
    # that only tests nilpotence.
    crossed = word(multiply, [alpha["a"], alpha["b"], alpha["b"], alpha["a"]])
    require(crossed != ab_coeff, "a crossed length-four word falsely squared")

    # Redirecting the pure product a*b to the identity loses the square.
    def broken(left, right):
        if left == (1 << index[A]) and right == (1 << index[B]):
            return identity
        return multiply(left, right)

    # alpha(a)alpha(b) = [ab]+[a]+[b]+[1]. Replacing [a]*[b] changes that sum.
    broken_ab = (
        broken(1 << index[A], 1 << index[B])
        ^ broken(1 << index[A], identity)
        ^ broken(identity, 1 << index[B])
        ^ identity
    )
    require(broken_ab != ab_coeff, "mutated multiplication preserved alpha(a)alpha(b)")

    # Contrast: in F2[C4], beta=[g]+1 has beta**2 != 0 and beta**2 != beta**4.
    def c4_mul(left, right):
        out = 0
        for i in range(4):
            if (left >> i) & 1:
                for j in range(4):
                    if (right >> j) & 1:
                        out ^= 1 << ((i + j) % 4)
        return out

    beta = (1 << 1) ^ 1  # [g]+[1]
    beta2 = c4_mul(beta, beta)
    beta4 = c4_mul(beta2, beta2)
    require(beta2 != 0 and beta2 != beta4, "C4 contrast collapsed")
    dims = ideal_dimensions(6, multiply)
    require(dims == (5, 4, 4), "augmentation dimensions drifted from the predecessor")
    c4_dims = ideal_dimensions(4, c4_mul)
    require(c4_dims == (3, 2, 1), "C4 ideal contrast")

    print(
        "PASS_GL2_DEVIATION_SQUARE"
        " ab_equals_abab=1 ba_equals_baba=1"
        " span2=2 span3=%d span4=2 long=%d" % (len(span3), len(longer))
        + " phi=ab+s commutator=1 odd_products=0"
        " predecessor_dims=5,4,4 c4_dims=3,2,1"
        " no_new_kappa"
    )


if __name__ == "__main__":
    main()
