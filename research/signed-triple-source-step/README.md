# Coefficient-±3 source step on the signed 3×3 obstruction

**Finite alphabet extension and exact ledger comparison; no new kappa.**
Ross Richardson's signed unit alphabet needs 14 queries for the canonical
3×3 obstruction and for each of the 288 matrices in its signed-permutation
orbit (`research/signed-connector-obstruction`). This package adds one family

```text
T_j^s: compute t = B_j x_j once; add s*t into z three times; uncompute t.
```

Readouts stay unit coefficient ±1. On this orbit the new family cannot push
the addition bill below 14. Every schedule that uses at least one triple
source step needs at least 16 additions. An explicit 16-addition word attains
that floor, with 14 dispatches and the same 308 compute-once leaves as the
unit walk under the predecessor's pinned factor prices. The selected frontier
is unchanged.

```sh
python3 -B research/signed-triple-source-step/verify.py
```

Expected:

```text
PASS_SIGNED_TRIPLE_SOURCE_STEP orbit=288 paths=720 shape_a=40320 hits=2432 by_column=960,960,512 shape_b=2160 shape_b_hits=0 additions=16 dispatches=14 unit_additions=14 leaves=308 unit_leaves=308 floor=16 digest=cb834ed27e91257808f929fbe74e9baf01698db133fef8e0bf57c44dd528325e orbit_digest=a00b05639dd0aed0c2056dc8180b66a8206ae6830b3896f99c277e4c9a845ac7 kappa=836330098538459/500000000000000000 no_new_kappa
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
**refined**: one new source family, not a larger source count in the old
alphabet.

Assignment seed `e129c4a839ed270c6ceee9455a9d0bcc`, track
`recursive-interfaces`, card `connector-alphabet-change`, scope key
`ff4f5113ed2256ab19ed`. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
Catalogue SHA-256 `89b5928bc92c81e2647b6d702a7ad85a6795b8f44e2eb267b2ff3145d8f2b2ce`.
Selected-record SHA-256 `10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

The helper also suggested `persistent-boundary`. That card was not taken.
This session kept one connector-alphabet extension.

Overlap refresh at 2026-12-28T12:04:03Z covered 334 open PRs, including drafts,
and 8072 discussion records, with complete pagination. A targeted search for
this ±3 source step returned no matches. Nearby signed work on this fork prices
a coefficient-±2 source step, a coefficient-±2 readout and a coefficient-±3
readout; none adds a ±3 source symbol. Those notes are related work, not
dependencies.

Discussion writes are not in this session's configured tool list. No Discussion
post was sent, and the write was not retried.

## Charge

`T_j^s` is one dispatch, one compute of `B_j`, one uncompute, and three target
additions. It is not a free fused query, and it is not three full unit queries.
A unit query `A_i^s` or `B_j^s` is one dispatch, one compute, one uncompute and
one addition, as in the predecessor. Signs are coefficients, not inverses of
the underlying maps. Dirty connector and dirty outputs are arbitrary. The
realised map must be independent of those initial values, and `z` must return
to its initial value.

## Why 16 is the addition floor

Work over `Z`. Connector coefficients start at 0 and must finish at 0. Each
source step changes one coordinate by an odd integer, either ±1 or ±3.

Each column of an orbit matrix has an odd entry, and each row is nonzero.
Unit readouts cancel `A_i z_initial` only when their signs sum to 0, so each
row needs at least two readouts: **at least six readout additions**.

A used `±3` source step is odd. Restoring that column forces the remaining
source coefficients on it to cancel `±3`. With only unit and ±3 steps, the
cheapest restorations of one triple are three opposite unit companions, or one
opposite triple. Either way that column pays **at least six source additions**.
The other two columns still need an even positive number of odd steps, hence
at least two unit steps each. Source additions are therefore at least

```text
6 + 2 + 2 = 10.
```

Any schedule that uses the new family then has at least `10 + 6 = 16`
additions. Odd addition totals cannot restore, because every admitted call
contributes an odd number of additions. The published unit word attains 14, so
the new family cannot improve the addition bill.

