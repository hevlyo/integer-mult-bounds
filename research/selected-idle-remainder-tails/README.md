# Selected idle-remainder tails and the pinned frame receipt

**Adversarial audit; no new κ.** On the selected PR1094 owner map, every idle
remainder tail is the unused suffix of that bin's pending axes, and each tail is
disjoint from the hosted prefix. The selected-source pin of
`research/gauge44-slots-t16/evidence/audit/IDLE-REMAINDER-FRAMES.json` is the
historical eight-replica receipt: 2,759 children, replicas 0–7, rank-48 count
2,289. It is not the selected sixteen-replica export.

Prepared with substantial AI assistance. Apache-2.0. This is not independent
human peer review.

## Result

The obligation is the idle-remainder tail: after the whole-owner prefix, the
charged remainder of rank `r` must be the last `r` pending axes of that
`(replica, child, port)` bin.

Independent recount from the pinned owner map, parent template and phase table:

| Quantity | Selected T16 value |
| --- | ---: |
| Roles | 69,120 |
| Hosted bins | 27,390 |
| Fully occupied bins | 24,730 |
| Remainders | 7,526 |
| Idle profile | `{1:2276, 3:377, 7:7, 48:4866}` |
| Prefix/tail overlaps | 0 |
| Remainder-frame digest | `b6b26cbe7c373b8af4ce8b37164783dc55e0af130d99b7c2441effc1b272de44` |

The idle profile matches `research/community-frontier1094-audit/REPLAY.json`.
The paid profile rank mass is 1,041,408 and the deficit is 5,120.

Witness: replica 0, child 0, port 58, family 282. Hosted prefix length 13,
remainder rank 3. Prefix axes
`[2, 4, 81, 73, 32, 25, 128, 256, 512, 1024, 2048, 4096, 8192]`; tail
`[16384, 32768, 65536]`.

The selected-source manifest still hashes the T16 package path
`evidence/audit/IDLE-REMAINDER-FRAMES.json` to
`95f5165a10dd187000dba9e55afbc1b7dce5a315cfedfa72e4f8344471149048`.
That file reports 2,759 children. The companion owner receipt reports 35,424
hosted residuals, live 7,168 and deficit 2,560. The companion frame list uses
replicas 0–7 only. Those figures are the historical eight-replica export already
noted as copied evidence in the batch-1099 review. Hash agreement with that pin
does not identify the selected 7,526 tails.

`verify_t16.py` and `invoice_allcold.py` do not read `IDLE-REMAINDER-FRAMES` or
`uncompressed_frames_sha256`. The controller audit writes the export after
binding `idle_children`, and checks only `len(tail) == rank`.

This is not a current acceptance bug in `make frontier1094-verify`. The fresh
replay rebuilds the T16 remainders. The finding is that the selected-source pin
of the idle-remainder receipt does not carry those tails.

## Reproduce

From the repository root, Python 3.12, `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/owner-boundary-audit/verify.py
python3 -B research/selected-idle-remainder-tails/verify.py
python3.12 scripts/research_package.py --package research/selected-idle-remainder-tails
```

Expected orientation: `PASS_PR626_NEXT_TOUCH_BOUNDARY_AUDIT`.
Expected package line:

```text
PASS_SELECTED_IDLE_REMAINDER_TAILS roles=69120 remainders=7526 full=24730 idle=1:2276,3:377,7:7,48:4866 tails_sha256=b6b26cbe7c373b8af4ce8b37164783dc55e0af130d99b7c2441effc1b272de44 historical_children=2759 historical_replicas=8 witness=0/0/58/282 no_new_kappa
```

`python3 -O -B research/selected-idle-remainder-tails/verify.py` exits with
`FAIL: leave PYTHONOPTIMIZE unset`.

Controls: a tail that reuses the first hosted prefix axis keeps rank 3 and fails
disjointness; dropping the first owner role opens one occupancy gap and reduces
the full-bin count from 24,730 to 24,729; the historical receipt child count is
not 7,526.

Not run: `make frontier1094-verify`, the strict `verify_t16.py` replay, native
local replay, invoice regeneration, and Lean. The remainder frames were
recomputed from owners and phases; no cold controller emission was executed.

## Scope

Finite check of one selected hosting export. All-size/compiler, common-label
realization, whole-call hosting, precision/tape, analytic transfer and bit
H1–H5 remain inherited. The historical PR626 timing-only bridge omission was
orientation only.

Discussion writes are not available in this session's tool list. No claim or
finding was posted, and the write was not retried.

## Open next questions

See [TASK.json](TASK.json). The smallest follow-up is to archive the fresh T16
`IDLE-REMAINDER-FRAMES` digest beside the selected replay receipt and compare it
with `b6b26cbe…`. That comparison needs the cold controller emission, which this
package does not run.

## Credit

Owner map: Rohan Arun's PR1094, on Jeremy Kothe's T16 packing. Phase table and
parent template: the pinned PR558/PR622 baseline. Remainder export and length
check: Hao Yan's controller audit, adapted in `research/gauge44-slots-t16`.
Historical-evidence warning: the batch-1099 review of Josie Elliston's #1091.
Idle-port census 24,730 / 7,526 was already counted by the selected stage-boundary
note on the same owner map; this package adds the tail identity and the receipt
mismatch. Predecessor packages and notices remain unchanged.
