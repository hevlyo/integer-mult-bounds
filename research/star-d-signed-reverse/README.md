# Signed reverse of the helper-star D wrap restores helpers and still splits targets

**Finite interface check; no new κ.** The selected result, the selected bit
supplier and `upstream/` are unchanged. The bit side does not bind.

The pinned 11,500-ADD candidate in `research/r439-bsection-stars-seed01`
implements the PR589 D boundary over F2 by a restored helper-star wrap:
236 helper preparations, 306 target shears `E`, 111 injections, 306 reverse
target shears, and 236 helper restorations. The shipped word records every
gate as an addition. A proposed replacement of the false syntactic flags
`H2_D_frame0_targets_from_helpers` and `K_equals_D` is:

> Read the 542 reverse D gates as integer subtractions. Then the integer D
> map equals the F2 D map, so the F2 boundary is an integer boundary.

That replacement is false.

On all 550 target and helper basis columns, the signed reverse restores every
helper and leaves every source untouched. The 111 target-basis columns still
equal the F2 D map. Every one of the 439 helper-basis columns sends at least
one target outside `{0,1}`. The maximum absolute coefficient is 10, attained
when helper 349 is 1: target 191 ends at `-10`, while F2 ends at `0`. All 41
unused helpers split. Reducing the signed-reverse integer output modulo 2
recovers the F2 D map on every tested column.

The shipped all-addition schedule restores helpers on only 314 of 550 columns
and matches F2 on 12 columns. Reverse target subtraction with helper
restoration still recorded as addition leaves center 280 at 2 after leaf 260
starts at 1. Omitting helper restoration leaves that center at 1.

Dirty witness: helpers 260 and 280 both start at 1. Signed reverse restores
both helpers, and F2 does too, but target 111 ends at integer 2 and F2 value
0. Seventy registers differ. Unused helper 233 at 1 restores, while target
111 ends at `-1` against F2 value 1.

PR589's 111-gate D section still has equal integer and F2 maps on the same
550 columns. The candidate's F2 D map equals PR589's. The owner checker still
reports syntactic H2 and literal `K_equals_D` false, with H1/H3/H4/H5 true.
No gate was added, so the paid profile stays
`{1:1323, 2:1342, 3:79, 4:44, 5:102, 6:11, 7:19}` with rank mass 5,129.

This does not admit the helper-star word, change the paid moment, or improve
κ. A fully signed *forward* wrap, with every helper preparation already a
subtraction when the F2 sum would wrap, is a different circuit and is not
priced here.

## Reproduce

Python 3.12, standard library only, `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/r439-bsection-stars-seed01/verify.py
python3 -B research/star-d-signed-reverse/verify.py
python3 -O -B research/star-d-signed-reverse/verify.py
python3.12 scripts/research_package.py --package research/star-d-signed-reverse
```

Expected parent line:

```text
PASS_R439_BSECTION_STARS blocks=10 gates=388->254 ADDs=11783->11515->11500 guard_rejections=24->0 columns=661 controls=8 no_new_kappa
```

Expected package line:

```text
PASS_STAR_D_SIGNED_REVERSE helpers=550/550 split=439 unused=41 maxabs=10 add_restore=314 dirty=2/0 unused233=-1/1 controls=6 no_new_kappa
```

The verifier re-executes without `-O` because the owner checker uses
assertions. Controls reject a shipped-ADD restoration claim, a target-only
signed reverse, omitted helper restoration, equality of helper 349 with F2,
a mutated source pin, and a dropped last restoration gate.

Not run: `make frontier1094-verify`, native 5/9/11-stage C++/Boost replay,
hosted supplier emission, and outer assembly.

## Scope and overlap

Original card: `bit-helper-contract`, scope key `3475f46c8358c6a9211b`.
Assignment seed `f8873f55007aa65fff91b6ed64ad3e35`, track `bit-mechanisms`,
base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope is **refined**: the
card asks for one replacement H2/K implication on one helper-mixing word.
This note prices the signed-reverse reading of the pinned 11,500-ADD D wrap.

Nearest overlapping work is the F2 star boundary in
`research/r439-helper-stars-seed19` and `research/r439-bsection-stars-seed01`,
the syntactic `K_equals_D` tally on discussion 1166, restoration deferral
(discussion 1565), and open canonical PRs 3891 and 3904. Fork PRs 66 and 67
record an isolated-star integer/F2 split and an all-addition reverse of the
same candidate; those packages are not on this checkout's main branch and
are not imported. This note adds the fully signed reverse, including helper
restoration.

Discussion writes are not available in this session's configured tool list.
No claim or finding was posted, and the write was not retried.

## Open next questions

1. **Question.** If every helper preparation, target shear and injection is
   executed as a signed integer shear chosen to match the F2 wrap, does the
   integer D map equal the F2 D map on this candidate?
   **Why it matters.** Signed reverse already restores helpers. A fully
   signed forward wrap is the remaining integer reading of the same F2
   circuit, and it would decide whether the split is only an addition-opcode
   artifact.
   **First step.** Replay one star, center 280 with leaf 260, with
   subtraction whenever the destination would otherwise leave `{0,1}`, then
   lift that schedule to the 236-edge forest.
   **Blocked by.** The shipped exporter records additions, so a signed
   forward schedule is a different word and needs its own paid bill.

2. **Question.** Does the same signed-reverse split persist on the 221-edge
   PR967 helper-star word?
   **Why it matters.** The 11,500-ADD candidate is a rerun of that forest
   after the phase-B splice. A 221-edge census would separate the splice
   from the wrap.
   **First step.** Repeat the 550-column signed-reverse census on
   `research/r439-helper-stars-seed19/candidate.json.gz`.
   **Blocked by.** This package pins only the 11,500-ADD candidate.

## Credit

The candidate and search receipt are from
`research/r439-bsection-stars-seed01` (Sagar Thakrar; phase-B programs by
Aaron Wang and Ross Richardson). The restored-star identity is the PR967
line in `research/r439-helper-stars-seed19`, prepared for @theon199,
generalizing Gareth Davidson's pairs. The target-basis wrap is PR915. The
word lineage is DreamingOfClouds' PR589 on eumemic's PR555. The owner
checker is `research/e8-bit-p111-tuned/code/xcheck_p.py`. Apache-2.0.

Prepared with substantial AI assistance. This is not independent human
review.
