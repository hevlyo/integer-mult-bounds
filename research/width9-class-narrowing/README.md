# Width-9 class narrowing on the selected gauge44 inventory

**Negative planning result. No new kappa.**

Every uniform positive narrowing of the 240 width-9 helpers on the selected
gauge44 word misses the primitive budget `1/99`, when freed width is returned
as idle at rank at most 48. The most favorable case replaces each width-9
helper by a width-1 helper. Its native root is

`2596314688558574717225/10^24`,

about 25.70% of `1/99`. The selected frontier is unchanged.

## Scope and evidence

Task `complex-new-helper-inventory`, scope key `5868e5281a1e63d41a22`, chooser
seed `cc48a4342f63bdbc5a7b5458d40f4199`, priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope status: **refined** to one
helper class and every uniform positive drop. This is the card's optimistic
histogram. It is not a mixture of the 25 frozen catalogue interfaces, and it
does not claim a physically realizable contract.

The selected T16 profile in
`research/complex-t16-rare-pattern-exchanges/data/SPEC.json` has 144 gauge44
calls. The width plan in `research/gauge44-slots/data/PLAN.json` gives every
call the inventory `{4:56, 5:32, 7:30, 8:122, 9:240}` (mass 3730, 480 helpers)
and local paid profile `{1:2412, 2:418, 3:432, 4:142, 5:82, 8:8}`. Paid rank
exceeds helper mass by 1856. The frozen catalogue uses only widths
`{4, 5, 7, 8, 9}`.

The charge is the one used for the width-6 screen of the 122 width-8 helpers.
A uniform drop of `d` per width-9 helper deletes `240d` rank-1 children per
call and returns that rank mass as idle. For `0 < a < 1` and `r > 1`, one
rank-`r` child is strictly cheaper than `r` rank-1 children, because
`(r/73)^(1-a) < r (1/73)^(1-a)`. Rank 1 is therefore the favorable paid rank
to delete, and the largest admitted residual is the favorable idle shape.
Increasing the per-call deletion by one rank unit removes 144 rank-1 children
and adds 3 rank-48 children, which lowers the exact moment. The per-helper
step therefore lowers it as well, and width 1 is the most favorable positive
uniform drop. The selected halving guard `73^2 > 2 r^2` still holds
at rank 51 and fails at rank 52.

| Histogram | Root |
| --- | --- |
| Selected T16 profile | `1675462676808103522925/10^24` |
| Same mass, idle concentrated at rank 48 | `1682094870064815352349/10^24` |
| Width 9 to width 8 (`d = 1`) | `1759505297018543336747/10^24` |
| Width-6 calibration, not a new claim | `1760855940405956673857/10^24` |
| Width 9 to width 1 (`d = 8`) | `2596314688558574717225/10^24` |

The selected numerator is the published complex endpoint
`67018507072324140917/40000000000000000000000`. The width-1 root is strictly
below `1/99`, so the ideal balanced cap `a/(1+a)` is strictly below `1/100`:

`2596314688558574717225/1002596314688558574717225 < 1/100`.

The same width-1 histogram, repacked at residual rank 49, 50, or 51, is still
rejected at `1/99`. Removing the 240 helpers entirely (`d = 9`, 252 rank-1
children left on each call) is outside the positive-width contract and is
also rejected at `1/99`.

A different contract does have headroom. If the one-step drop of 240 rank
units per call is deleted from the published histogram and not returned as
idle, the deficit rises from 5120 to 39680 and the moment at `1/99` is
strictly below 1. That retirement changes the capacity identity, so it is not
an upper bound for the fixed-capacity charge.

No supplier, owner map, scalar word, or selected record is changed. Kappa
remains `836330098538459/500000000000000000`.

## Reproduce

Python 3.12, standard library only, from the repository root. Leave
`PYTHONOPTIMIZE` unset so the moment engine's assertions stay enabled.

```sh
python3 -B research/width9-class-narrowing/verify.py
python3 scripts/research_package.py --package research/width9-class-narrowing
```

Expected final marker: `PASS_WIDTH9_CLASS_NARROWING`.

The check recomputes the five roots above, rejects `1/99` for every uniform
drop `d = 0, 1, ..., 8`, rejects bins 49–51 on the width-1 histogram, and
rejects removal of the class. Four controls keep the claim in place: an extra
rank-1 child is inadmissible at the width-1 root, deleting one rank-48 child
moves that root, the catalogue does not contain either edit, and the
retired-capacity histogram is accepted at `1/99` while breaking the capacity
identity. The width-6 numerator is only a calibration against the earlier
screen.

This session's environment was Python 3.12.3, `g++` 13.3.0 with `/usr/bin/c++`
pointing at `/usr/bin/g++`, and `libboost-dev` 1.83.0.1ubuntu2. Those compilers
are not used by this check. `research/e8-bit-p111-tuned/requirements.txt` was
already satisfied (`numpy==2.5.4`, `sympy==1.14.0`, `scipy==1.18.1`); this
package does not import those libraries.

## Not run

`make frontier1094-verify` was not run. The seven-step outer assembly, the bit
bad-residue surcharge, owner admission, and a width-1 or width-8 gate were not
run. The capacity multiset `{8:672, 16:448, 32:448, 48:448}` per replica is
the total used by the width-6 screen. This check does not re-read
`OWNERS.json.gz`, so it does not decide whether a bin larger than 48 exists
in the owner geometry. It only shows that ranks 49, 50, and 51 would not save
this class.

Discussion writes are not in this session's configured tool list. No post was
sent, and the write was not retried.

## Open next questions

1. Can one width-9 helper's nine rank units leave the paid histogram instead
   of returning as idle? That is the gap between this upper bound and the
   one-step retirement, which already accepts at `1/99`. The first step is a
   legal capacity retirement for one helper in the T16 owner map, including
   the live-wire identity. The blocker is that this package holds the capacity
   multiset fixed and does not edit owners.

2. Is a published child of rank greater than 1 actually tied to a width-9
   helper? Deleting that child would be less favorable than deleting rank 1
   while the residual cap is 48, but a labeled dependency would turn the
   histogram into a word edit. The first step is to match one width-9 slot in
   the k8 slots word to its paid children. The blocker is that the paid
   profile is not labeled by helper.

## Credit

The selected profile and widths come from the T16 rare-pattern exchange on the
gauge44 slots word. The fixed-capacity charge, the excess 1856, and the
width-6 calibration numerator come from the width-6 narrowing screen. The
moment engine is the pinned multicold engine used by the gauge44 assembly.
The capacity total is the inventory used with
`research/heterogeneous-owner-assembly`. Prepared by a donated research
session with substantial AI assistance. No coding-agent product is named.
New material is Apache-2.0. This is not independent human review.
