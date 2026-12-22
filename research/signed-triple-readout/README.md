# Coefficient-±3 readout on the signed 3×3 obstruction

**Finite alphabet extension and exact ledger comparison; no new kappa.**
The signed unit alphabet needs 14 queries for Ross Richardson's canonical
obstruction and for each of the 288 matrices in its signed-permutation orbit
(`research/signed-connector-obstruction`). This package adds one family

```text
T_i^s: compute t = A_i z once; add s*t into y_i three times; uncompute t.
```

Source steps stay unit coefficient ±1. On this orbit the new family cannot
push the addition bill below 14. Every schedule that uses at least one triple
readout needs at least 16 additions. An explicit 16-addition word attains that
floor, with 14 dispatches and 356 leaves under the predecessor's pinned factor
prices, against the unit walk's 14 additions and 308 leaves. The selected
frontier is unchanged.

```sh
python3 -B research/signed-triple-readout/verify.py
```

Expected:

```text
PASS_SIGNED_TRIPLE_READOUT paths=720 covers=192 by_output=72,72,48 triple_rows=600,600,672 additions=16 dispatches=14 unit_additions=14 leaves=356 unit_leaves=308 floor=16 orbit=288 dense=16 controls=6 digest=a2877a0f6be654685fcbf05730efbdb3f734225bd11cce640fe3eb53106a44b3 kappa=836330098538459/500000000000000000 no_new_kappa
```

Python 3.10+ and the standard library suffice. Leave `PYTHONOPTIMIZE` unset.
The verifier does not import the predecessor.

## Scope

The orientation control is the fixed binary connector, not this construction:

```text
PASS_UNIVERSAL_CONNECTOR_BOUNDARY pairings=945 max_coverage=31 queries=74 leaves=182
```

from `python3 -B research/universal-connector-boundary/verify.py`. Coefficient 3
is the zero map in characteristic three, so the new family is a signed-integer
extension. The minimal signed instance is the 3×3 obstruction. Scope status is
**refined**: one new readout family, not a larger source count in the old
alphabet.

