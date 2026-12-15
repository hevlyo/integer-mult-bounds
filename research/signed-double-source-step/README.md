# One charged coefficient-±2 source step on the signed 3×3 obstruction

**Scoped alphabet extension and exact finite optimum; no new kappa.**
Ross Richardson's signed connector needs **14** unit queries for the canonical
obstruction and for each of the **288** matrices in its signed-permutation
orbit. Admitting one extra family, a source step of coefficient ±2, lowers
that dispatch count to **13**. Twelve remains impossible. The double is
charged: it saves one dispatch, one compute map and one uncompute map, and it
pays the same **14** target additions as the unit repair.

Characteristic two makes this step the zero map, so it does not extend the
fixed alphabet in
[research/universal-connector-boundary](../universal-connector-boundary/README.md).
The positive control on that package passed before this refinement:
`PASS_UNIVERSAL_CONNECTOR_BOUNDARY pairings=945 max_coverage=31 queries=74 leaves=182`.

```sh
python3 -B research/signed-double-source-step/verify.py
```

Expected marker:

```text
PASS_SIGNED_DOUBLE_SOURCE_STEP orbit=288 queries=13 unit_queries=14 paths=720 dispatches=13 compute_maps=13 uncompute_maps=13 additions=14 digest=a00b05639dd0aed0c2056dc8180b66a8206ae6830b3896f99c277e4c9a845ac7
```

Python
3.12 and the standard library suffice. Checks raise on failure, including
under `python3 -O`. This package does not import the predecessor checkers.

## Task card

```text
Task ID / scope key: connector-alphabet-change / ff4f5113ed2256ab19ed
Chooser nonce: c70efcb5d64c67f328a68784b71a2f94
Base: ef5f39403610d231a0c27e8a6b4f08c10209bcd6
Selected record SHA-256: 10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32
Catalogue SHA-256: 89b5928bc92c81e2647b6d702a7ad85a6795b8f44e2eb267b2ff3145d8f2b2ce
Priority revision: 2
Scope status: refined
Object: signed canonical matrix M = [[1,1,1],[1,1,-1],[1,-1,0]] and its
  signed-permutation orbit, with one new source step D_j^s.
Question: does that charged step make a favorable complete budget on this
  minimal dirty instance?
```

## Alphabet and charge

Arrays `x0,x1,x2,y0,y1,y2,z` are distinct and arbitrarily dirty. The fixed
additive maps `A_i` and `B_j` need not commute or be invertible. The required
map is

```text
x_j unchanged,  z unchanged,
y_i += sum_j M_ij A_i B_j x_j.
```

The unit alphabet is still `B_j^s: z += s B_j x_j` and `A_i^s: y_i += s A_i z`,
with `s in {+1,-1}`. The one new family is

```text
D_j^s: compute t = B_j x_j once; add s*t into z twice; uncompute t.
```

`D_j^s` is one root dispatch. Its child is one application of `B_j`, not the
composition of two maps and not a free scalar. Private scratch and tape heads
follow the same restore protocol as one unit `B_j` query. The second addition
is the only extra arithmetic. A negative sign subtracts that image twice; it
does not invert `B_j`.

Unfolded counts for a unit query are `(dispatch, compute, uncompute, addition)
= (1,1,1,1)`. For a double they are `(1,1,1,2)`. No other data operation is
admitted. In particular there is no doubled readout, no coefficient other than
±1 and ±2, and no second connector.

## Witness

The published unit word

```text
B0- B0- A2- B0+ B1- A1- A2+ B2- A0- B0+ B1+ A1+ B2+ A0+
```

uses four `B0` calls. The first two are consecutive, and the intermediate
coefficient vector `(-1,0,0)` is not a readout. Replacing that pair by `D0-`
gives

```text
D0- A2- B0+ B1- A1- A2+ B2- A0- B0+ B1+ A1+ B2+ A0+
```

