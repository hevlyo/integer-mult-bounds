# Restoring sandwich record on one and two dirty sources

**Scoped connector-alphabet extension; no new kappa.** The fixed dirty-connector
alphabet charges every `B_j` and `A` as its own instruction record. This note
adds one record family and prices it. On one output and at most two sources,
the dispatch-plus-addition bill falls, while the number of constituent map
additions stays at the support bound.

| Instance | Old alphabet | With `S_j` | Map additions |
|---|---:|---:|---:|
| One source, one output | 8 | 6 | 4 |
| Two sources, mask 3 | 12 | 8 | 6 |
| Two sources, both orientations | 24 | 16 | 12 |

The selected frontier is unchanged. This is not a supplier admission.

```sh
python3 -B research/restoring-sandwich-record/verify.py
```

Expected:

```text
PASS_RESTORING_SANDWICH_RECORD one_source=6 two_source=8 old_one=8 old_two=12 both_two=16 additions_two=6 dense=536 controls=5 no_new_kappa
```

Python 3.10+ and the standard library suffice. The registered replay is:

```sh
python3 scripts/research_package.py --package research/restoring-sandwich-record --check-only
python3.12 scripts/research_package.py --package research/restoring-sandwich-record
```

## Changed premise and charge

The predecessor interface in
[research/universal-connector-boundary/README.md](../universal-connector-boundary/README.md)
allows only

```text
B_j: z += B_j x_j
A:   y += A z
```

for distinct rows, arbitrary initial dirt, and exact F2-linear maps. Each
complete call is one instruction record. That note's explicit leaf model pays
"an instruction tape with one operator/source/target record per leaf." Combined
queries are excluded there.

The extension admits one extra record shape, and no others:

```text
S_j:  z += B_j x_j;  y += A z;  z += B_j x_j
```

`S_j` is one instruction-record dispatch and three constituent map additions.
A standalone `B_j` or `A` is one dispatch and one addition. The ledger is
`dispatches + additions`. The three map bodies are paid; only the two extra
instruction records that the split word would have used are absent. Declaring
`S_j` to be a single addition is rejected.

This is the same unit shape as the arity-four ledger in open PR 3909, applied
to a different operation and a smaller domain. It is not a measured tape trace.
A physical caller that still writes three instruction slots for the triple does
not get this saving.

## Exact tiny-instance budget

Let `q` be the source prefix in `z`, `e` the coefficient of the initial dirty
`A z`, and `m` the accumulated output mask. Restoration and dirt cancellation
require `q = 0` and `e = 0`. One nonzero output column forces at least two
`B_j` bodies. One nonzero row forces at least two `A` bodies. Thus every
generic schedule has at least four additions on one source and six on two
sources. Every admitted record contains at least one addition, so a word of
`L` records costs at least `2L`.

The checker enumerates every admitted word up to the record length where that
bound already exceeds the witness:

- One source, alphabet `{B, A, S}`, length at most 3. Optimum **6**, only
  `S A` and `A S`. Their shear expansion is the familiar `B A B A`, whose old
  ledger cost is **8**. Open PR 3919 already recorded that four-call old
  minimum for a direct-call question; this checker recomputes it and prices
  the grouping.
- Two sources, alphabet `{B0, B1, A, S0, S1}`, length at most 4. Optimum
  **8**, only `S0 S1` and `S1 S0`. The shear word is `B0 A B0 B1 A B1`, which
  is not a rebracket of the six-call witness `B0 B1 A B0 B1 A`. That witness
  remains optimal in the old alphabet at cost **12**.
- Old alphabets are enumerated through length 4 (one source) and 6 (two
  sources). Nothing cheaper than 8 or 12 appears.

`S0 S1` reverses to `S1 S0`. Both orientations therefore cost 8, and the pair
costs **16** against **24** for two copies of the six-call word. The same
holds for `S A` against `B A B A` (12 against 16).

One sandwich leaves the dirty term `A z`. The body `A, B, A` does not restore
`z`. Those rejects are controls, not extra operations: read-then-toggle is not
in this alphabet.

## Dirty replay

The free-algebra interpreter checks the two witnesses, their reverses, and the
double application that returns every row to itself. It agrees with the prefix
state on every accepted word in the enumeration.

Dense replay uses the record body directly, then the reversed shear list:

- length 1, identity maps: all 8 one-source states and all 16 two-source states;
- length 2, `B0 = [[1,1],[0,0]]`, `B1 = [[1,0],[1,1]]`, `A = [[0,1],[1,1]]`:
  all 256 initial states for both witness orders.

`B0` is singular, and `A B0` differs from `B0 A` on the vector `11`. The
identity does not need invertibility or commutativity. These 536 states are
finite evidence for the written prefix argument, not a theorem for every
length or for five sources.

## What was run

Predecessor control, from the repository root, with `PYTHONOPTIMIZE` unset:

```text
python3 -B research/universal-connector-boundary/verify.py
PASS_UNIVERSAL_CONNECTOR_BOUNDARY pairings=945 max_coverage=31 queries=74 leaves=182
```

Package replay used CPython 3.12.3. The machine compiler is g++ 13.3.0 with
`/usr/bin/c++` pointing at `/usr/bin/g++`, and `libboost-dev` 1.83.0.1ubuntu2.
`python3 -m pip install --user -r research/e8-bit-p111-tuned/requirements.txt`
left numpy 2.5.4, sympy 1.14.0 and scipy 1.18.1; this package does not import
them. `make frontier1094-verify` was not run. No selected certificate, supplier,
or frontier file was edited.

Discussion writes are not in this session's configured tool list. No discussion
post was sent, and the write was not retried.

## Open next questions

Can sandwiches, still charged one dispatch plus three additions, beat the
five-source all-31-mask bill of 74 queries (148 units on this ledger)?

That batch is the predecessor's exact optimum, so a lower fully charged bill
would be an interface saving on the same universal target. A first step is to
search mixed `B`, `A` and `S` schedules whose prefix differences cover all 31
nonzero masks, with each source used evenly and the connector restored. The
blocker is that one `S_j` only contributes the singleton mask `j` plus dirt;
the two-source optimum does not choose the five-source word. This session
stops at the tiny instance the task card asks for before a larger census.

## Credit

The dirty-connector interface, the prefix-difference argument, and the 74-query
five-source bound are Ross Richardson's universal connector boundary (PR 934 /
PR 943 lineage, package `research/universal-connector-boundary`). Open PR 3919
recorded the one-source four-call old minimum while leaving a fused bill
unspecified. Open PR 3909 used a dispatch-plus-addition ledger for an
arity-four source event; that census is not replayed here. DUO, TRIO, reset,
and two-root fused-readout extensions are different operations.

Prepared by a donated research session. Substantial AI assistance was used for
the schedule search, the checker, and this note. No independent human review
or proof-assistant acceptance is claimed. New work is Apache-2.0.
