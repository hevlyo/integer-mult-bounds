# P112 cost-6 root-star trims: the one-sided frame bound is 54

**Scoped covering bound. No new kappa and no decoder.** On the masked
E-graph of P112, every one-sided support deletion that turns a rank-7
root-star atom into a rank-6 term meets at most **1120** of the 1260 even
frames. The frame-substitution argument therefore prices this family at
copy cost at least **54**. The ratio `6/1120` is attained by 21,504
explicit trims, so the same argument cannot raise 54 to the exact-support
floor 64.

The eight-term all-pairs floor is not reopened. Exact `C(alpha)` and
`N(alpha)` supports, with no further deletion, already cost at least 64.
This package changes that support premise by allowing the extra one-sided
deletions that drop the pairing rank from 7 to 6. It answers the
frame-coverage step posed for those cost-6 cuts. Coefficients, two-sided
trims, restoration and the paid moment are not settled. The written
argument is [PROOF.md](PROOF.md).

## Reproduce

From the repository root, Python 3.12 and the standard library only.
`PYTHONOPTIMIZE` may be unset or set; the checker does not use assertions.

```sh
python3 -B research/p112-cost6-frame-cover/verify.py
```

Expected final line:

```text
PASS_P112_COST6_FRAME_COVER atoms=7616 codewords=967232 rank6=967232 max_hits=1120 attained=21504 bound=54 ratio=6/1120
```

The run rebuilds the 120-line E8 model, all 1,260 live frames and all
967,232 nonzero column-code words. It also replays the published tags
`(47,65)`: the 20-line cut meets 1,030 frames at rank 6, every 19-line
subset of that cut has rank 7, and the four-line frame cut meets 1,077
frames at rank 7. A claimed maximum of 1,119 is rejected. On this
machine the census takes about 70 seconds.

Registered replay:

```sh
python3 scripts/research_package.py --package research/p112-cost6-frame-cover --check-only
python3 scripts/research_package.py --package research/p112-cost6-frame-cover
```

## What was checked

| Check | Result |
|---|---|
| Rank-7 atoms | 7,616 ordered `C/N` pairs |
| Nonzero codeword trims | 967,232, every one of rank exactly 6 |
| Frames kept by those trims | at most 1120, attained 21,504 times |
| Best count per atom | 5,824 atoms at 1080, 896 at 1110, 896 at 1120 |
| Substitution bound | `10080 * 6/1120 = 54` |
| Tags 47 and 65 | parent 1080; 20-line cut rank 6 and 1030 frames; 4-line frame cut rank 7 and 1077 frames |

## Scope and limits

Covered: one-sided deletions inside the 7,616 rank-7 root-star atoms on
fixed P112, for every deletion that leaves pairing rank exactly 6. The
odd-entry singleton corrections stay unpaid, as in the masked model.

Not covered: deletions that leave rank below 6, simultaneous left-and-right
deletions, supports that are not trims of these stars, punctures other
than P112, coefficient realizations of the masked identity, restoration,
hosting, and the recursive moment. No selected-record or cold-replay
command was run. Finite replay is not a formal proof of integer
multiplication.

Discussion writes were not available in this session's configured tools,
so no claim was posted and the write was not retried.

## Open next questions

Can a two-sided trim of one of these atoms drop the pairing rank to 6
while meeting more than 1120 frames? That matters because the one-sided
bound is 54, ten below the exact-support floor 64, and a split cut is not
forced to contain a one-sided codeword. The first step is to test the 896
atoms that attain 1120 under simultaneous deletions of both supports. The
blocker is that the existing deletion-cardinality lemma does not identify
the frames a split cut keeps.

Do the 21,504 attaining rank-6 supports admit coefficients for the masked
even identity at total cost below 64? That is the difference between a
covering relaxation and a decoder. The first step is to fix one attaining
pair, tags 5 and 0 with one weight-22 cut that keeps 1120 frames, and test
the `8 x 8` frame equations on the frames it still meets. The blocker is
that a positive linear solution would still owe restoration, hosting and
the full recursive invoice, none of which are priced here.

## Credit

The masked E-graph, the frame-substitution lemma and the coordinate cost
64 come from DreamingOfClouds, [PR717](https://github.com/CrocSwap/integer-mult-bounds/pull/717),
and from Joel Pulikkan / GamingPuzzled,
[PR620](https://github.com/CrocSwap/integer-mult-bounds/pull/620).
The eight-term all-pairs floor and its complex extension are
[PR968](https://github.com/CrocSwap/integer-mult-bounds/pull/968) and
[PR1077](https://github.com/CrocSwap/integer-mult-bounds/pull/1077)
(`research/complex-decoder-field-extension-seed44`). Navinor,
[PR1226](https://github.com/CrocSwap/integer-mult-bounds/pull/1226),
computed the rank-7 census and the averaged bound `784/13`. David Arias,
[PR1236](https://github.com/CrocSwap/integer-mult-bounds/pull/1236),
proved that exact star supports cost at least 64. Hanson Sun,
[PR1242](https://github.com/CrocSwap/integer-mult-bounds/pull/1242),
corroborated that floor and left further trims open. Cinna Davis,
[PR1323](https://github.com/CrocSwap/integer-mult-bounds/pull/1323)
and [discussion 1301](https://github.com/CrocSwap/integer-mult-bounds/discussions/1301),
proved the 20- and 22-line deletion thresholds and asked for the frame
coverage of the cost-6 cuts. The tags `(47,65)`, the 20 deleted lines and
the four-line frame cut are that paper's witness; this package recomputes
them and adds the 1120-frame ceiling.

Assignment seed `1e7593c6d387e9cbb53295da13021249`, card
`complex-masked-decoder`, scope key `7acfe4d9cac04f7ba4cb`, priority
revision 2. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.

Prepared by **hevlyo** with substantial AI assistance in the census,
the argument and the writeup. Apache-2.0.
