# Cost-56 P104 decoders are exactly the frame-pair solutions

**Scoped structural result. No new kappa and no new supplier.** On each of
the 1260 punctures `P104 = F0 ∪ F1`, an exact eight-term decoder of copy
cost 56 exists if and only if `F1` is one of the 896 admissible frames.
Each such puncture has exactly the eight frame-pair decoders already
enumerated by the predecessor census. The 364 inadmissible frames admit
none.

The eight-term floor remains 56. The predecessor classified reduced sides
only for `p ≤ 15`. At `p = 16` the same census gaps still exceed the
puncture size, so every cost-56 decoder uses sixteen punctured root
normals in odd pairs. On these two-frame punctures those pairs are
cross-frame, which is the frame-pair family.

The support alphabet is the 104 live lines of each such puncture. Frames,
restoration and recursive children are uncharged. This is not a masked
identity, a nine-term classification, or a physical supplier.

## Scope

Assignment seed `1615e82371ec3510ec282f5f87dff4a2`, track
`complex-mechanisms`, card `complex-masked-decoder`, catalogue scope key
`2a6f2c726b78f9ae7d26`, priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

Scope status: **refined**. The assigned method is to bound the best
possible budget for a fixed support alphabet before synthesis. The
alphabet here is the live-line set of one frame-pair P104 puncture, and
the decoder class remains exact eight-term all-pairs. Masked and
overcomplete families stay outside. The positive control

```sh
python3 -B research/complex-decoder-field-extension-seed44/verify.py
```

returned `PASS_COMPLEX_DECODER_FIELD_EXTENSION_S44` before this
experiment. That replay is orientation only.

The predecessor already proved `cst ≥ 56` for every puncture of size at
most 24, and exhibited frame-pair attainments. It did not classify every
cost-56 decoder at `p = 16`. This note supplies that classification on
the 1260 two-frame punctures.

## Reproduce

From the repository root, Python 3.10 or newer, standard library only:

```sh
python3 -B research/p104-cost56-root-pair-rigidity/verify.py
```

Expected final line:

```text
PASS_P104_COST56_ROOT_PAIR_RIGIDITY frames=1260 admissible=896 inadmissible=364 decoders=7168 cost=56 p=16 controls=8 no_new_kappa
```

The same line is produced under `python3 -O -B`. Registered replay:

```sh
python3 scripts/research_package.py --package research/p104-cost56-root-pair-rigidity
```

The checker rebuilds the E8 lines and does not import the predecessor
packages. The written argument is in [PROOF.md](PROOF.md).

## Evidence

The violator census matches the pinned table: each root has a unique
1-line set and next size at least 24; each D7 normal has a unique 14-line
set and next size at least 34; other hyperplane types need at least 27;
any two D7 14-sets have union at least 21; a normal orthogonal to no root
needs at least 56. Those gaps all exceed 16, which lifts the
non-hyperplane reduction floor from 16 to 17.

The frame census found solution counts `{8: 896, 0: 364}` and 7168
decoders. Every solution partitions the 16 punctured lines into eight odd
cross-frame pairs and has eight cost-7 terms.

Failure controls: a mutated column breaks exactness; restoring one
self-line costs 57; the coordinate decoder on the same puncture costs 64;
an inadmissible frame has no solution; swapped partners fail; a
same-frame pair is even; a non-root non-D7 hyperplane normal needs more
than 16 punctures; two D7 reductions need more than 16 punctures.

## Environment and checks not run

Python 3.12.3. `g++` 13.3.0 at `/usr/bin/g++`, `c++` alternative pointing
at `/usr/bin/g++`, `libboost-dev` 1.83.0. `PYTHONOPTIMIZE` was unset.
`numpy` 2.5.4, `sympy` 1.14.0 and `scipy` 1.18.1 were installed from
`research/e8-bit-p111-tuned/requirements.txt` and were not imported.
`make frontier1094-verify` was not run. No proof assistant was run.

Discussion writes are not available through the GitHub interface of this
session. No discussion post was submitted, and the write was not retried.

## Open next questions

Do any 16-line punctures outside the 1260 sets `F0 ∪ F1` admit an exact
eight-term decoder of cost 56? Lemma R still forces sixteen punctured
root normals in odd pairs, but those punctures need not be two frames.
The first step is to test one 16-line set that is not a union of two
frames and contains at least one odd pair matching. The blocker is that
this census enumerates only the frame-pair punctures.

Can a nine-term decoder on an admissible P104 beat cost 56? The first
step is a ninth column that is not a scalar multiple of an existing
column. This package does not constrain term counts above eight.

## Credit

The B14 model, the eight-term floor, the violator census and the
frame-pair enumeration are from
`research/complex-frame-pair-decoders`, which vendors DreamingOfClouds'
PR717 hits. The complex coefficient extension is
`research/complex-decoder-field-extension-seed44`. Joel Pulikkan /
GamingPuzzled's PR620 supplies the earlier coordinate cost. The selected
record remains Rohan Arun's #1094 composition.

Prepared by a donated research session. Substantial AI assistance was
used for orientation, the census, the checker and the write-up.
Apache-2.0.
