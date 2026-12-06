# Full-frame cleanup climbs

**Audit of one proof paragraph. No new κ.**

The frame paragraph of the interleaved scalar-interface lemma does not have one
status. Under the pinned checker's climb rule, cleanup can move to the unique
full frame on every finite word. The same hypotheses do not put a target on
`t⊥`. A one-gate integer addition, replayed by the same literal reverse that
H4 writes down, doubles the helper instead of restoring it.

## Scope and evidence

Original card: `uniform-transfer-audit` (scope key `603f341b99f590f17a76`).
Scope status: **refined**. The card allows one restoration lemma. The object is
the frame paragraph of the pinned proof in
[research/e8-bit-r420/README.md](../e8-bit-r420/README.md): "After B every z
register can climb to the full frame, because every frame lies inside the full
frame. ... Targets reach t⊥ in B and C does not touch them." This is not a new
finite supplier replay and not a second pass over the cleanup-inverse step.

Assignment seed `6ff53c1fcb1aed95624c36f7e3dbe6c1`, track `adversarial-audit`,
priority revision 2. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
Selected-record sha256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

Pins and the task card are in [SOURCES.json](SOURCES.json) and
[TASK.json](TASK.json). The two live inputs are the proof text and
`research/e8-bit-p111-tuned/code/xcheck_p.py`. The verifier calls that file's
`rref` and `nullspace_int`.

### Climb rule

A register already on the gate's frame id stays. Any other move is legal only
when both of these hold:

- every label of the current frame is orthogonal to the integer nullspace of
  the destination frame;
- the current dimension is strictly smaller.

That is the predicate in `Word.replay` and `Word.nested`. The header used below
is the checker's demand for exactly one frame of rank 8 and exactly one frame
of rank 0. The argument is the same for labels in `Q^d` with one frame of rank
`d`.

### What follows

**Ambient rank.** Let the labels be vectors in `Q^d`, and let `F` be a frame
whose labels have rank `d`. The map `v ↦ (row · v)` has rank `d`, so its kernel
is `{0}`. `nullspace_int` returns an integer basis of that kernel and is empty.
Orthogonality to the empty basis is true for every label, so every frame is
nested in `F`.

Nesting is not a climb. If another frame id also has rank `d`, the dimension
does not increase and the climb is illegal, even though the spans agree. The
header's unique full frame is what turns nesting into a climb from every other
id. A unique dimension-0 id is the same fact for the zero frame: two distinct
dimension-0 ids do not climb into each other.

**Cleanup.** Suppose every C gate uses that unique full frame. Each operand
climbs there in one step, or is already there. Later C gates use the same id,
so they do not descend. Registers that C never touches can still take the
checker's closing climb to a declared full final frame. None of this uses H0z,
H1–H5, root closure, or the selected 111-port word. Any word that reaches the
checker's H4 line has C written at that unique full id, so these climbs are
legal for that word too.

**D at frame 0.** If D runs first, every D gate uses the unique zero id, and
every operand starts on that id, then D asks for no climb. A D gate at frame 0
that reads a source still sitting on its line is illegal: the line cannot
descend.

### What does not follow

**Targets reach `t⊥` in B.** This sentence is in the same paragraph. It is not
a consequence of H1–H5.

The witness has labels `(2,0)` and `(0,2)`, frames `∅`, `span{e1}`,
`span{e2}`, and the whole plane. Registers are `x0`, `x1`, `y0`, `y1`, and one
helper, starting on the two lines and on frame 0. The gates are:

- A: `h ^= x0` on `span{e1}`;
- B: `y0 ^= x0` on `span{e1}`, then `y1 ^= x1` on `span{e2}`;
- C: the A gate again on the whole plane.

Every section climb is legal. H1–H5 hold, H0z holds, `J = I`, and the helper
part agrees with empty D. C does not move either target. Both targets finish
on the source lines. The checker's `t⊥` frame is the set of live labels
orthogonal to the target label. For target 0 that set is `span{e2}`; for
target 1 it is `span{e1}`. The closing climb from one source line to the other
is illegal, so declaring those frames as the finals does not repair the word.

