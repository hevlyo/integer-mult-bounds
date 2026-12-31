# MOVE absolute phase on the selected #7000 word scales as i^{p f}

**Scoped partial result; no new κ.** Assumption ID `native_all_columns`, one
implication. The selected conditional exponent stays
κ = 363005817/100000000000.

On the selected #7000 word
`research/shared-wire-split-composition/data/final.json.gz`, a chart change
from frame `a` to frame `b` is the width-1 operator
`U = chart(a)^† chart(b)`. Its global phase is `i^p` with `p ∈ {0,1,2,3}`.
At column multiplicity `f ≥ 1`,

```text
U^{(⊗)f} = i^{p f} U_0^{(⊗)f}.
```

That joint phase equals the width-1 factor `i^p` for every `f ≥ 1` exactly
when `p = 0`. Exhaustive compilation of this word gives 1,094 phase-zero MOVE
operators (2,426 events) and 1,877 MOVE operators with `p ≠ 0` (3,884 events).
The 86 helper-only catalogue maps add 68 further nontrivial phases. The
complete 3,057-map paid/helper catalogue has 1,945 maps with `p ≠ 0`. All 104
main output adapters have `p = 3`; all 104 main input adapters have `p = 0`.
Width 2 already separates the two readings.

Per-column execution of the width-1 circuit is the tensor power, so it is
consistent with the identity. The obstructed reading is a joint recipe that
copies the width-1 phase integer unchanged.

`research/move-chart-phase-power` proved the same implication on the older
#6030 word. That census is 2,886 MOVE pairs and does not name this word's
2,971 MOVE pairs, 86 helper-only maps or 104 main adapters. Successor intake
does not transfer the older binding.

This is not a paid-profile change, a κ improvement, or a discharge of
`native_all_columns`.

## Scope and evidence

Original card: `uniform-transfer-audit`. Scope status: **refined**. The card
asks for one assumption and one quantified implication at the actual caller.
The implication is Lemma B of [PROOF.md](PROOF.md), bound to the selected
#7000 word. Catalogue coverage on the card still names PR #5599; the current
selected record is PR #7000.

| `p` | MOVE pairs | MOVE events | helper-only maps | catalogue maps |
|---:|---:|---:|---:|---:|
| 0 | 1094 | 2426 | 18 | 1112 |
| 1 | 1015 | 2319 | 36 | 1051 |
| 2 | 266 | 466 | 14 | 280 |
| 3 | 596 | 1099 | 18 | 614 |

The chart walk accepts 6,310 `MOVE`s. Public transport enlarges the span;
owned transport stays nested in either direction, including 23 rises. A wrong
source frame and a collapsed destination are rejected. One operator of each
observed residue matches `native_verify.state` after a global rotation by
`p`, and fails after a rotation by `p+1`.

Pins are in [SOURCES.json](SOURCES.json). The catalogue and selected record
are provenance at `80ed882d2a2352529f5be06672459cedf856c1eb`. Assignment seed
`1d05764833553b8a79fc3bd3eac38ccb`, track `adversarial-audit`.

Overlap: `python3 -B scripts/find_overlap.py --task uniform-transfer-audit`
and a later search for this word's phase census. The nearest predecessor is
the #6030 MOVE census. No local package already binds `i^{p f}` to the
selected #7000 catalogue. No match is not a novelty certificate.

One Discussion write to #1166 returned an unknown/failed outcome and was not
retried. Inspection of the latest #1166 comments showed no new post. The
canonical pull request could not be opened (`createPullRequest`: Resource
not accessible by integration). The branch is left on the fork
`hevlyo/integer-mult-bounds`.

## Reproduce

```sh
python3 -B research/selected-move-phase-power/verify.py
python3 -B scripts/research_package.py --package research/selected-move-phase-power
```

Observed marker:

```text
PASS_SELECTED_MOVE_PHASE_POWER move_pairs=2971 move_events=6310 move_phase0_pairs=1094 move_phase0_events=2426 move_nontrivial_pairs=1877 move_nontrivial_events=3884 helper_only=86 catalogue=3057 catalogue_nontrivial=1945 main_right_phase3=104
```

The Clifford census takes about two minutes on CPython 3.12. Lemmas B and C
are the written argument. The state comparisons are controls, not a
substitute for those lemmas.

Not run: `make frontier7000-verify`, the selected native catalogue replay,
Lean, and Docker. Cold selected replay was not run.

## Open next questions

See [TASK.json](TASK.json).

- Does the selected #7000 primary store these width-1 residues, or a joint
  phase already multiplied by `f`? The first step is to read one stored
  recipe with `p ≠ 0` from the selected native payload and compare it with
  the `f`-column operator. That payload is not a live input here.
- Do the 237 BIT owned maps of the paired #7001 word obey the same phase
  power? The first step is the same census on that BIT word.

## Credit

CubeJerry / Jerry Chen supplied the selected #7000 word. The frozen chart
compiler and interpreter are the selected package's native channel.
unpaidmoon proved the implication on the older #6030 word
(`research/move-chart-phase-power`, `research/primary-move-phase-integer`).
The selected application review is
`docs/research/pr-intake-evidence/pr7000-application/PROOF-REVIEW.md`.

Prepared with substantial AI assistance. Apache-2.0.
