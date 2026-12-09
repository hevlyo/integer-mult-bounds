# Phase-C cleanup is recorded as coefficient +1

**Audit of one restoration implication. No new κ.**

The bit record exporter writes the phase-C inverse of a phase-B source write
as another `ADD` with coefficient `+1`. Signed integer replay of that pair
sends a clean destination to twice the source. The consumer's odd-coefficient
XOR restores the destination. Negating only the phase-C coefficient also
restores it. Those are different maps. The reverse local cover negates every
coefficient while walking the file backwards; that inverse is not what the
forward record stores.

## Scope and evidence

Original card: `uniform-transfer-audit` (scope key `ce7411fb7cf6f3460bfc`).
Scope status: **refined**. The card allows one restoration lemma. The object
is the coefficient on the cleanup record of one phase-B source write, at the
boundary between
[research/e8-bit-carrier-skeleton/code/bit/export_records.py](../e8-bit-carrier-skeleton/code/bit/export_records.py)
and the record consumer in
[global_k.py](../e8-bit-p111-tuned/vendor/pr510/e8-r480-nine-stage/vendor/e8-r715-eleven-stage-whole/code/global_k.py).
This is not a new finite supplier and not a replay of the shipped 111-port word.

Assignment seed `a7f2e42e9236dd20024621b56395f196`, track `adversarial-audit`,
priority revision 2. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
Selected-record sha256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.
The positive control `python3 -B scripts/research_baseline.py` returned
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY` before this experiment. Pins and the
task card are in [SOURCES.json](SOURCES.json) and [TASK.json](TASK.json).

### What the two files do

The exporter's scalar line is `rec.append((1,d,s,1,f,ph))`. Phase B is phase
4 and phase C is phase 5, and both call that line. The docstring names the
tuple `ADD(1,dst,src,1,frame,phase)`.

On a forward read the consumer XORs when `c&1`, and it adds `abs(c)` into the
cancellation-free norm. It does not subtract. When the same file is walked
backwards for the reverse local cover, the stored event coefficient is `-c`.
The integer eight-bank step is a different update: a forward local cover adds
row `2p+1` to row `2p` with coefficient `+1`, and a reverse local cover adds
row `2p` to row `2p+1` with coefficient `-1`.

### The witness

Labels `(2,0)` and `(0,2)`, frames empty, `span{e1}`, `span{e2}`, and the
plane. The only gates are `x0 ^= helper` at `span{e1}` in B and the same gate
at the plane in C. The exporter emits exactly these six records:

| record | meaning |
|---|---|
| `(0, 4, 0, 1, 1, 0)` | helper climbs from the zero frame to `span{e1}` |
| `(1, 0, 4, 1, 1, 4)` | phase-B ADD, coefficient `+1`, source destination |
| `(0, 0, 1, 3, 1, 0)` | `x0` climbs to the plane |
| `(0, 4, 1, 3, 1, 0)` | helper climbs to the plane |
| `(1, 0, 4, 1, 3, 5)` | phase-C ADD, coefficient `+1`, same operands |
| `(0, 1, 2, 3, 1, 0)` | `x1` climbs to its final frame |

Helper value `1`, destination value `0`:

| replay | image |
|---|---|
| both coefficients `+1`, signed integer | `2` |
| both coefficients odd, XOR | `0` |
| phase C replaced by `-1`, signed integer | `0` |
| phase C replaced by `+2`, XOR (`c&1` false) | `1` |
| cancellation-free norm after the two `+1` gates | `2`, then `3` |

The reverse-orientation coefficients are `(-1, -1)` in reverse record order.
Started from the integer image `2`, that walk returns to `0`. Started from
`0`, it ends at `-2`. The negation is the inverse of the completed forward
image. It is not a second forward addition, and it is not the coefficient
written into the phase-C record.

### Eight-bank sign

The published local and bridge signs restore the `2K × 2K` identity for `K=1`
(no bridges) and `K=2` (6 bridge shears). Replacing the reverse local
coefficient by `+1` leaves

`[[3, 2], [-2, -1]]`

at `K=1`. Each of the six omitted `K=2` bridge shears also misses the
identity. This is the same sign split the consumer uses. It is not a replay
of a hosted schedule.

### What this does not say

The F2 column check is consistent with the interleaved lemma's cleanup
inverse. An integer interpreter that uses the stored phase-C coefficient as a
signed addition is not. The cancellation-free norm is a magnitude bound; its
growth is not a claim that the norm was meant to return to 1. No histogram,
supplier, or κ changes. The selected 111-port word, its production
`249-records.bin`, the complex record format, and `make frontier1094-verify`
were not run.

## Reproduce

From the repository root, with `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/phase-c-add-coefficient/verify.py
python3 scripts/research_package.py --package research/phase-c-add-coefficient --check-only
python3.12 scripts/research_package.py --package research/phase-c-add-coefficient
```

The marker is `PASS_PHASE_C_ADD_COEFFICIENT`. The checks raise on failure, so
`python3 -O` does not drop them.

Environment for the recorded run: Python 3.12.3, `g++` 13.3.0 as `/usr/bin/c++`,
`libboost-dev` installed, `PYTHONOPTIMIZE` unset. numpy 2.5.4, sympy 1.14.0
and scipy 1.18.1 were already installed from
`research/e8-bit-p111-tuned/requirements.txt` and are not imported here. No
C++ translation unit was compiled.

## Open next questions

**Production record file.** Does a `249-records.bin` emitted from the shipped
111-port word contain any ADD whose coefficient is not `+1`? The exporter has
no other coefficient, but a later editor could change the bin. This matters
because the doubling witness is about the bytes a consumer reads, not only
about the generator text. First step: unpack that bin and count the distinct
ADD coefficients in phases 4 and 5. Blocker: this package does not load the
shipped word or a production record file.

**Complex cleanup coefficient.** Which complex or Gaussian record emitter
writes a cleanup as a second `+1` rather than a subtraction? The same integer
doubling applies to any such opcode, and this bit record does not identify
it. First step: find the complex gate exporter and read the coefficient on
the gate that inverts one source write. Blocker: this package reads only the
two pinned bit files.

## Credit

The record format and the `+1` emission are Dylan Crow's, with Anthropic
Claude assistance, in the carrier-skeleton exporter (Git blob
`3632d370486a02f5456f7643ced03f8c925b2350`). The consumer's XOR, absolute
norm, and reverse-cover negation are the generalised stage template of
DreamingOfClouds, chafreaky, Zhihao Chen and eumemic, blob
`3df12bd632f1fdba825ced57110a1fee82eb2857`; the file header retains their
assistance notices. The interleaved lemma's F2 inverse is eumemic's, from
PR #543. A fork note, `research/full-frame-c-climb` (hevlyo pull request 54),
showed that one integer addition replayed by a second addition doubles, and
left the compiler opcode open. This package answers that question for the
pinned bit exporter and does not repeat the frame-climb census. That fork
note is not an upstream merge.

Apache-2.0. Substantial AI assistance drafted the argument, the checker, and
these notes. This is not independent human review.

Discussion writes are not available in this session: the configured GitHub
interface has no discussion-write tool. No discussion post was sent, and the
write was not retried.

## Overlap

`python3 scripts/find_overlap.py --task uniform-transfer-audit` on 2026-12-09,
with complete pagination of 327 open PRs and 8063 discussion records, matches
those three catalogue terms broadly. The nearest distinct notes are the F2
`K_equals_D` census on R439 words (discussion 1166) and the H2 framed-transfer
note in PR 2721. A second search the same day for `phase-C coefficient`,
`export_records ADD`, and `cleanup coefficient +1` used that same complete
snapshot and returned one match, this README. Neither search reads code
diffs. No match is not a novelty certificate.
