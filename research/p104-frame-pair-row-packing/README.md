# Every admissible frame-pair P104 decoder has the 52-row packing

**Scoped negative result. No new kappa and no new supplier.** On every one
of the 7,168 admissible frame-pair P104 decoders, every term has 52
distinct nonzero row-pairing vectors spanning `F2^7`, and every hyperplane
contains at most 30 of them. The same covering table that priced an
antipodal ninth term at 57 on the pinned PR717 hit therefore applies to
this whole family. Isolating one support line still attains 57. The
eight-term cost remains 56.

The support alphabet is the 104 live lines of each such puncture. The
argument is in [PROOF.md](PROOF.md). It is not an arbitrary nine-term
classification, a masked E-graph identity, or a statement about cost-56
decoders outside the frame-pair family.

## Scope

Assignment seed `d69cd411d2bb3bad8ce36452b450bbc6`, track
`complex-mechanisms`, card `complex-masked-decoder`, catalogue scope key
`7acfe4d9cac04f7ba4cb`, priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

Scope status: **refined**. The card asks for one overcomplete family on a
fixed support alphabet and for a change to the eight-term hypothesis. The
family here is the antipodal row perturbation of one term of a frame-pair
P104 decoder. Masked identities stay outside. The positive control

```sh
python3 -B research/complex-decoder-field-extension-seed44/verify.py
```

returned `PASS_COMPLEX_DECODER_FIELD_EXTENSION_S44` before this experiment.
That replay is orientation only.

This answers the packing question left by the earlier one-hit antipodal
note: whether every admissible frame-pair P104 decoder has 52 distinct
rows and hyperplane maximum 30. The constant 57 depended on that packing.

## Reproduce

From the repository root, Python 3.10 or newer, standard library only:

```sh
python3 -B research/p104-frame-pair-row-packing/verify.py
```

Expected final line:

```text
PASS_P104_FRAME_PAIR_ROW_PACKING frames=1260 admissible=896 decoders=7168 terms=57344 rows=52 span=7 hyperplane_max=30 attained_functionals=24 floor=57 controls=5
```

The same line is produced under `python3 -O -B`. Registered replay:

```sh
python3 scripts/research_package.py --package research/p104-frame-pair-row-packing
```

The checker rebuilds the E8 lines, enumerates the frames and frame-pair
solutions, and checks the pinned hit hash
`8e0178db02c14e1b29058cdbdbd50aac22f2b55a1ba21dc82f417610c9932526`.
It does not import or execute the predecessor.

## Evidence

The census found solution counts `{8: 896, 0: 364}` and 7,168 decoders.
All 57,344 terms have packing key `(52, 52, 52, 0, 7, 0, 30)`, singleton
pairing rank 1, and hyperplane maximum 30 attained by 24 functionals.
The pinned PR717 hit is exact, has the same packing, and matches exactly
one of the eight frame-pair decoders on its clique.

On the first reconstructed decoder, isolating one support line of each
term is exact and costs 57.

Negative controls: a claimed hyperplane maximum of 29 is false; deleting
one row line leaves pairing rank 7; a one-sided perturbation is not exact;
an inadmissible frame has no solutions; adding 1 to one reconstructed
entry breaks the eight-term identity.

## Environment and checks not run

Python 3.12.3. `g++` 13.3.0 at `/usr/bin/g++`, `c++` alternative pointing
at `/usr/bin/g++`, `libboost-dev` 1.83.0. `PYTHONOPTIMIZE` was unset.
`numpy` 2.5.4, `sympy` 1.14.0 and `scipy` 1.18.1 were installed from
`research/e8-bit-p111-tuned/requirements.txt` and were not imported.
`make frontier1094-verify` was not run. No proof assistant was run.

Discussion writes are not available through the GitHub interface of this
session. No discussion post was submitted, and the write was not retried.

## Open next questions

Can a nine-term all-pairs decoder on one of these hits beat cost 56 when
the new column is not a scalar multiple of an existing column? That is
the remaining way a rank-1 residual might lower the decoder constant.
The first step is to keep these eight root-span columns, add one
root-span column, and test left residuals of rank at most 1. No normal
form yet makes that residual finite.

Does any exact cost-56 P104 decoder lie outside this frame-pair family
and fail the 52-row packing? The first step is to compare the supports of
one non-frame-pair cost-56 decoder, if one is exhibited, against the
packing key checked here. The blocker is that this census enumerates only
the 7,168 frame-pair solutions.

## Credit

The frame-pair census, the B14 label-pairing cost and the P104 clique are
from the frame-pair package, which vendors DreamingOfClouds' PR717 hits
at head `4a97676294f9fa413b65986e9984fddeda71e4cc`. The eight-term floor
and the complex extension are the seed44 package. The one-hit antipodal
packing and the covering table were recorded on the fork as
`research/p104-antipodal-ninth-term`; this note extends that packing from
one hit to the 7,168 frame-pair decoders. Mihir Srivastava's single-lift
obstruction concerns a different nine-term mechanism.

Prepared by Riquelme Soares. Substantial AI assistance was used for
orientation, the census, the checker and the write-up. Apache-2.0.
