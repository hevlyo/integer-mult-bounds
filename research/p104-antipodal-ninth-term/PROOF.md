# Antipodal ninth term on one pinned P104 decoder

## Statement

Let `D` and `T` be the integer matrices in
`research/complex-frame-pair-decoders/inputs/pr717/P104_HIT_flip_3a.txt`,
read as eight columns indexed by the 104 live lines of the puncture below.
That puncture is the coordinate frame together with the eight lines
`P112[q]` for

```text
q in [9, 15, 24, 46, 52, 66, 94, 104]
```

as recorded by `clique717` in
`research/complex-frame-pair-decoders/verify.py`. Live order is increasing
line index in the doubled-coordinate E8 model used there. The identity

```text
D T^transpose = 2G
```

holds on every live pair, and each of the eight terms has F2 label-pairing
cost 7. The total is 56.

Fix a term with live columns `d` and `t`, and let `e` be any vector in
`C^104`. Replace that term by the two terms

```text
(d + e)(t/2)^transpose    and    (d - e)(t/2)^transpose.
```

Their sum is `d t^transpose`, so the nine-column matrices remain exact on
every live pair. Transpose is ordinary transpose. If both new row supports
are nonempty, the copied-information cost is at least **57**. The value 57
is attained. The same construction with `e = 0` costs 63, and one explicit
22-line cancellation costs 62 and raises the left column rank from 8 to 9.

Frames, restoration, preparation and recursive children are granted zero
charge in this comparison. The copy sum alone is already strictly above 56.

## Packing fact

For every one of the eight terms, checked exhaustively by `verify.py`:

- the row and column supports each contain 52 live lines;
- the 52 row-pairing vectors, restricted to the column support, are
  distinct and nonzero and span a 7-dimensional space over `F2`;
- every hyperplane of that space contains at most 30 of the 52 vectors,
  and 30 is achieved;
- every singleton row support has pairing rank 1 against the column
  support.

## Why the cost is at least 57

The two new column supports both equal the original column support,
because scaling `t` by `1/2` does not create or remove zeros.

A live line of the original row support cannot vanish in both `d + e` and
`d - e`. A live line outside that support vanishes in one of them only if
it vanishes in both. Thus the original 52 pairing vectors are covered by
the pairing vectors of the two new row supports, and any extra lines lie
in both new supports.

Pairing rank is the dimension of the span of those vectors. Let `U` and
`W` be the spans of the original vectors retained on the two sides. If
either side retains no original row line, the other side retains all 52,
so its rank is 7, and the empty side is not a ninth term. If both sides
retain at least one original line, then `U` and `W` are nonzero subspaces
covering 52 distinct nonzero vectors. Their dimensions cannot add to 7 or
less:

| dimensions | nonzero vectors available | why it misses 52 of these rows |
|---:|---:|---|
| 1 and 6 | at most 1 + 63 | the 6-dimensional side would have to hold at least 51 rows, but every hyperplane holds at most 30 |
| 2 and 5 | at most 3 + 31 = 34 | 34 < 52 |
| 3 and 4 | at most 7 + 15 = 22 | 22 < 52 |

Extra lines cannot lower either rank. Therefore the two new costs sum to
at least 8. The other seven terms still cost 7 each. The total is at
least `49 + 8 = 57`.

## Attainment and two larger exact values

Isolating any one original support line attains 57. Set `e = d` on the
other 51 support positions and `e = 0` elsewhere. One new row support is
that single line and has pairing rank 1. The other keeps all 52 lines and
has pairing rank 7. The identity is exact, and the nine left columns have
rank 9, so this witness is not a root-span halving.

Setting `e = 0` keeps both row supports intact. Each new term costs 7, the
total is 63, and the left rank stays 8.

For a functional whose hyperplane contains 30 of the 52 rows, cancelling
the other 22 support entries leaves ranks 7 and 6. The total is 62, and
the nine left columns have rank 9.

Setting `e = d` on the whole original support makes one new column zero.
Discarding that column returns an exact eight-term decoder of cost 56.
The bound 57 uses both new row supports nonempty.

## What was checked by hand versus by the program

The cover argument and the dimension table are the written proof. The
program checks the packing hypotheses for all eight terms and all 127
hyperplanes, the exact identities and costs of the 57, 62 and 63
witnesses, the rank-9 witnesses, the return to cost 56 when a column
vanishes, and three negative controls: a one-sided perturbation is not
exact, deleting one row line does not drop the complement below rank 7,
and adding 1 to a single hit entry breaks the eight-term identity.

No claim is made for a ninth term whose column vector is not a scalar
multiple of one of these eight columns, for a masked identity, or for any
other puncture.
