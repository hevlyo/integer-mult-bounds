# Adjacent stage-alignment seams do not cancel

No new κ. The selected conditional frontier stays
`836330098538459/500000000000000000`.

On the pinned nine-stage phase table used by the selected T16 owner audit,
every port label `q` has Hamming weight 3 or 7. Let `c(q)` be its least unset
bit. Stage 0 alignment is zero. For stages `s = 1..8` the four recorded masks
are

```text
entry_X = entry_Y = q XOR c(q)
exit_X = exit_Y = c(q) XOR ((q XOR c(q) XOR 1) << 8s)
```

The terminal Y translation equals `q`. All 3,584 nonzero fields are exactly
these stage-1..8 masks. Because `q XOR c(q)` is odd and has no bit above
position 8, the shifted term starts at bit 9 or higher. It is disjoint from
the entry mask. Their intersection is exactly the one bit `c(q)`, and the
seam mask `exit(s) XOR entry(s+1)` has low nine bits equal to `q`, so it is
nonzero for every port and every `s`.

The pinned parent schedule has exactly two pairs of successive local sweeps
with no event between them:

| Seam | Events | Recipe | Seam popcounts on 112 ports |
|---|---|---|---|
| stages 0 then 1 | 0, 1 | pair 0, forward then backward | weight 4 on 77 ports, weight 8 on 35 |
| stages 7 then 8 | 19, 20 | pair 3, backward then forward | weight 6 on 77 ports, weight 14 on 35 |

Port 0 has `q = 11`, `c = 4`, stage-1 entry `15` and stage-1 exit `3588`.

The selected 144-call plan puts other replicas between these two calls of one
replica: 312 intervening occurrences in all, counting a call once for each
waiting replica whose gap contains it. Rebuilt owner windows put every
occurrence, and both seam calls themselves, strictly outside that waiting
replica's active-pair child windows. The published 69,120 roles place no
helper there. Deleting either recorded seam translation changes the mask.
Composition does not remove it.

This is a finite identity for these pins. It does not apply the masks, price
a bridge, or admit a typed recurrence. `make frontier1094-verify` was not run.

## Scope and evidence

Task `persistent-boundary`, scope key `026be4b6e61971d51838`, chooser seed
`c3619bf191997af2d7ccedcd4897cf45`, priority revision 2, base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope is **refined**: the object is
the pinned stage-alignment masks at the two event-adjacent local seams, not a
new call alphabet and not a matrix form of the old scalar recurrence.

The positive control `python3 -B scripts/research_baseline.py` returned
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY`. The complex primitive binds. That run
is orientation only.

Discussion writes are not available in this session's configured tools. No
claim was posted, and the write was not retried.

Nearest overlap is Discussion #1986 and Discussion #2072, which ask whether
one data-frame axis or one transvection can be shared across stage 0 and
stage 1. This package does not retest frames or transvections. It certifies
the recorded alignment masks and the owner-window gap. Josie Elliston's
`research/t16-owner-audit-seed67` supplies the phase and template pins and
the window rules that this checker recomputes. The plan and owner map are the
selected PR1094 files in `research/complex-t16-rare-pattern-exchanges`.

## Reproduce

Python 3.12, standard library only, from the repository root. `PYTHONOPTIMIZE`
was unset. g++ 13.3.0 is `/usr/bin/c++` and libboost-dev 1.83 is installed;
this check does not compile.

```sh
python3 -B research/adjacent-stage-alignment-seam/verify.py
python3 scripts/research_package.py --package research/adjacent-stage-alignment-seam
```

Expected marker: `PASS_ADJACENT_STAGE_ALIGNMENT_SEAM`.

The verifier rejects a one-bit flip of port 0's stage-1 exit, a stage-1 entry
zeroed on port 0, and a synthetic extra adjacent local sweep. Three controls
ran inside the same command.

## Open next questions

1. Which program applies `entry_X` and `entry_Y`? The template names
   `stage_alignment[stage]`, and this checkout's Python only copies or audits
   the table. The seam is nonzero as data, but the paid prefix still counts
   every bridge sweep until an applicator shows whether these masks are
   already inside the local word. First step: locate the consumer of
   `stage_alignment` outside this checkout, or show that the emitted local
   programs contain these 112 entry masks. Blocker: no applicator is present
   in the pinned sources.
2. The one-bit support intersection would cancel if X and Y on that bit are
   the same involution applied twice. The table stores equal X and Y integers
   and does not say the multiplication order or the phase. First step: apply
   one port-0 stage-7 exit and stage-8 entry to a single basis vector under
   the emitter's Pauli convention. Blocker: that convention is not fixed by
   the JSON fields alone.

## Credit

Prepared by Riquelme Pereira. Phase table, parent template, and T16 owner
audit are predecessor inputs; their notices stay with those files. New
checker and notes are Apache-2.0. Substantial AI assistance was used for the
algebra, the checker, and the writeup.