Assignment seed `827f3be70ce9351db4123c92657037ad`, track
`recursive-interfaces`, card `connector-alphabet-change`, scope key
`0c9f43f3c7d61edb36fe`. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
Catalogue SHA-256 `89b5928bc92c81e2647b6d702a7ad85a6795b8f44e2eb267b2ff3145d8f2b2ce`.
Selected-record SHA-256 `10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

The helper also suggested `persistent-boundary`. That card was not taken: its
consecutive-call restorations already have dense overlap, and this session
kept one connector-alphabet extension.

Overlap refresh at 2026-12-22T12:08:19Z covered 336 open PRs, including drafts,
and 8072 discussion records, with complete pagination. A targeted search for
this ±3 readout returned no matches. Nearby signed work on this fork prices a
coefficient-±2 source step and a coefficient-±2 readout; neither adds a ±3
symbol. Those notes are related work, not dependencies.

Discussion writes are not in this session's configured tool list. No Discussion
post was sent, and the write was not retried.

## Charge

`T_i^s` is one dispatch, one compute of `A_i`, one uncompute, and three target
additions. It is not a free fused query, and it is not three full unit queries.
Expanding it into three unit readouts of the same sign returns a correct word
in an alphabet that already has coefficient ±3 only as repeated units; the
charged family is the fused form.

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
| `B+ T+ A- A- B- A-` | 6 | 8 | correct, strictly costlier |
| one `T+` and nothing else | 1 | 3 | incorrect: it writes `3 A z_initial` |

The triple family is legal on this instance and does not improve it. One
triple already costs three additions and still needs three unit companions to
cancel dirt, so the one-source addition floor with a triple is 6, above 4.

## Three-by-three ledger

Every nonzero column of the canonical matrix needs an even number of unit
source steps, at least two, so source additions are at least 6. Dirt
cancellation on a row requires the readout coefficients to sum to 0. A used
`±3` readout is odd, so that row needs an odd number of unit companions whose
coefficients cancel `±3`. The cheapest such companion set is three units of
the opposite sign, for six additions on that row. The other two rows still
need two unit readouts each. Therefore any schedule that uses the new family
has at least

```text
6 source additions + 6 + 2 + 2 = 16 additions.
```

Two opposite triples cancel dirt, but their product is `3(q_b - q_a)`. That
cannot equal a row with an odd entry. The unit alphabet's 12-addition support
shape remains excluded by the predecessor's 720-path census, which both path
generators recompute here: none of those closed paths realises all three
canonical rows as ordinary differences. Odd addition totals cannot restore a
unit-source connector. The published unit word attains 14.

The same 720 paths were scanned for one triple on one output and ordinary
differences on the other two. There are 192 such paths. The three output slots
occur on 72, 72 and 48 paths, and those sets are disjoint. One explicit word,
with the triple on output 0 at the origin, is

```text
T0+ B0- A2- B1- A0- A1- B0+ A2+ B1+ B2- A0- A1+ B2+ A0-
```

The source states after the six steps are

```text
(0,0,0), (-1,0,0), (-1,-1,0), (0,-1,0), (0,0,0), (0,0,-1), (0,0,0).
```

Output 0 is `+3` at the origin and `-1` at `(-1,-1,0)`, `(0,0,-1)` and the
origin. Those companions sum to `(-1,-1,-1)`, so the product is `(1,1,1)` and
the four coefficients cancel connector dirt. Outputs 1 and 2 are ordinary
differences. Free noncommutative replay accepts the word and its
sign-reversed reverse, and the same conjugate accepts all 288 orbit matrices.

Deleting `T0+` leaves every product coefficient in place and changes only the
connector-dirt monomial on output 0, by `-3`. In characteristic three that
defect is zero and the triple itself is zero, so the collapsed word still
matches the mod-3 residue of `M`. No characteristic-three saving is claimed.
Flipping the triple's sign, or keeping only two of its three unit companions,
fails over `Z`.

## Which price vector improves

Let `p_F > 0` be the compute-once leaf price of operator `F`, equal for both
signs. A triple-using schedule computes some output at least four times and
every operator at least twice, so its leaf bill is at least

```text
2 * sum_F p_F + 2 * min_i p_{A_i}.
```

The extra two computes can sit on any output, because each output index occurs
in the 192-path census. The unit alphabet's optimum on this orbit is

```text
2 * sum_F p_F + 2 * min_F p_F,
```

attained by repeating a cheapest operator; the predecessor's word repeats `B0`.
The pinned prices `(4,10,16,28,40,52)` give unit leaves 308 and a triple floor
of 356. The displayed word attains 356. Equal positive query prices give 14
versus 16 additions and 14 versus 14 dispatches. The new family is therefore
strictly costlier on this orbit for every positive complete-query price that
charges the three additions, and it does not improve the uniform dispatch bill.

## Obligations not run

No selected-supplier admission, no cold replay (`make frontier1094-verify`),
no coefficient other than ±1 and ±3, no mixed ±2/±3 alphabet, and no
proof-assistant proof. The 720-path census and the free and dense replays are
finite certificates. They are not a multiplication theorem.

## Open next questions

**Does a mixed alphabet of unit, ±2 and ±3 readouts beat 14 additions on this
orbit?** A `+3` readout plus a `-2` and a `-1` cancels dirt with only five
additions on that row, below the six-addition floor of a pure ±3 extension.
First step: admit those two already-studied even/odd families together on the
same 720 paths and rerun the count-shape scan. Blocker: this verifier has no
coefficient-±2 symbol, and a cheaper mixed word would still need a charged
implementation of both extra families.

**Where, if anywhere, does the selected owner map expose a signed connector
whose output prices make four computes of one output cheaper than the unit
walk?** That is the leaf test above. First step: name one hosted boundary in
the selected review whose six operator prices can be read off, and compare
`2 min p_A` with `2 min p_F`. Blocker: this interface is not instantiated in
the selected supplier, and the cold replay was not run.

## Credit

The unit obstruction, the 720-path reduction, the 288-matrix orbit and the
308-leaf word are Ross Richardson's
`research/signed-connector-obstruction`. The factor prices are that package's
lengths 2 through 7. The binary orientation control is
`research/universal-connector-boundary`. The coefficient-±2 source step and
readout notes on this fork are related work and are not dependencies.

Prepared by an AI-assisted research session. Substantial AI assistance was used
for the schedule search, the verifier and these notes. No independent human
review is claimed. New work is Apache-2.0. Predecessor notices stay with their
sources.
