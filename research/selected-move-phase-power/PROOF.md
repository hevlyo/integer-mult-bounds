# Selected #7000 chart-map absolute phase is i^{p f}

Prepared with substantial AI assistance. Apache-2.0.
No new κ. Assumption ID: `native_all_columns`. This is one implication, not that
assumption and not the other four.

## 1. Proposition

Let the selected word be
`research/shared-wire-split-composition/data/final.json.gz` on canonical main
`80ed882d2a2352529f5be06672459cedf856c1eb` (PR #7000, κ = 363005817/100000000000).
Its schema is `p104-accumulated-block-composition/2`. Each register carries a
chart index. At column multiplicity `f ≥ 1` the physical operator of a width-1
Clifford `U` on `(C^2)^{⊗9}` is the tensor power `U^{(⊗)f}` on `f` consecutive
9-qubit blocks.

A chart change from frame `a` to frame `b` denotes

```text
U = chart(a)^† chart(b),
```

where `chart(i)` is `canonical_frame(9, frames[i])` from the frozen
`clifford_exact.py` of the selected package. `lower_child(U)` splits `U` into
monomial factors. `native_verify.recipe` turns those factors into a circuit.
On this word every positive-rank circuit has left monomial phase `0`, and the
right monomial contributes a single residue `p ∈ {0,1,2,3}`. Rank-zero main
adapters store that residue on the single left monomial. The global phase of
`U` is `i^p`. The same lowering is used for helper endpoints and for the 104
main boundary adapters of the selected application review.

**Proposition.** For every integer `f ≥ 1`,

```text
U^{(⊗)f} = i^{p f} U_0^{(⊗)f},
```

where `U_0` is `U` with its global phase gates removed. The equality
`i^{p f} = i^p` holds for every `f ≥ 1` if and only if `p = 0`.

The selected word has 1,877 distinct MOVE operators, and 3,884 MOVE events,
with `p ≠ 0`. The complete paid/helper catalogue of 3,057 maps has 1,945 maps
with `p ≠ 0`. All 104 main output adapters have `p = 3`.

The identity `i^{p f}` is the global-phase case of the monomial lift already
written for older words. The census below is the binding for the current
selected caller. The #6030 census in `research/move-chart-phase-power` does not
transfer: that word has 2,886 MOVE pairs, and successor intake does not reuse
its admission.

## 2. Lemmas

**Lemma A (global phase).** A gate `('phase', p)` multiplies every amplitude by
`i^p` and commutes with every gate in the circuit. Therefore `U = i^p U_0`.

*Proof.* `clifford_exact.Op.zero_state` and `native_verify.state` both apply
that gate by rotation on every stored amplitude, with no address change. A
scalar multiple of the identity commutes with every linear map, so the gates
may be collected at the front. `monomial` appends the phase only after a
phase-free tableau representative, and `lower_child` preserves the operator,
including `zero_state`. ∎

**Lemma B (tensor power).** For every integer `f ≥ 1`,
`U^{(⊗)f} = i^{p f} U_0^{(⊗)f}`.

*Proof.* For a scalar `c` and a linear map `A`, `(c A)^{(⊗)f} = c^f A^{(⊗)f}`.
Take `c = i^p` and `A = U_0`. ∎

**Lemma C (the width-1 integer is not invariant).** `i^{p f} = i^p` for every
integer `f ≥ 1` if and only if `p ≡ 0 (mod 4)`.

*Proof.* The case `f = 2` says `2p ≡ p (mod 4)`, hence `p ≡ 0 (mod 4)`. If
`p ≡ 0 (mod 4)`, then `i^{p f} = 1 = i^p` for every `f`. The residues recorded
by this compiler lie in `{0,1,2,3}`, so the condition is `p = 0`. ∎

The three nontrivial residues already fail at width 2:

| `p` | width-1 factor | width-2 factor |
|---:|---|---|
| 1 | `i` | `i^2 = -1` |
| 2 | `-1` | `i^4 = 1` |
| 3 | `-i` | `i^6 = -1` |

## 3. Binding to the selected caller

`verify.py` walks every event. A `MOVE` is accepted only when its source frame
is the role's current chart, its private flag matches owned-slot membership,
public transport strictly enlarges the span, and owned transport stays nested
in either direction. The walk ends on the declared public exit charts. It
counts 6,310 `MOVE`s, 61,180 `ADD`s, 3,662 `SCALE`s, one `COPY`, 54 `INIT`s
and 54 `CLEAR`s, including 23 owned rises. A source-frame edit and a collapsed
destination are rejected.

`lower_child` on the 2,971 distinct MOVE endpoint pairs gives:

| `p` | distinct MOVE pairs | MOVE events |
|---:|---:|---:|
| 0 | 1094 | 2426 |
| 1 | 1015 | 2319 |
| 2 | 266 | 466 |
| 3 | 596 | 1099 |
| total | 2971 | 6310 |

The 1,080 helpers contribute 182 distinct endpoint pairs, of which 86 are not
MOVE pairs. Those 86 helper-only maps have phase counts 18 / 36 / 14 / 18.
Together with the MOVE pairs they form the 3,057-map paid/helper catalogue of
the selected application review, with phase counts 1,112 / 1,051 / 280 / 614.

The 104 main input adapters are rank-zero maps of phase 0. The 104 main output
adapters are rank-zero maps of phase 3. Copying the width-1 integer therefore
fails on every main output adapter already at width 2.

For every positive-rank map the left phase is 0, the child rank equals the
absolute frame-length gap, and the sum of the recipe's phase gates equals
`p`. Rank-zero adapters store `p` on the left monomial. One
operator of each observed residue is compared in `native_verify.state`:
deleting the phase gates and rotating the phase-free image by `p` reproduces
the original state, and rotating by `p+1` does not. Those states are controls
for Lemma A. Lemmas B and C are the identities above; they do not depend on a
finite width sample.

## 4. What remains

Per-column execution of the width-1 circuit, phase gate included on each
column, is exactly `U^{(⊗)f}`. Lemma B says that implementation is consistent.
The false reading is that the integer `p` stored for width 1 is itself the
joint phase at every multiplicity.

This does not re-prove the width-1 identity between `U` and the signed-Pauli /
Gaussian interpreter. The selected application review already records that
check for all 3,057 catalogue maps and 104 main-boundary pairs. That check is
not an all-width theorem. Spectators, whole-job adapters at every multiplicity,
and fixed-tape tariffs stay open.

`owned_erasure`, `compiler`, `precision_tape` and `analytic_recovery` are
untouched. The four-premise specialization package claims a source-specific
native realization; this census does not review that claim and does not
discharge `native_all_columns`. No outer row, admitted BIT budget or selected
κ changes.

## 5. Downstream effect

An all-width certificate that copies the width-1 phase integer into one joint
recipe, without replacing `p` by `p f (mod 4)`, mis-signs every nontrivial
chart map at width 2. A correct certificate tensors the width-1 operator, or
raises each global phase in that way. The 1,094 phase-zero MOVE pairs, 18
phase-zero helper-only maps and 104 phase-zero main input adapters are the
only maps in this census for which the two readings agree at every positive
multiplicity.
