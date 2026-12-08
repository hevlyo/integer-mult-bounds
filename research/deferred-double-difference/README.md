# Deferred double-difference readout

**Scoped obstruction; no new kappa.** One charged extension of the paired
readout rule does not improve the completed five-source unit budget.

The frozen alphabet in
[the universal connector boundary](../universal-connector-boundary/README.md)
(Ross Richardson) allows only `B_j: z += B_j x_j` and `A_i: y_i += A_i z`.
A paired readout realizes a mask as one prefix difference and costs two A
calls. The new operation is a **double-difference readout**: the mask may be
the sum of two prefix differences. Its implementation is four complete A
calls at four boundaries. Those four calls are charged in full. They are not
one dispatch, and they do not share work across output rows.

```sh
python3 -B research/deferred-double-difference/verify.py
```

Expected:

```text
PASS_DEFERRED_DOUBLE_DIFFERENCE three_length4_covers=0 five_pairings=945 min_extra_reads=2 attained_by=22 queries=74 size4_masks=8177 size6_masks=42
```

Python 3.10+ and the standard library suffice. The predecessor control
`python3 -B research/universal-connector-boundary/verify.py` prints
`PASS_UNIVERSAL_CONNECTOR_BOUNDARY pairings=945 max_coverage=31 queries=74 leaves=182`.

## Premise that changes

The predecessor proves the mask condition is necessary when each active `A_i`
occurs twice. This package allows four occurrences as well. Every other
hypothesis stays: arbitrary dirty rows, read-only sources, exact linear maps,
restoration of `z`, and no combined source query, second connector, frame
change, or free copy. A size-4 readout is still four applications of one
`A_i`. It does not cover two masks at once.

Specialization to length 1 with identity maps shows why four calls cannot be
replaced by two. Each A call adds the current connector into that output.
The initial connector dirt cancels if and only if the number of calls is
even, and the resulting source mask is the sum of the prefix vectors at those
calls. Two calls therefore realize only a single difference. A mask outside
the difference set needs at least four calls.

## Three-source dirty instance

On three sources the support bound is six singleton calls. Every restored
length-4 word has even label counts, and there are 21 of them. Each omits at
least one source, so its prefixes lie in a proper subspace. Even-subset sums
stay in that subspace. The largest number of nonzero masks any such word
realizes is 3, and none of the 21 covers all 7. The length-6 word
`B0 B1 B0 B1 B2 B2` realizes every nonzero mask as a single difference.
Dirty replay at length 1, identity maps, both connector dirt bits, and all 8
source inputs accepts that word and rejects the monochrome word `B0 B0 B0 B0`.
Allowing double differences does not beat the three-source support bound.

## Five-source ten-toggle census

Every restored word that uses each of the five sources twice is a perfect
matching of ten positions. The checker enumerates all 945 matchings by always
pairing the least unused endpoint, then labels the matching. It reproduces
the predecessor difference histogram

| Difference-set size | 16 | 19 | 21 | 22 | 23 | 24 | 26 | 28 | 31 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Words | 42 | 120 | 180 | 56 | 45 | 220 | 110 | 150 | 22 |

Zero is always a difference, so a set of size 31 contains 30 nonzero
differences and misses one nonzero mask. No word is a full single-difference
cover.

For every word, every nonzero mask is nevertheless an even-sized subset sum
of the distinct prefixes. The minimum subset size is 2, 4, or, for one mask
in each of the 42 smallest words, 6. Across the class the non-difference
masks split into **8177 of size 4** and **42 of size 6**. The extra A calls
above 62, which is two per mask, are

| Extra A calls | 2 | 8 | 12 | 16 | 18 | 20 | 22 | 26 | 34 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Words | 22 | 150 | 110 | 220 | 45 | 56 | 180 | 120 | 42 |

The minimum extra is exactly 2, attained by the same 22 words whose
difference sets already have size 31. Each of those words has one size-4
mask and thirty size-2 masks. The completed root-query count on that word is
`10 + 62 + 2 = 74`.

The canonical word `B0 B1 B2 B0 B3 B1 B4 B2 B3 B4` is one of the 22. Its
difference set misses only mask 21, and 21 is a sum of four prefixes. Dirty
replay of the resulting 74-call schedule accepts all 32 source inputs and
both connector dirt bits. Deleting one of the four reads of mask 21 fails
that replay. The predecessor's twelve-toggle word
`B2 B0 B2 B1 B2 B0 B3 B1 B4 B2 B3 B4` is recomputed as a positive
single-difference cover of all 32 masks.

## Completed budget

There are 36 active operators in the all-31-mask batch: five sources and 31
outputs. Dirt cancellation and connector restoration force an even positive
count on each. The total is therefore even and at least 72. A total of 72
uses every operator twice, hence a ten-toggle single-difference cover, which
the 945-word census excludes. A total of 73 is odd. The double-difference
family does not create an operator that serves two masks in one call, so it
does not open a hole in this count. The census shows 74 is attained, so it is
sharp for this contract.

In the unit price `o` per call and `p` per map application, four A calls cost
`4o + 4p`. The attained schedule costs `74o + 74p`, the same as Richardson's
singleton optimum. It is not a favorable completed budget. Navinor's
singleton-plus-DUO schedule is cited, not re-derived, at `72o + 74p`
(`research/duo-toggle-connector` on upstream). When `o > 0` that published
price is strictly smaller. This package does not replay the DUO census.

## Open next questions

Could one dirty snapshot row, charged as raw length-L row XORs rather than as
four A leaves, emit the size-4 mask with a single A leaf and undercut
`74o + 74p`? It matters because a matrix leaf is asymptotically heavier than
a row XOR, so the unit-call tie can hide a real leaf saving. The first step
is to fix the predecessor's per-leaf macro counts, charge the snapshot's
reads, writes, restoration and head travel, and compare the total with both
the twelve-toggle repair and the published DUO price. The blocker is that a
raw row XOR is not an operator in the frozen certificate, and target-read
counts rise under the obvious four-XOR implementation, so no saving is
uniform over every positive macro price.

## Credit and limits

The interface, the 945-pairing model, the canonical ten- and twelve-toggle
words, and the 74-query singleton optimum are Ross Richardson's, from the
PR943 / PR934 lineage in `research/universal-connector-boundary`. The
deferred-readout question is the undefined half of open question 3 in
Navinor's `research/duo-toggle-connector`; Aaron Wang's
`research/connector-six-source-duo` records that the term was not defined and
does not answer it. The three-source call half of that question is not
redone here. The DUO price is cited from that package and was not recomputed.

No selected supplier, certificate, review ledger, or kappa changes. This is
a finite census plus the even-call counting argument above. It is not a
proof-assistant theorem and not a bound for DUO words, mutable sources, or a
second connector. Cold replay of the selected frontier was not run.
Discussion writes were not available in this session's tool list; no
discussion post was sent, and the write was not retried.

Prepared by Riquelme Soares (@hevlyo) with substantial AI assistance.
New work is Apache-2.0. No independent human review is claimed.
