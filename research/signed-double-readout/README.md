# Doubled readout on the signed 3×3 obstruction

**Finite alphabet extension and exact ledger comparison; no new kappa.**
The signed unit alphabet needs 14 queries for Ross Richardson's canonical
obstruction and for each of the 288 matrices in its signed-permutation orbit
(`research/signed-connector-obstruction`). This package adds one family

```text
R_i^s: compute t = A_i z once; add s*t into y_i twice; uncompute t.
```

Source steps stay unit coefficient ±1. On this orbit the uniform query bill
drops from 14 to 13 dispatches, 13 compute maps and 13 uncompute maps.
Additions stay 14. Under the predecessor's pinned factor prices the same words
cost at least 328 leaves, above the unit walk's 308. The selected frontier is
unchanged.

```sh
python3 -B research/signed-double-readout/verify.py
```

Expected:

```text
PASS_SIGNED_DOUBLE_READOUT paths=720 covers=192 by_output=72,72,48 dispatches=13 additions=14 leaves=328 unit_leaves=308 orbit=288 digest=bbeff2d1e327435db64934be224f1d6a1e198551cb0b9d8c019affd62d5348f1
```

Python 3.10+ and the standard library suffice. Leave `PYTHONOPTIMIZE` unset.
The verifier does not import the predecessor.

## Scope

The orientation control is the fixed binary connector, not this construction:

```text
PASS_UNIVERSAL_CONNECTOR_BOUNDARY pairings=945 max_coverage=31 queries=74 leaves=182
```

from `python3 -B research/universal-connector-boundary/verify.py`. Coefficient 2
is the zero map in characteristic two, so the new family cannot extend that
five-source binary path. The minimal signed instance is the 3×3 obstruction.
Scope status is **refined**: one new readout family, not a larger source count
in the old alphabet.

