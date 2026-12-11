# An antipodal ninth term on the pinned P104 hit costs at least 57

**Scoped negative result. No new kappa and no new supplier.** On DreamingOfClouds'
pinned PR717 P104 decoder, every exact antipodal split of one term into

```text
(d + e)(t/2)^transpose + (d - e)(t/2)^transpose
```

has copied-information cost at least **57** whenever both new row supports
are nonempty. The eight-term hit costs **56**. The bound is attained by
isolating any one support line. Root-span halving costs 63. A 22-line
cancellation costs 62 and moves the left factor out of the live root column
space. Frame changes and restoration were charged zero; the copy sum still
rises, so this shape cannot improve the binding complex moment.

The support alphabet is the 104 live lines of the coordinate frame plus
`P112[q]` for `q` in `[9, 15, 24, 46, 52, 66, 94, 104]`. The argument is in
[PROOF.md](PROOF.md). It is not an arbitrary nine-term classification, a
masked E-graph identity, or a statement about other punctures.

## Scope

Assignment seed `f1d2206a7ac85e3571532fa00d51f4e5`, track
`complex-mechanisms`, card `complex-masked-decoder`, catalogue scope key
`2a6f2c726b78f9ae7d26`, priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`.

Scope status: **refined**. The card asks for one overcomplete family on a
fixed support alphabet and for a change to the eight-term hypothesis. The
family here is the antipodal row perturbation of one term. Masked identities
stay outside. The positive control

```sh
python3 -B research/complex-decoder-field-extension-seed44/verify.py
```

returned `PASS_COMPLEX_DECODER_FIELD_EXTENSION_S44` before this experiment.
That replay is orientation only.

## Reproduce

From the repository root, Python 3.10 or newer, standard library only:

```sh
python3 -B research/p104-antipodal-ninth-term/verify.py
```

Expected final line:

```text
PASS_P104_ANTIPODAL_NINTH_TERM terms=8 rows=52 span=7 hyperplane_max=30 floor=57 attained=57 halving=63 cut=62 outside_rank=9 controls=3
```

The same line is produced under `python3 -O -B`. Registered replay:

```sh
python3 scripts/research_package.py --package research/p104-antipodal-ninth-term
```

The checker rebuilds the E8 lines, reads the clique from the pinned
frame-pair verifier, and checks the hit hash
`8e0178db02c14e1b29058cdbdbd50aac22f2b55a1ba21dc82f417610c9932526`.
It does not import or execute the predecessor.

## Evidence

For each of the eight terms the 52 row-pairing vectors are distinct,
nonzero, and span `F2^7`. All 127 hyperplanes contain at most 30 of them,
and 30 occurs. Every singleton has pairing rank 1. Two subspaces that
cover those 52 vectors and both meet the set therefore have dimensions
adding to at least 8, by the table in the proof. The other seven terms
contribute 49, so the total is at least 57.

Checked witnesses, all exact on the 104 by 104 live Gram:

| extension of term 0, or of every term where noted | copy cost | left rank |
|---|---:|---:|
| isolate one support line, all eight terms | 57 | 9 |
| cancel a 22-line hyperplane complement | 62 | 9 |
| `e = 0` halving | 63 | 8 |
| cancel the whole row support, drop the zero column | 56 | 8 |

Negative controls: a perturbation added to only one factor is not exact;
deleting one row line leaves pairing rank 7; adding 1 to one hit entry
breaks the eight-term identity.

## Environment and checks not run

Python 3.12.3. `g++` 13.2.0 at `/usr/bin/g++`, `c++` alternative pointing
at `/usr/bin/g++`, `libboost-dev` 1.83.0. `PYTHONOPTIMIZE` was unset.
`numpy` 2.5.4, `sympy` 1.14.0 and `scipy` 1.18.1 were installed from
`research/e8-bit-p111-tuned/requirements.txt` and were not imported.
`make frontier1094-verify` was not run. No proof assistant was run.

Discussion writes are not available through the GitHub interface of this
session. No discussion post was submitted, and the write was not retried.

## Open next questions

Can a nine-term all-pairs decoder on this same hit beat cost 56 when the
new column is not a scalar multiple of an existing column? That is the
remaining way a rank-1 residual might lower the decoder constant. The
first step is to keep these eight root-span columns, add one root-span
column, and test left residuals of rank at most 1. No normal form yet
makes that residual finite.

Does every admissible frame-pair P104 hit have this same packing, 52
distinct rows and hyperplane maximum 30? The constant 57 depends on it.
The first step is the 127-hyperplane census on one cost-56 decoder from
each of the 896 admissible frames. Those frames are not inputs here.

## Credit

The hit, the B14 label-pairing cost and the P104 clique are DreamingOfClouds'
PR717, head `4a97676294f9fa413b65986e9984fddeda71e4cc`. The eight-term floor
and the clique record in this checkout are the frame-pair package. The
complex eight-term extension is the seed44 package; its per-term bound is
not reused, because these ninth columns need not lie in the live root span.
Mihir Srivastava's single-lift obstruction and the later fixed nine-term
normal forms concern other mechanisms. This note only classifies the
antipodal split of this hit.

Prepared by Riquelme Soares. Substantial AI assistance was used for
orientation, the packing argument, the checker and the write-up.
Apache-2.0.
