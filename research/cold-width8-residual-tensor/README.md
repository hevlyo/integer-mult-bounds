# Cold width-8 residual tensor

**Finite exact identity. No new κ. The selected frontier is unchanged.**

## Task card

```text
Task ID / proposed scope key: formal-interface-lemma / e3ffea67887eeb4c396c
Base commit: ef5f39403610d231a0c27e8a6b4f08c10209bcd6
Chooser seed: 723814ae5bf181ae1af0ca66e827daea
Track: independent-verification
Concrete object: fourierC(8) on C^512 versus C8 ⊗ id on C^256 ⊗ C^2
Scope status: refined. The card asks for one interface lemma. This is the
  width-8 tensor step named by cold_hyperplane_width and exact_cold, which
  Exact.rTensor_C7 does not state.
Existing restriction: rTensor_C7 is seven gates on the split C^128 ⊗ C^4.
Method: exact rational arithmetic for the Clifford C-gate formula, all 512
  basis columns. No Lean kernel and no emitted word.
Nearest overlap: the phase-sharp pre/post wrapper lemmas and the in-repo
  checker gap (discussions 1317 and 2703, PRs 2706 and 3052) concern the three
  certified non-cold pairs and their monomial records. They do not identify
  fourierC(8) with C8 ⊗ id. rTensor_C7 is the width-7 predecessor, not this split.
Optimistic budget: the identity is a tensor factorization, not a supplier saving.
Success: all 512 columns agree, and a sign flip and a qubit-8 gate fail.
Falsification: any column mismatch.
Predecessor: Jeremy Kothe's hyperplane-end Lean package (Exact.rTensor_C7,
  Multi.exact_cold, Multi.cold_hyperplane_width, Clifford.gC).
```

## Proposition

Let `f_r` be the circuit `fourierC(r)` from `HyperplaneEnd/Exact.lean`: the gates
`C(2^i, +1)` for `i < r`, in that order. The gate formula is the one in
`HyperplaneEnd/Clifford.lean`:

`v'(x) = ((1 + i) v(x) + (1 - i) v(x ⊕ q)) / 2`.

List order is application order, because `cL (g :: c) = cL c ∘ gL g`.

**Width-8 residual tensor.** On `ℂ^512`, with the coordinate split
`x = a + 256 b` (`a < 256`, `b < 2`),

`f_8 = C_8 ⊗ id`,

where `C_8` is the same eight-gate product on `ℂ^256`. Each gate has
`q = 2^i < 256`, so it preserves bit 8, and the product on each spectator
slice is the 256-dimensional product.

`Exact.rTensor_C7` states the same pattern for seven gates and the split
`x = a + 128 b` (`a < 128`, `b < 4`). That file contains no `rTensor_C8` and
no `fourierC 8`. Eight gates are not a tensor identity for the width-7 split:
`f_8(e_0)` has positive squared mass on addresses `≥ 128`, while `f_7(e_0)`
has none.

`Multi.cold_hyperplane_width` gives a cold end residual width
`dim U − dim ⊥ = 8` and one spectator. `exact_cold` rewrites hypothesis (N)
as `T_U = L (C ⊗ id) R` once `T_⊥ = id`. The identity above is the `C ⊗ id`
factor at that width. It does not choose `L` or `R`.

## Evidence

`verify.py` checks every basis column in exact rational arithmetic.

- One gate on `ℂ^2`: `C(q=1) e_0 = ((1+i)/2, (1-i)/2)` and the `e_1` column is
  the swap of those values. Both columns have squared mass 1.
- All 512 columns of `f_8` match `C_8 ⊗ id`. Each single gate `i < 8` does too,
  on sample inputs `0, 1, 17, 255` in both spectator slices.
- All 512 columns of `f_7` match `C_7 ⊗ id` on the `128|4` split. This repeats
  the shape of `rTensor_C7` and is not a new theorem.
- `f_8(e_0)` and `f_7(e_0)` both have squared mass 1. The part of `f_8(e_0)`
  on addresses `≥ 128` has squared mass exactly `1/2`. The same part of
  `f_7(e_0)` is 0.
- Rejected: the eighth gate with `s = false`, and an extra gate on qubit 8.
  The qubit-8 gate moves both spectator slices.

Marker: `PASS_COLD_WIDTH8_RESIDUAL_TENSOR`.

## Reproduce

From the repository root, with Python 3.12 and `PYTHONOPTIMIZE` unset:

```sh
python3 -B research/cold-width8-residual-tensor/verify.py
python3 scripts/research_package.py --package research/cold-width8-residual-tensor
```

The checker is standard library only. Inputs are the four pinned hyperplane-end
files in `SOURCES.json`.

## What was not run

- `lake build`, `PrintAxioms.lean`, and the Lean kernel.
- `make frontier1094-verify` and any emitted HPE word.
- Hypothesis (N), `canon`, and the quadratic form `K` for any of the 511 hyperplanes.
- A proof that `T_⊥` is the identity operator. `PROOF.md` attributes that to
  `canonical_frame(n, ())`; this package does not recompute it.
- The selected supplier moment and any change of κ. Orientation only:
  `python3 -B scripts/research_baseline.py` printed
  `PASS_RESEARCH_BASELINE_BINDINGS_ONLY` at this base commit.

## Open next questions

Can one explicit rank-8 frame `U`, whose basis extension is the coordinate
subspace of qubits 0–7, be shown to satisfy

`canonical_frame(9, U) = K^{-1} (C_8 ⊗ id) K`

on all 512 basis vectors, global phase included?

That is the factorization `exact_cold` still takes as a hypothesis. The first
step is to evaluate `canon` from `Exact.lean` for that one frame and compare
circuits with the same rational arithmetic. The blocker is the unported
basis extension and quadratic form. The unshipped `clifford_exact` script named
in `PROOF.md` is not an input here, and this tensor identity does not choose `K`.

## Credit

The gate formula, `fourierC`, `rTensor_C7`, `exact_cold` and
`cold_hyperplane_width` are from the hyperplane-end Lean package prepared with
Claude Opus 5.5 and submitted by jeremykothe2. The phase-sharp wrapper lemmas
and the checker-gap finding remain separate results about the three certified
non-cold pairs.

Prepared by Riquelme Soares. Substantial AI assistance was used to read the
sources, write the checker, and record the result. No coding-agent product is
named. No independent human review is claimed. New work is Apache-2.0.
One attempt to comment on discussion 1166 returned FORBIDDEN
(`Resource not accessible by integration`). It was not retried.

## Overlap

Checked with `python3 scripts/find_overlap.py --task formal-interface-lemma`
on 2026-12-05. Coverage: 326 open PRs and 8063 discussion records, complete
pagination. A refresh the same day for `fourierC(8)`, `width-8 residual`,
`rTensor_C8` and `cold residual tensor` used a snapshot fetched at 12:15 UTC,
again 326 open PRs and 8063 discussions. The remote hits are supplier packing
notes (open PRs 466 and 448) and this package's own draft. An offline search
for `factor_iff_pre` found the phase-sharp pre/post wrapper work and the
pre-wrapper checker gap. Those bind serialized monomials of the three certified
non-cold pairs. They are not this split and not eight Fourier gates. No match
is not a novelty certificate. Closed-PR bodies outside the local ledger were
not all searched.
