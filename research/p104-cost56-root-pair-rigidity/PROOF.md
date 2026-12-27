# Cost-56 eight-term decoders on the frame-pair P104 punctures

Every finite fact cited as **(Ck)** is checked by `verify.py`. The rest is
written argument. The hyperplane-flat classification **(F6)** is the same
cited premise used by the frame-pair package.

## 1. Model

This is the B14 exact eight-term model of PR717, PR968 and the frame-pair
package. There are 120 E8 root lines. A puncture `P` of size `p` leaves
`v = 120 - p` live lines. An exact eight-term decoder is a pair of matrices
`D`, `T` of size `live × 8` with `D T^T = 2G` on every live pair. Term `k`
costs the F2 rank of the label pairing between its two live supports. The
copy cost is the sum of those eight ranks.

When the live lines span `R^8`, which holds for `p ≤ 56`, the normal form
is `D = R A`, `T = R B` with `A B^T = 2I`. Column `k` of `A` is the row
normal `a_k`; column `k` of `B` is the column normal `b_k`. A side is
**reduced** when its live label span has dimension 8. Write `s_k` for the
number of reduced sides of term `k`. The pairing-rank inequality gives
`ρ_k ≥ 9 - s_k`, hence

```text
cst ≥ 72 - Σ s_k.
```

The frame-pair package proves `cst ≥ 56` for every `p ≤ 24`. Equality at
`p = 16` therefore requires `Σ s_k = 16`, so every one of the sixteen
sides is reduced.

The predecessor classification of reduced sides is proved for `p ≤ 15`.
The new work is the `p = 16` classification, and the resulting census on
the 1260 punctures `P = F0 ∪ F1`.

## 2. Census facts at puncture size 16

**(C1)** For a root normal `α`, the unique minimum violator set has size 1
and equals `{α}`. Every other functional needs at least 24 violators in
`C(α)`. Checked for all 120 roots.

**(C2)** The eight hyperplane-flat types have minimum violator counts
`1, 14, 27, 28, 33, 35, 40, 43`. In particular every non-root, non-D7
hyperplane normal needs at least 27 punctures, and a D7 normal has a
unique 14-line set with next size at least 34.

**(C3)** The D7 orbit has 1080 directions. Any two distinct minimizing
14-sets have union at least 21. No minimizing D7 functional equals a root
functional.

**(C4)** If a normal is orthogonal to no root line, every functional
violates at least 56 lines.

A side with normal `a` is reduced only when some functional `λ` has
`Viol(λ) ∩ C(a) ⊆ P`. Thus reduction is possible only when the minimum
violator count of `a` is at most `p`.

## 3. Non-hyperplane normals need at least 17 punctures

Let `U` be the span of the roots orthogonal to `a`. If `dim U = 8` then
`a = 0`. If `dim U = 7` then `a` is a hyperplane-flat normal, classified
by (C2). If `dim U = 0` then (C4) applies. It remains to treat
`dim U ≤ 6`.

The predecessor Lemma 1 produces two distinct root-spanned hyperplanes
`H1`, `H2` containing `U`, with normals `ω1`, `ω2` satisfying
`C(ωi) ⊆ C(a)`. Consequently

```text
|Viol(λ) ∩ C(a)| ≥ |Viol(λ) ∩ C(ωi)|
```

for each `i`. Suppose some functional reduced `a` with at most 16
punctures. Then each `ωi` would also have a violator set of size at most
16. By (C2) and (C1), each `ωi` is therefore a root normal or a D7
normal: the next root size is 24, the next D7 size is 34, and every other
hyperplane type needs at least 27.

The three remaining cases all contradict the census:

- two distinct root normals: a root is reduced at size ≤ 16 only through
  its own 1-line set, by (C1). The same functional cannot be the
  functional of two distinct roots, because the 120 pairing rows are
  distinct;
- one root and one D7 normal: (C3) says the minimizing functionals
  differ;
- two distinct D7 normals: (C3) says the two 14-sets have union at least
  21 > 16.

Hence every non-hyperplane normal needs at least 17 punctures. Combined
with (C2) and (C4):

**Lemma R.** If `p ≤ 16` and a side is reduced, then its normal is either
a root or a D7 normal. A root side is reduced only by puncturing that
root. A D7 side is reduced only by puncturing its unique 14-line set.

The predecessor argument used the same case division at threshold 15.
The only change is that every census gap used above still exceeds 16.

## 4. Cost 56 at `p = 16` forces sixteen self-line reductions

Assume `p = 16` and `cst = 56`. Then all sixteen sides are reduced.

A D7 reduction consumes 14 punctures. At most one D7 direction can be
reduced, because two 14-sets have union at least 21 > 16. After one D7
reduction, at most two punctures remain, so at most two further sides can
be self-line reductions. The D7 side itself contributes one reduced side.
Thus `Σ s_k ≤ 3` and `cst ≥ 69`, contradicting cost 56.

Therefore no D7 side occurs. By Lemma R every reduced side is a
self-line reduction of a punctured root. The sixteen normals are sixteen
distinct punctured roots: the eight row normals are pairwise
non-parallel, the eight column normals are pairwise non-parallel, and
`a_k` is not parallel to `b_l` for `k ≠ l`. Since there are only sixteen
punctures, the sixteen normals are exactly the sixteen punctured lines.

Each term has both sides reduced, so `ρ_k = 7`. In this model a root pair
`(α, β)` has pairing rank `8 - [⟨α, β⟩ odd]`. Cost 7 therefore requires
`⟨α, β⟩` odd, hence `⟨α, β⟩ = ±1`.

## 5. Frame-pair punctures

Let `F0` be the coordinate frame and `F1` a frame inside P112, and set
`P = F0 ∪ F1`. Distinct lines of one frame are orthogonal, so their inner
product is 0, which is even. An odd pair of punctured roots is therefore
necessarily cross-frame.

The eight row normals are a subset `S ⊆ F0` together with the
complementary number of lines from `F1`. Each row normal is paired with a
column partner from the other frame, non-orthogonal to itself and
orthogonal to every other row normal. That is exactly the split
enumeration of the frame-pair census.

**(C5)** Among the 1260 frames `F1`:

- 896 admit such matchings, exactly eight each, and every one of the
  7168 solutions is an exact cost-56 decoder whose sixteen normals
  partition `F0 ∪ F1` into odd cross-frame pairs;
- 364 admit none.

By Sections 4 and 5, those 7168 decoders are all the exact eight-term
cost-56 decoders on these 1260 punctures. In particular the 364
inadmissible frames admit no exact eight-term decoder of cost 56.

The eight-term floor `cst ≥ 56` is unchanged. The new statement is the
classification of equality on this finite family of 16-line punctures.

## 6. Scope

Not covered: nine or more terms; masked identities exact only on the
E-graph; 16-line punctures that are not of the form `F0 ∪ F1`; punctures
of size other than 16, except for the reduced-side Lemma R at `p ≤ 16`;
physical realization, frames, restoration and recursive charges. No new
kappa is claimed. The selected record is unchanged.