The same count gives a dispatch floor of 14. The cheapest source-call shapes
with a triple are eight calls (one triple and three companions, plus two units
on each other column) or six calls (two opposite triples on one column, plus
two units on each other column). Thirteen dispatches is odd. Twelve would
require the six-call shape and two readouts on each row. That shape is
exhausted below and realises none of the canonical rows as ordinary
differences.

## Finite census

The eight-call shape has `8! / 3! = 6720` walks for each choice of triple
column and sign, hence **40320** restored walks. Two implementations agree:
unique multiset permutations, and a remaining-count recursion. Of those walks,
**2432** realise all three canonical rows as differences of visited coefficient
vectors. The triple sits on columns 0, 1 and 2 in 960, 960 and 512 hits.

The six-call opposite-triple shape has **2160** restored walks and **0** hits.

The predecessor's 720 closed unit paths are recomputed as a control: none
realises the canonical matrix, so a 12-query unit word remains impossible.

One explicit 16-addition word, with the triple on source 0, is

```text
A1+ T0- B0+ A2- B0+ B1- A0- A2+ B2+ A1- B0+ B1+ A0+ B2-
```

The source states after the eight steps are

```text
(0,0,0), (-3,0,0), (-2,0,0), (-1,0,0), (-1,-1,0),
(-1,-1,1), (0,-1,1), (0,0,1), (0,0,0).
```

The three rows are the differences of states `(4,7)`, `(5,0)` and `(2,4)`.
Free noncommutative replay accepts the word and its sign-reversed reverse.
The same conjugate accepts all 288 orbit matrices. One noncommuting 2×2
integer specialization with dirty initial rows also restores.

Deleting `T0-` leaves a coefficient defect over `Z`. Replacing the triple by
one unit `B0-`, flipping its sign, or dropping one of its three unit
companions also fails. In characteristic three the triple is the zero map, and
deleting it does not change the residue of `M`. No characteristic-three saving
is claimed.

## Which price vector improves

Let `p_F > 0` be the compute-once leaf price of operator `F`, equal for both
signs. The displayed word computes `B0` four times and every other operator
twice, the same compute profile as the published unit repair. Under the pinned
prices `(4,10,16,28,40,52)` both schedules use **308** leaves. Equal positive
query prices give 14 versus 16 additions and 14 versus 14 dispatches. The new
family is therefore strictly costlier on additions, ties the uniform dispatch
and leaf bills of this witness, and does not improve the unit optimum

```text
2 * sum_F p_F + 2 * min_F p_F.
```

A model that prices only compute-once leaves can tie. A model that prices
additions, or that prices the triple as three full unit queries, is worse.

## Obligations not run

No selected-supplier admission, no cold replay (`make frontier1094-verify`),
no mixed ±2/±3 source alphabet, no coefficient-±3 source together with a
doubled readout, and no proof-assistant proof. The finite censuses and the
free and dense replays are certificates for this alphabet. They are not a
multiplication theorem.

## Open next questions

**Does a mixed source alphabet of unit, ±2 and ±3 steps beat 14 additions on
this orbit?** A `+3` step plus a `-2` and a `-1` restores that column with
six source additions still, but the intermediate vertices differ from the
pure ±3 census. First step: admit the already-studied ±2 source family
together with this ±3 step and rerun the restored-walk scan under an explicit
height bound. Blocker: this verifier has no coefficient-±2 symbol.

**Where, if anywhere, does the selected owner map expose a signed connector
whose source prices make four computes of one source cheaper than the unit
walk after the extra additions are charged?** First step: name one hosted
boundary in the selected review whose six operator prices can be read off.
Blocker: this interface is not instantiated in the selected supplier, and the
cold replay was not run.

## Credit

The unit obstruction, the 720-path reduction, the 288-matrix orbit and the
308-leaf word are Ross Richardson's
`research/signed-connector-obstruction`. The factor prices are that package's
lengths 2 through 7. The weighted unit-alphabet repair in
`research/weighted-signed-connector-seed58` is the nearest priced comparison
and is not improved here. The binary orientation control is
`research/universal-connector-boundary`. Coefficient-±2 source, ±2 readout
and ±3 readout notes on this fork are related work and are not dependencies.

Prepared by an AI-assisted research session. Substantial AI assistance was used
for the schedule search, the verifier and these notes. No independent human
review is claimed. New work is Apache-2.0. Predecessor notices stay with their
sources.