Two controls keep the predicates honest. A B gate that adds the helper into
`y0` on `span{e2}` does place that target on its hyperplane, and the closing
climb then succeeds. A target left on frame 0 can also reach either hyperplane
by the closing climb alone, with no B gate. The checker therefore accepts an
arrival that the proof sentence places in B. H1–H5 accept a word whose targets
cannot finish on `t⊥` at all.

This is not an acceptance bug in the selected word. `full()` would reject the
parked-target witness. The selected 111-port schedule was not replayed.

**One integer gate.** H4's literal reverse repeats the forward sources. Over
F2, `h ^= x` twice restores `h`. Over Z, `h ← h + x` twice sends `h` to
`h + 2x` when `x` is unchanged (`x = 1`, `h = 0` ends at `2`). Subtraction
restores the same state, so an inverse exists and is not the literal replay.
The destination is not among the sources. This is the one-gate case of a signed
shear. It does not identify any opcode in the selected compiler.

The involution parenthetical in the same proof is a different step. This
package does not re-enumerate self-source gates.

### Census checked by the verifier

| Check | Result |
|---|---|
| Standard basis of `Q^8`, all 256 subsets | one rank-8 frame; the other 255 climb to it |
| `e1, e2, e3, e1+e2+e3` in `Q^3` | five rank-3 frames, every subset nested in each, every equal-rank climb rejected |
| `span{e1}` into `span{e2,e3}` | dimension increases and the climb is rejected |
| empty frame and a zero-vector frame | both dimension 0; neither climb is legal |
| D reading a source at frame 0 | rejected |
| D reading a helper at frame 0 | accepted |
| z-gate that reads a target | frame-legal and H1 false |

## Reproduce

From the repository root, with `PYTHONOPTIMIZE` unset. The checker module is
imported; numpy, sympy, and scipy are not.

```sh
python3 -B research/full-frame-c-climb/verify.py
python3 scripts/research_package.py --package research/full-frame-c-climb --check-only
python3.12 scripts/research_package.py --package research/full-frame-c-climb
```

The marker is `PASS_FULL_FRAME_C_CLIMB`. The same command under `python3 -O`
passes because the checks raise rather than use assertions.

Environment used for the recorded run: Python 3.12.3, `g++` 13.3.0 as the `c++`
alternative, `libboost-dev` installed. No C++ translation unit was compiled.
`make frontier1094-verify` was not run. The selected word, native replay, and
Lean kernel were not run.

## Open next questions

**Selected target schedule.** Which B gates on the shipped 111-port word place
each target on its live `t⊥`, and which targets arrive only by the closing
climb? This matters because H1–H5 do not force the schedule, and the checker's
final climb is weaker than the phrase "in B". First step: run the pinned
`xcheck_p.py` replay on that word and compare each target's frame before the
closing climb with the hyperplane computed there. Blocker: this package does
not load the word, and the selected cold replay was not run.

**Compiler additions.** Which selected-compiler opcodes are integer or Gaussian
additions whose recorded cleanup is a second addition rather than a subtraction?
The one-gate witness shows those two replays differ. First step: interpret one
phase-B source write from the shipped word with the compiler's actual addition
and apply the paired cleanup gate. Blocker: the word and those opcode semantics
were not loaded.

## Credit

The lemma and the frame paragraph are eumemic's, from PR #543, pinned at Git
blob `6751eba6f617292fc919e58d5a9f9f06ab037391`. The climb rule is the punctured
checker's, blob `184f5dcf94a486cc7db91ca4db5865916bf26009`. PR #425's interface
lemma is Zhihao Chen's. A fork audit of the same lemma's cleanup inverse
(`research/interleaved-interface-h0`, hevlyo PR #33) left this frame paragraph
open; this package answers that question and does not repeat the self-source
enumeration. That fork note is not an upstream merge.

Apache-2.0. Substantial AI assistance drafted the proof, the checker, and these
notes. This is not independent human review.

Discussion writes are not available in this session: the configured GitHub
interface has no discussion-write tool, and a previous attempt on this
automation was refused. No discussion post was sent, and the write was not
retried.
