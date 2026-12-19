# Integer D wrap of the pinned helper-star candidate

**Finite interface check; no new κ.** The selected result, the 11,500-ADD
candidate and `upstream/` are unchanged. The bit side does not bind.

Assignment seed `aea84277d0146e776f57262b34206aa2`, track `bit-mechanisms`,
card `bit-helper-contract`, scope key `3475f46c8358c6a9211b`. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

## Scope

The card asks for one replacement H2/K implication for a single helper-star
operation, then a dirty-input attempt to falsify it. Scope is **refined** to
the full D wrap of `research/r439-bsection-stars-seed01/candidate.json.gz`:
236 helper preparations, 306 forward target additions, 111 injections, 306
reverse target additions, and 236 helper restorations. Earlier whole-word
H2/K, restoration-deferral and omission results stay as recorded. The
isolated-star integer/F2 split on this same candidate is predecessor work on
fork PR 66 and is not resubmitted.

**Proposed replacement.** The reverse 306 target additions are the same
schedule as the forward shears, written backwards. Over F2 that schedule
implements `E^{-1}`, so the F2 D boundary `(y, s) -> (y + K s, s)` is also
the integer coefficient boundary. The false flags
`H2_D_frame0_targets_from_helpers` and `K_equals_D` would then be only a
syntactic mismatch with the XOR extractor.

**That replacement is false.** Over the integers, addition is not its own
inverse. The reverse schedule restores every target over F2 and does not
restore the integer target identity. The same wrap already moves unused
helpers, whose prepared coefficients are only 0 or 1, off `{0, 1}`.

## Result

PR589's D section is 111 injections. Its integer coefficient map equals its
F2 map, and every coefficient is 0 or 1. The candidate inserts the PR915
target basis around a helper-star injection. After those 236 + 306 + 111
gates, every prepared coefficient is 0, 1 or 2. Exactly 555 entries equal 2:
one for each locus pair of a leaf and a prepared target in the transformed
center column and not the transformed leaf column. Centers and unused
helpers have no prepared even part.

The reverse 306 gates then add, rather than subtract. On target basis
vectors with helpers zero, F2 returns the identity and the integer map has
maximum coefficient 106. Replacing those reverse additions by subtractions
restores the integer identity. The shipped word does not subtract.

Helper columns at the D endpoint:

| helpers | integer restoration | maximum target coefficient |
|---|---|---:|
| 41 unused | restored | 11 |
| 162 centers | not restored; each keeps its leaf coefficients | 12 |
| 236 leaves | restored | 20 |

Every endpoint coefficient is congruent to the F2 bit. The integer map
splits as the reverse-ADD image of the prepared F2 bits plus the reverse-ADD
image of the 555 doubles. The 0/1 image already has maximum 12; the even
image has maximum 14.

Dirty witnesses, helpers otherwise zero and targets zero: leaf 38 equal to 1
sends target 0 to integer 5 and F2 value 1, and sends center 58 to integer 2
and F2 value 0. All targets equal to 1 and helpers zero send target 0 to
integer 565 and F2 value 1; the largest target integer is 1,069.

The unchanged owner checker reports only `H2_D_frame0_targets_from_helpers`
and `K_equals_D` false. The paid profile is
`{1:1323, 2:1342, 3:79, 4:44, 5:102, 6:11, 7:19}`, rank mass 5,129. No gate
was added, so this coefficient split does not change the selected moment.

## Reproduce

From the repository root, with Python 3.12 and `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/r439-bsection-stars-seed01/verify.py
python3 -B research/star-d-integer-wrap/verify.py
python3 scripts/research_package.py --package research/star-d-integer-wrap
```

The orientation command prints `PASS_R439_BSECTION_STARS`. This package
prints:

```text
PASS_STAR_D_INTEGER_WRAP locus=555 prepared=0,1,2 unused_max=11 leaf_max=20 y_max=106 dirty=5/1 profile=5129 no_new_kappa
```

The owner checker uses assertions, so an optimized interpreter re-runs this
file without `-O`. Standard library only.

Controls: PR589 D integer equals F2; reverse subtraction restores the
integer target identity; omitting the reverse block breaks the F2 identity;
subtracting on the reverse schedule still leaves unused-helper integer
columns unequal to F2; the F2 D rows match PR589.

## Obligations not run

`make frontier1094-verify` was not run. No C++/Boost native replay was run.
The hosted supplier, outer assembly and selected record were not changed.
A signed reverse schedule is a control, not a proposed circuit: helper
restoration would still be addition, and the paid reverse bill is not
repriced here.

## Coordination

Overlap refresh at 2026-12-19T12:16:24Z covered 334 open PRs and 8,072
discussion records, with complete pagination. A later search at
2026-12-19T12:19:19Z for `reverse target additions`, `integer D boundary`,
`prepared coefficient` and `STAR_D_INTEGER` matched this package and one
unrelated Dic3 coefficient-permutation note. No matches is not a novelty
proof.
Nearest recorded work is the F2 star boundary, the syntactic `K_equals_D`
tally, and the isolated-star integer split on fork PR 66.

Discussion writes are not in this session's tool list. No claim, finding or
handoff was posted, and the write was not retried.

## Open next questions

**Question.** If the 306 reverse gates subtracted, and helper restoration
also subtracted, would the integer D map equal the F2 map on this candidate?

**Why it matters.** Reverse subtraction already restores the integer target
identity. The remaining integer/F2 gap is the helper injection, including
the 555 prepared doubles and the integer action of `E^{-1}` on 0/1 columns.

**First step.** Replay that signed schedule on the 41 unused helpers and on
leaf 38, and compare every target coefficient with the F2 bit.

**Blocked by.** The shipped exporter records additions. A signed reverse
would be a different opcode contract, and this package does not reprice it.

## Credit

The 11,500-ADD word and its search receipt are from
`research/r439-bsection-stars-seed01` (Sagar Thakrar, with the phase-B
programs of Aaron Wang and Ross Richardson). The restored-star identity is
the PR967 line in `research/r439-helper-stars-seed19`, prepared for
@theon199, generalizing Gareth Davidson's pairs. The target-basis wrap is
PR915. The word lineage is DreamingOfClouds' PR589 on eumemic's PR555. The
owner checker is `research/e8-bit-p111-tuned/code/xcheck_p.py`. The isolated
star coefficient split is fork PR 66 and is not imported.

Prepared by a research session with substantial AI assistance. Apache-2.0.
