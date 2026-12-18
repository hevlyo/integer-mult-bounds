# Integer coefficients of one restored helper star

**Finite interface check; no new κ.** The selected result, the 11,500-ADD
candidate and `upstream/` are unchanged. The bit side does not bind.

Assignment seed `688ba662d6a40a0788cabd747a7ff0bd`, track `bit-mechanisms`,
card `bit-helper-contract`, scope key `3475f46c8358c6a9211b`. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

## Scope

The card asks for one replacement H2/K implication for a single helper-star
operation, then a dirty-input attempt to falsify it. Scope is **refined** to
the first two-leaf star of the pinned phase-B candidate in
`research/r439-bsection-stars-seed01/`: center helper 58, leaves 38 then 100.
The same coefficient identity is checked on all 162 star components so the
witness is not a special case. Restoration deferral, four-omission censuses
and the syntactic cross-term tally are earlier results and are not redone.

**Proposed replacement.** Because the star's F2 map is the parent boundary
`(y, s) -> (y + K s, s)` and its gates are frame-zero additions, the integer
coefficient map of those same additions equals the F2 map. The false flags
`H2_D_frame0_targets_from_helpers` and `K_equals_D` would then be only a
syntactic mismatch with the XOR extractor.

**That replacement is false.** Repeating an addition does not cancel over
the integers. Each leaf is added once into the center and, on a nonempty
set of targets, once more from the leaf register.

## Witness

Parent columns are recovered from the candidate's final injection supports.
A center column is unchanged. A leaf column in the injection is the parent
leaf column plus the parent center column over F2. For every admitted edge
the recorded gain equals `2|A ∩ B| - |A| - 2`, where `A` and `B` are those
parent columns. The witness gains are 19 and 7.

On the isolated star (its two preparations, the three transformed injection
columns, and the two additive restorations):

| coordinate | integer coefficient of leaf 38 | F2 coefficient |
|---|---:|---:|
| targets 53, 64, 83 (`A \ B` for leaf 38) | 2 | 0 |
| every other target | the parent bit, 0 or 1 | the same bit |
| center register after restoration | 2 | 0 |

Leaf 100 has the same split on targets 4, 5, 17, 24, 35, 53, 74, 75 and 92.
Across all 162 components there are 555 such targets. The center's own
column matches over Z and over F2. Both leaf registers return to themselves.

With the three helper inputs equal to 1 and every target equal to 0, target
53 ends at integer 5 and F2 value 1. The center ends at integer 5 and F2
value 1. Swapping the two preparations, or reversing the whole gate list,
does not change either coefficient map: the additions commute. Subtracting
at the two restoration gates clears the leaves from the center and leaves
the target coefficient 2 in place. Deleting the first preparation misses the
F2 parent boundary.

The same three inputs through the pinned D section, including the 306 target
shears, still disagree. The center's integer coefficients of `(58, 38, 100)`
are `(1, 2, 2)` and its F2 coefficients are `(1, 0, 0)`. Target 53 is
`(2, 3, 5)` over Z and `(0, 1, 1)` over F2. Target 64 is `(2, 3, 4)` against
`(0, 1, 0)`. Target 4 is `(2, 2, 4)` against `(0, 0, 0)`. The shears move the
isolated double; they do not restore equality.

The unchanged owner checker reports only `H2_D_frame0_targets_from_helpers`
and `K_equals_D` false. The paid profile is
`{1:1323, 2:1342, 3:79, 4:44, 5:102, 6:11, 7:19}`, rank mass 5,129. No gate
was added, so this scalar split does not change the selected moment. The
witness star's F2 saving against injecting the three parent columns directly
is 26 additions, the sum of its two recorded gains. An F2-neutral repair that
subtracts each leaf twice on its locus costs 24 additions on this star and
is not proposed.

## Reproduce

From the repository root, with Python 3.12 and `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/r439-bsection-stars-seed01/verify.py
python3 -B research/star-leaf-integer-split/verify.py
python3 scripts/research_package.py --package research/star-leaf-integer-split
```

The orientation command prints `PASS_R439_BSECTION_STARS`. This package
prints:

```text
PASS_STAR_LEAF_INTEGER_SPLIT components=162 locus=555 witness=58 leaves=38,100 dirty=5/1 full53=2,3,5/0,1,1 profile=5129 no_new_kappa
```

The checker uses assertions, so an optimized interpreter re-runs this file
without `-O`. Standard library only.

## Obligations not run

`make frontier1094-verify` was not run. No C++/Boost native replay was run.
The hosted supplier, outer assembly and selected record were not changed.
The integer image of all 439 helpers through the 306 shears is not
classified; only the witness basis `(58, 38, 100)` is replayed on the full
D section.

## Coordination

Overlap refresh at 2026-12-18T12:15:31Z covered 334 open PRs and 8,072
discussion records, with complete pagination. The nearest recorded work is
the F2 star boundary, the syntactic `K_equals_D` cross-term tally, restoration
deferral and the four-omission census. Those results do not state this
integer locus.

Discussion writes are not in this session's tool list. No claim, finding or
handoff was posted, and the write was not retried.

## Open next questions

**Question.** For each of the 555 locus targets, what is the integer excess
of that leaf at the full D endpoint after the 306 target shears?

**Why it matters.** The supplier boundary is the whole D map. Target 53
already moves from an isolated excess of 2 to endpoint coefficient 3 of
leaf 38, so the shears are not a spectator.

**First step.** Factor the endpoint coefficient of one leaf as the integer
action of `E^{-1}` on that leaf's injection vector, and compare it with the
F2 image on the nine targets in leaf 100's locus.

**Blocked by.** The integer matrix of `E` is not the F2 matrix. A full
integer replay of every helper already shows target-to-target coefficients
outside `{0, 1}`; this package does not compute that matrix.

## Credit

The 11,500-ADD word and its search receipt are from
`research/r439-bsection-stars-seed01` (Sagar Thakrar, with the phase-B
programs of Aaron Wang and Ross Richardson). The restored-star identity and
builder are the PR967 line in `research/r439-helper-stars-seed19`, prepared
for @theon199, generalizing Gareth Davidson's pairs. The word lineage is
DreamingOfClouds' PR589 on eumemic's PR555, with the PR915 target basis.
The owner checker is `research/e8-bit-p111-tuned/code/xcheck_p.py`.

Prepared by a research session with substantial AI assistance. Apache-2.0.
