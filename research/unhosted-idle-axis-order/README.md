# Ordered axes of unhosted idle bins on the selected map

**Finite audit of one supplier obligation. No new κ.** The selected frontier
stays `836330098538459/500000000000000000`. This package does not report an
acceptance bug in the complete PR1094 replay.

Assignment seed `f6328fe2cf740e0244e2ec332581f853`, track `adversarial-audit`,
card `supplier-boundary-audit` (scope key `66632af6c86d34fb0fdc`). Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope status: **refined**. The card
asks whether one selected obligation follows from its source-bound checks. The
refined object is the ordered pending basis of child 10 on ports 0 through 20
of the published PR1094 owner map.

## Result

On `research/complex-t16-rare-pattern-exchanges/data/OWNERS.json.gz` (69,120
roles), child 10 has rank 48 and ports 0 through 20 have no hosted slice.
Child 10 sits on pair 3, side 1. Each of the 16 replicas therefore keeps the
whole 48-axis list as an idle remainder. Replica 0, port 0 has family 784.

Transposing the last two axes, `2^47` and `2^48`, on all 21 of those lists
leaves the hosted-chart formula unchanged:

- the recomputed 69,120-role sigma stream stays
  `e9d95a4a108476a0971d19c8815e1cb747e3b28214b44c92500fdd9647f9bf6d`;
- the 10,002 distinct charts stay the same;
- the X2 set check still accepts all 2,016 positive child/port instances.

The same transposition, confined to port 0, changes the pinned phase file from
`c5916ff312678f12aba403847643fbbc29f643acec60bdf836fa56cd3e8251fa` to
`8d8ca4e1e82d03a516445e19476a5d3d5f7746c8218db2d272336fe86baa665f`.
That edit touches only `recipes[0].idle_children[10]`. The selected
`verify_t16.py` compares this file with `data/UPSTREAM-PINS.json` before the
semantic checks. The ordered basis is bound by that pin.

`audit_allcold.py` also writes `IDLE-REMAINDER-FRAMES.json.gz`, whose tail is
`orthogonal_axes[pending_offset:]`, and asserts only `len(tail)==rank`. The
replay driver, the invoice, the assembly, and
`research/complex-t16-rare-pattern-exchanges/verify.py` do not compare that
export or `uncompressed_frames_sha256`. Those driver sources are byte-identical
to the members of `upstream1087.tar.gz`.

## Controls

Child 8, port 0 stores the same 48 integers and is hosted. The same terminal
transposition changes 3 role charts and the sigma stream, while X2 still
accepts it. Order is visible to the chart formula on a hosted slice and
invisible to the X2 sets. The unhosted block is invisible to both.

The historical PR626 bridge-omission control
`PASS_PR626_NEXT_TOUCH_BOUNDARY_AUDIT` was run as orientation. It is a
different supplier and is not evidence about this map.

## Reproduce

Python 3.12, standard library only. `PYTHONOPTIMIZE` was unset. From the
repository root:

```sh
python3 -B research/unhosted-idle-axis-order/verify.py
python3 scripts/research_package.py --package research/unhosted-idle-axis-order
```

Expected status: `PASS_UNHOSTED_IDLE_AXIS_ORDER`. The verifier writes nothing.
Measured runtime on CPython 3.12.3 was about 8 seconds.

## Scope and checks not run

The chart and sigma stream are recomputed from the pinned checker formulas.
No published `ACTUAL-SIGMAS.json.gz` is in this checkout, and
`make frontier1094-verify` was not run. All-size compilation, realization,
hosting, precision, tape, analytic transfer, and the bit H1–H5 interface remain
inherited. No Lean proof is claimed.

## Open next questions

Does a priced call read the ordered basis of one of these 336 idle rows, or
does the basis stay inside the phase file? The smallest step is to follow
replica 0, child 10, port 0, family 784 through one emitted idle-remainder
record and see whether any scalar or recursive consumer reads
`orthogonal_axes`. That needs the emitted template from the selected cold
replay, which this package does not rebuild.

## Credit

The owner map is Rohan Arun's PR1094 on Jeremy Kothe's PR1087 packing and Hao
Yan's T16 controller. The chart formula is the pinned `indep16.py` /
`audit_allcold.py` pair. Josie Elliston's `research/t16-owner-audit-seed67`
states the X2 set check and stops before PR1094; its README leaves the chart
step out of scope. The complementary set-changing transplant, which charts
accept and X2 rejects, is hevlyo/integer-mult-bounds#38. This package keeps
the sets fixed and changes order. Discussion 1265 prices repartitions of the
4,866 per-replica rank-48 idle children; the 336 rows here are the subset
whose port is unread on every replica, and the question is axis order.

A discussion comment on
[#1166](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166)
returned `Resource not accessible by integration`. No further discussion write
was attempted.

Prepared with substantial AI assistance. This is not an independent human
review. New material is Apache-2.0.
