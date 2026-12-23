# Row packing on every admissible frame-pair P104 decoder

## Statement

Let `F0` be the coordinate frame of the doubled-coordinate E8 model in
`research/complex-frame-pair-decoders/verify.py`, and let `P112` be the
112 complementary lines. There are 1,260 frames `F1` inside `P112`. Exactly
896 of them admit frame-pair decoders: eight odd root pairs `(α_k, β_k)`
with both lines punctured, `A^T B = 2I`, and copied-information cost 7 on
each term. Each such frame has exactly eight solutions, so there are 7,168
decoders and 57,344 terms.

For every one of those terms, on the 104 live lines of `P104 = P120 − F0 − F1`:

- the row and column supports each contain 52 live lines;
- the 52 row-pairing vectors, restricted to the column support, are
  distinct and nonzero and span a 7-dimensional space over `F2`;
- every hyperplane of that space contains at most 30 of the 52 vectors,
  and 30 is achieved by exactly 24 functionals;
- every singleton row support has pairing rank 1 against the column
  support.

The pinned PR717 hit `P104_HIT_flip_3a.txt` has the same packing, and its
eight supports match exactly one of the eight frame-pair decoders on the
recorded clique.

## Why an antipodal ninth term still costs at least 57

The cover argument is the one written for the pinned hit. Fix a term with
live columns `d` and `t`, and replace it by

```text
(d + e)(t/2)^transpose    and    (d − e)(t/2)^transpose.
```

The two new column supports both equal the original column support. The
original 52 pairing vectors are covered by the pairing vectors of the two
new row supports. If both sides retain at least one original line, the
spans `U` and `W` of the retained original vectors are nonzero subspaces
covering 52 distinct nonzero vectors. Their dimensions cannot add to 7 or
less:

| dimensions | nonzero vectors available | why it misses 52 of these rows |
|---:|---:|---|
| 1 and 6 | at most 1 + 30 | the 6-dimensional side is a hyperplane, and every hyperplane holds at most 30 |
| 2 and 5 | at most 3 + 31 = 34 | 34 < 52 |
| 3 and 4 | at most 7 + 15 = 22 | 22 < 52 |

The other seven terms still cost 7 each, so the nine-term total is at
least 57 whenever both new row supports are nonempty. Isolating any one
original support line attains 57: one new row is that singleton of rank 1,
and the other keeps all 52 lines of rank 7.

The census shows that the packing hypotheses of this table hold on every
term of every admissible frame-pair decoder, not only on the pinned hit.
Frames, restoration and recursive children remain uncharged. The copy sum
alone is already strictly above the eight-term cost 56.

## What the program checks

`verify.py` rebuilds the E8 lines independently, enumerates the 1,260
frames and 7,168 decoders, and checks the packing key on all 57,344 terms.
It also checks the dual identity, the cost-7 terms, the PR717 hit fixture,
eight singleton extensions of one reconstructed decoder, the covering
arithmetic, and five failure controls: a claimed hyperplane maximum of 29,
a one-line deletion, a one-sided perturbation, an inadmissible frame, and
a corrupted decoder entry.

No claim is made for a ninth term whose column is not a scalar multiple of
one of these eight columns, for a masked identity, for a cost-56 decoder
that is not a frame-pair decoder, or for any other puncture.