Assignment seed `fba4e8cd08dd93eeb42d645f2ee5203a`, track
`recursive-interfaces`, card `connector-alphabet-change`, scope key
`ff4f5113ed2256ab19ed`. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
Catalogue SHA-256 `89b5928bc92c81e2647b6d702a7ad85a6795b8f44e2eb267b2ff3145d8f2b2ce`.
Selected-record SHA-256 `10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

Overlap refresh at 2026-12-17T12:21:18Z covered 334 open PRs, including drafts,
and 8072 discussion records, with complete pagination. The matches are other
connector extensions (DUO, TRIO, arity-four events, GF(4) labels, fused two-root
readouts). No local package adds this readout family. A separate note,
[hevlyo/integer-mult-bounds#63](https://github.com/hevlyo/integer-mult-bounds/pull/63),
prices a coefficient-±2 **source** step and leaves doubled readouts open. This
package is that readout. It does not import that note.

Discussion writes are not in this session's configured tool list. No Discussion
post was sent, and the write was not retried.

## Charge

`R_i^s` is one dispatch, one compute of `A_i`, one uncompute, and two target
additions. It is not a free fused query, and it is not two full unit queries.
Expanding it into two unit readouts of the same sign returns a correct
14-query word in the old alphabet. The uniform saving is exactly that fusion.

A unit query `A_i^s` or `B_j^s` is one dispatch, one compute, one uncompute and
one addition, as in the predecessor. Signs are coefficients, not inverses of
the underlying maps. Dirty connector and dirty outputs are arbitrary. The
realised map must be independent of those initial values, and `z` must return
to its initial value.

## One-source control

For a single entry `+1`, with the other eight entries zero:

| Schedule | Dispatches | Additions | Result on dirty data |
|---|---:|---:|---|
| `B+ A+ B- A-` | 4 | 4 | correct |
| `B+ R+ A- B- A-` | 5 | 6 | correct, strictly costlier |
| one `R+` and nothing else | 1 | 2 | incorrect: it writes `2 A z_initial` |

The doubled family is legal on this instance and does not improve it.

## Three-by-three ledger

Every schedule that realises the canonical matrix, or any matrix in its orbit,
has even unit-readout counts on each row (the coefficients ±1 and ±2 must sum
to 0) and at least two unit readouts on each row (a purely even combination
cannot make an odd row). Each active source occurs an even number of times, at
least twice. The only count shape with 12 additions is six unit source steps
and six unit readouts. None of the 720 closed six-step paths has all three
canonical rows as differences of visited states, which is the predecessor's
exclusion and is recomputed here by two generators. Odd addition totals are
impossible. Therefore every correct schedule uses at least 14 additions. The
published word attains 14.

The only count shape with 13 dispatches is the same six-plus-six skeleton plus
one double readout. Both generators find 192 such paths. The three output
slots occur on 72, 72 and 48 paths, and those sets are disjoint. One explicit
word, with the double on output 0 at the origin, is

```text
R0+ B0- A2- B1- A0- A1- B0+ A2+ B1+ B2- A0- A1+ B2+
```

The source states after the six steps are

```text
(0,0,0), (-1,0,0), (-1,-1,0), (0,-1,0), (0,0,0), (0,0,-1), (0,0,0).
```

Output 0 is `+2` at the origin, `-1` at `(-1,-1,0)` and `-1` at `(0,0,-1)`.
Those source states sum to `(1,1,1)`, and the origin term cancels the two
units of connector dirt. Outputs 1 and 2 are ordinary differences. Free
noncommutative replay accepts the word and its sign-reversed reverse, and the
same conjugate accepts all 288 orbit matrices.

Deleting `R0+` leaves every product coefficient in place and changes only the
connector-dirt monomial on output 0, by `-2`. In characteristic two that defect
is zero and the double itself is zero, so the collapsed word still matches the
mod-2 residue of `M` (where `-1 ≡ 1`). No binary-connector saving is claimed.
Flipping the double's sign, or keeping only one of its two additions, fails
over `Z`.

## Which price vector improves

Let `p_F > 0` be the compute-once leaf price of operator `F`, equal for both
signs. A double-using schedule computes some output at least three times and
every operator at least twice, so its leaf bill is at least

```text
2 * sum_F p_F + min_i p_{A_i}.
```

The extra compute can sit on any output, because each output index occurs in
the 192-path census. The unit alphabet's optimum on this orbit is

```text
2 * sum_F p_F + 2 * min_F p_F,
```

attained by repeating a cheapest operator; the predecessor's word repeats `B0`.
The doubled family is therefore strictly cheaper exactly when the cheapest
output costs less than twice the cheapest operator. Equal positive query prices
satisfy that test: 13 versus 14. The pinned prices `(4,10,16,28,40,52)` do
not: the doubled bill is at least 328 and the unit bill is 308.

For nonnegative uniform prices of a dispatch, a compute and an uncompute, with
additions priced separately, the 13-query word is strictly cheaper whenever at
least one of those three prices is positive. An addition-only price ties. A
model that expands the double into two unit queries is the old alphabet.

## Obligations not run

No selected-supplier admission, no cold replay (`make frontier1094-verify`),
no seed58 retuning beyond the pinned six prices, no coefficient other than ±1
and ±2, and no proof-assistant proof. The 720-path exclusion and the free
replays are finite certificates. They are not a multiplication theorem.

## Open next questions

**Can one coefficient-±3 readout, charged as one compute and three additions,
push the addition bill below 14?** Additions are the tied resource when only
they are priced, and three is the next odd coefficient that can cancel an even
unit count. First step: admit that one extra family on the same 720 paths and
rerun the count-shape scan. Blocker: this verifier has no coefficient-±3
symbol, and a failing scan would not price a supplier schedule.

**Where, if anywhere, does the selected owner map expose a signed connector
whose output prices are cheaper than twice its cheapest source query?** That is
the price test above. First step: name one hosted boundary in the selected
review whose six operator prices can be read off, and compare
`min p_A` with `2 min p_F`. Blocker: this interface is not instantiated in the
selected supplier, and the cold replay was not run.

## Credit

The unit obstruction, the 720-path reduction, the 288-matrix orbit and the
308-leaf word are Ross Richardson's
`research/signed-connector-obstruction`. The factor prices are that package's
lengths 2 through 7. The binary orientation control is
`research/universal-connector-boundary`. The coefficient-±2 source step in
hevlyo/integer-mult-bounds#63 is related work and is not a dependency.

Prepared by an AI-assisted research session. Substantial AI assistance was used
for the schedule search, the verifier and these notes. No independent human
review is claimed. New work is Apache-2.0. Predecessor notices stay with their
sources.