The readout states are `(-2,0,0)`, `(-1,-1,0)`, `(-1,-1,-1)`, `(0,0,-1)` and
`(0,0,0)`. Their signed combinations are the three rows of `M`, every readout
sign-sum is zero, and the connector returns to its original dirt. The same
identity is replayed in the free noncommutative module, on its inverse, and on
one noncommuting 2×2 integer specialization with nonzero initial rows.

The unfolded bill is **13** dispatches, **13** compute maps, **13** uncompute
maps and **14** additions. The unit word costs **14** in each of the first
three coordinates and the same **14** additions. The difference is exactly one
dispatch, one compute map and one uncompute map. For nonnegative prices it is
strictly positive when at least one of those three prices is positive. A model
that prices only target additions ties. Declaring the new dispatch free is
rejected; that is a different and uncharged model.

## Why 12 is impossible

Work over `Z`. Connector coefficients start at 0 and must finish at 0. A unit
source step changes one coordinate by ±1. A double changes it by ±2 and
preserves parity. Each readout sign is ±1.

Cancelling `A_i z_initial` forces the signs on row `i` to sum to 0, so a used
row has an even positive number of readouts. Every row of an orbit matrix is
nonzero, so each row needs at least two readouts: **at least six A calls**.

An odd target entry cannot be formed if every readout of that row sees the
same parity of that column, because an even number of odd signs then sums to
an even coefficient. Every column of an orbit matrix has an odd entry. Each
column is therefore observed at both parities, so it has at least one unit
step. Restoration makes that count even: **at least two unit steps per
column, six in all**.

A 12-call word has no room for a double. It is exactly six unit source steps,
two opposite signs on each column, and two readouts on each row. There are
`6! = 720` such source paths. None has all three canonical rows as differences
of visited coefficient vectors. The same 720 difference sets reject every
matrix in the orbit. This is an exhaustive exclusion of the 12-call case in
this alphabet, not a heuristic search failure.

## Orbit

Row and column permutations, together with row and column sign flips, give
`6*6*8*8 = 2304` images and **288** distinct matrices. The canonical witness
transforms by the same action: column signs and labels move `B` and `D`, and
row signs and labels move `A`. Each transformed 13-call word, and its inverse,
was replayed in the free module. The group action preserves unit realizability,
which agrees with the direct 720-set check.

## Characteristic two

Reducing the new word modulo 2 leaves `M` mod 2 correct, and deleting the
double does not change that residue: a step of size 2 is zero in
characteristic two. Deleting it over `Z` misses `M`. The extension is empty
in the binary connector, where every 3×3 pattern already meets the two-call
support bound. No binary saving is claimed.

## What was not run

`make frontier1094-verify` was not run. No selected supplier, owner map, leaf
lowering or kappa is changed. The seed58 weighted leaf recount, doubled
readouts, and coefficients other than ±2 were not searched. Discussion writes
are not available to this session; no claim was posted, and the write was not
retried.

## Open next questions

One doubled readout, `y_i += 2 s A_i z`, charged as one A map plus two
additions. It matters because the 13-call bound treats readout coefficients as
±1, so a coefficient-2 readout could cancel dirt with a different number of A
calls. First step: keep this source alphabet and allow at most one doubled
readout, then search words of length 12 whose integer coefficient of
`z_initial` is zero. Blocker: intermediate coefficient vectors are no longer
confined to the 720 unit paths, so the search needs an explicit height bound
before it is finite.

The seed58 question, whether this step lowers the 308-leaf schedule when the
repeated operator is not `B0`, is separate. Those six repairs are not all
consecutive unused-vertex pairs, and this package does not vendor them.

## Credit

The unit alphabet, the canonical matrix, the 14-query repair and the 288-matrix
orbit are Ross Richardson's, in
[research/signed-connector-obstruction](../signed-connector-obstruction/README.md),
with the predecessor notices kept there. The weighted unit-alphabet repair in
[research/weighted-signed-connector-seed58](../weighted-signed-connector-seed58/README.md)
is the nearest priced comparison and is not improved here. The binary boundary
used as the orientation control is the universal connector package.

Prepared by an AI-assisted session, including the algebra, verifier and notes.
No independent human review is claimed. New work is Apache-2.0.
