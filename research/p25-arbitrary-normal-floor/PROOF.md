# Copy floor for every exact eight-term decoder at 25 punctures

The p≤24 theorem in
[the frame-pair proof](../complex-frame-pair-decoders/PROOF.md) says that an
exact eight-term decoder on any puncture of at most 24 root lines has
label-pairing cost at least 56. This note takes the first larger size. The
root-normal subfamily was bounded by the dimension inequality at 54 in
Cinna Davis's PR #2237. The inequality is not tight, and the same floor 56
holds for arbitrary real normals.

## Theorem

Let P be any 25 of the 120 E8 root lines, and let a₁,…,a₈ and b₁,…,b₈ be real
vectors with ⟨aₖ, bₗ⟩ = 2δₖₗ. The cost of term k is the F₂ rank of the label
pairing between the live lines not orthogonal to aₖ and those not orthogonal
to bₗ. The label bit of two lines is (⟨rᵢ, rⱼ⟩ + 1) mod 2. The sum of the
eight costs is at least 56, and 56 is attained.

No new κ, supplier, frame schedule, or restoration schedule is claimed.
Frames and restoration are charged zero in the accounting below; the copy sum
already refuses a better budget.

## Label rank

The 120×120 label matrix has F₂ rank 9, with distinct rows. For label spans
Vₓ and Vᵧ,

```text
ρ(X, Y) = dim Vₓ − dim(Vₓ ∩ Vᵧ⊥) ≥ dim Vₓ + dim Vᵧ − 9,
```

because dim Vᵧ⊥ = 9 − dim Vᵧ. This is identity (2) of the frame-pair proof.

## Where the span can fall

For a normal v, write C(v) for the root lines not orthogonal to v, and π₇(v)
for the least number of lines of C(v) whose removal cuts the label span to at
most 7. The eight fundamental-weight directions have the flat sizes and π₇
values in the frame-pair table. Only the root type has π₇ = 25. The other
seven types have π₇ ≥ 42. `verify.py` recomputes these eight values.

Every hyperplane flat of the E8 arrangement is Weyl-conjugate to one of those
eight types. That classification is the same cited Bourbaki / Orlik–Solomon
fact as in the frame-pair proof. It is not recomputed here.

If the roots orthogonal to v span at most six dimensions, the frame-pair
Lemma 1 gives π₇(v) ≥ 25, because C(v) contains C(ω) for some root
hyperplane ω and every flat type has π₇ ≥ 25. Thus, on a 25-line puncture, a
live support has label span ≤ 7 only when the puncture equals a size-25
codimension-2 violator of that normal.

A non-root normal does not realize span 7. Its size-25 violator would have to
contain a root violator P₀ ⊂ C(ω) ⊂ C(v) with |P₀| = 25, hence equal P₀. The
live labels of C(ω) \ P₀ span a 7-space inside ker λ_ω: every line of C(ω)
has odd inner product with ω, so pairing 0 with ω, while λ_ω(u_ω) = 1. The
roots orthogonal to ω span that hyperplane. They are not all orthogonal to v,
or v would be parallel to ω. Any such root β with ⟨v, β⟩ ≠ 0 survives in
C(v) \ P₀ and has λ_ω(u_β) = 1, so it extends the span to at least 8.

Span ≤ 7 therefore occurs only for a root normal α, and only on the 63 masks
{α} ∪ V enumerated below.

## One orbit, then a complete signature

Take α to be the line of (2, 2, 0, 0, 0, 0, 0, 0). Exactly 63 distinct 24-line
hyperplane sections of C(α) avoid α. Each union with {α} has 25 lines. The
reflections in the 63 roots orthogonal to α fix α and act transitively on
these 63 sets. Reflections in all 120 roots act transitively on the lines.
Each such reflection permutes the lines and preserves absolute inner products
and label bits; the checker tests every root reflection on every pair.

Absolute inner product, orthogonality, label span, and pair rank are
invariant. The signature below is therefore the signature of all 7,560 masks,
one per root.

For every one of the 63 masks of α, the checker finds:

- The owner's live support has label span 7 and self-pairing rank 6.
- Exactly 26 real directions have live label span ≤ 8. Each is parallel to a
  root. The owner has span 7. The other 25 have span 8. No direction has
  span ≤ 6, because every direction of span ≤ 8 appears in this census.
- Exactly one of the 26 is orthogonal to α. Call it β. Its live span is 8 and
  its self-pairing rank is 7. Every other direction orthogonal to α has span 9.
- The owner's reduced support pairs at rank ≤ 6 with exactly two normals: the
  owner itself, at rank 6, and β, at rank 6. β is orthogonal to α, so it is
  not a legal diagonal partner. Every root of nonzero inner product with α
  pairs at rank 7.
- The largest set of mutually orthogonal lines inside the mask has size 4.
- Putting any one punctured line back raises the owner span to 8.

The dimension lower bound on the owner self-pairing is 7 + 7 − 9 = 5. The
measured rank is 6, so that bound is not achieved.

## Case analysis

The row normals are pairwise non-parallel, and so are the column normals.
Distinct terms have orthogonal cross normals.

If P is not one of the 7,560 masks, every side has span at least 8, so every
term costs at least 7 and the sum is at least 56.

If P is special for α, a term costs at most 6 only when one side is the
span-7 owner support. The only such partners of rank ≤ 6 are α and β, and β
is illegal as a diagonal partner. The unique term of rank 6 is the term with
both normals parallel to α.

If the decoder does not use that term, every term costs at least 7.

If it does, every other normal is orthogonal to α. In that hyperplane the
only direction of span below 9 is β, of span 8. A term there costs at least 7
when both sides are β (and the measured rank is 7), at least 8 when exactly
one side is β, and at least 9 otherwise. The same cross-normal obstruction
keeps β on at most one term. The cheapest branch is therefore

```text
6 + 7 + 6·9 = 67.
```

In every branch the sum is at least 56.

## Attainment

The checker builds one frame-pair decoder: eight odd dual root pairs between
the coordinate frame and another frame. On the 16 frame lines the predecessor
calculus gives cost 7 per term. Nine further lines are punctured. The
resulting 25-set contains an orthogonal frame, while every special mask has
orthogonal clique 4, so the 25-set is not special. Each term still costs at
least 7, and deleting lines cannot raise rank, so each term remains exactly 7.
The checker tests D Tᵀ = 2G on all 95 × 95 live pairs. One corrupted column
fails that identity.

## Accounting

With v = 95 live lines and copy cost at least 56, the P1 weight used by the
frame-pair budget is

```text
8v − 9·cst ≤ 8·95 − 9·56 = 256.
```

The incumbent P112 weight is 8·112 − 9·64 = 320. The attained 16-line
frame-pair weight is 8·104 − 9·56 = 328. Also 56/95 > 64/112 > 56/104 = 7/13.
PR #2237 priced the unattained rank pattern (5, 7⁷) and found a ceiling about
8.965% below the selected local-word ceiling. Every cost vector proved here
dominates that pattern after sorting, or sits in the still heavier complement
branch. This note does not rerun that ceiling engine. It does not solve the
selected moment equation and does not change κ.

## Inherited obligations

The flat-classification citation, all-size/compiler realization,
common-label and mutable-source hypotheses, whole-call hosting, precision and
tape, analytic transfer, and the bit H1–H5 interface remain as in the selected
record. Masked identities, nine or more terms, and punctures larger than 25
are outside this theorem. The selected cold replay was not run.
