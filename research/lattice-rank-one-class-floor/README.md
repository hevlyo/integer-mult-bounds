# Rank-one frames inside one four-role lattice do not beat eight calls

**Exact paid-call minimum; no new κ.** Four roles, one fixed diagonal target, and
every rank-one address in the lattice below. The selected frontier, the selected
bit supplier and `upstream/` are unchanged. The bit primitive is not the binding
side.

## Scope

Assignment seed `53cc07fa7451d35ae10fb928fe9ff072`, track `bit-mechanisms`, card
`bit-new-register-model`, scope key `7084092dd726e7ba1f2f`. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected-record SHA-256
`10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32`. Catalogue
priority revision 2. Scope status: **refined**. The three-register model is not
reopened. The larger model is four binary roles and the address lattice named
by the four-role handoff in discussion 2091.

Let

```text
A = E11,  B = E22,  P = (1/2) [[1, 1], [1, 1]],  Q = A + B - P.
```

The lattice is `Λ = ZA + ZB + ZP`. A paid call is `I + ([F] + 1) N` in the
group algebra `F2[Λ]`, where `F` is a nonzero rank-one matrix in `Λ` and `N`
is any rank-one idempotent in `M4(F2)`. There are 120 such idempotents. The
target is

```text
diag([A+P], [A+Q], [B+P], [B+Q]).
```

This is outside the three-register theorem: that theorem has three roles and
address dimension 3. Free maps between calls, frames outside `Λ`, and a
different target are not included.

## Result

The exact number of paid calls is **8**.

The direct word uses two coordinate projectors on each role:

| role | calls | exponent |
|---:|---|---|
| 0 | `A`, then `P` | `A+P` |
| 1 | `A`, then `Q` | `A+Q` |
| 2 | `B`, then `P` | `B+P` |
| 3 | `B`, then `Q` | `B+Q` |

Those eight factors multiply to the target. Dropping the `P` call on role 0, or
replacing it by the rank-one class-zero frame `2P`, misses the target.

Every rank-one element of `Λ` has coordinates `(α, β, π)` in the basis
`(A, B, P)` satisfying `π(α+β) + 2αβ = 0`. Its class in `Λ/2Λ` is one of

```text
(0,0,0), (1,0,0), (0,1,0), (0,0,1), (1,1,1).
```

Witnesses are `2P`, `A`, `B`, `P` and `Q`. The other three nonzero classes are
impossible for every integer solution, not only inside a height box:

- `(1,0,1)` and `(0,1,1)` make `π(α+β) + 2αβ` odd;
- `(1,1,0)` reduces to twice an odd integer.

Degree 1 of a product only sees these classes. The zero class lies in the square
of the augmentation ideal, so those calls do not help the linear equation. The
other four classes give the full matrix equations

```text
S_A + S_Q = diag(1, 0, 0, 1),
S_B + S_Q = diag(0, 1, 1, 0),
S_P + S_Q = I.
```

A sum of `m` rank-one idempotents has rank at most `m` and trace `m` mod 2.
The resulting lower bound, minimized over all 65,536 choices of `S_Q`, is 8,
on exactly 64 masks. The direct word meets 8, so extra rank-one labels inside
`Λ` cannot make a shorter word. Adding a duplicate of an existing class does
not create a new degree-1 mask. A fictional label of the excluded class
`(1,0,1)` would drop this same relaxation to 6; the classification is what
keeps the floor at 8.

## Reproduce

From the repository root, with Python 3.12 and the standard library:

```sh
python3 -B research/lattice-rank-one-class-floor/verify.py
python3 -O -B research/lattice-rank-one-class-floor/verify.py
python3 scripts/research_package.py --package research/lattice-rank-one-class-floor --check-only
python3 scripts/research_package.py --package research/lattice-rank-one-class-floor
```

Expected final line of the package verifier:

```text
PASS_LATTICE_RANK_ONE_CLASS_FLOOR classes=5 floor=8 minimizers=64 direct_calls=8 excluded_classes=3 controls=8 no_new_kappa
```

The verifier checks the determinant identity, both exclusion arguments, five
witnesses, the rho table on every 4×4 matrix, the 65,536-mask minimum and its
64 minimizers, all 120 idempotents, the direct word, two mutations of that
word, the zero-target and single-role floors, and the fictional class witness.
`PYTHONOPTIMIZE` was unset except for the explicit `-O` run. `g++` is the
`c++` alternative and `libboost-dev` 1.83.0.1ubuntu2 is installed. Numpy
2.5.4, sympy 1.14.0 and scipy 1.18.1 were already installed from
`research/e8-bit-p111-tuned/requirements.txt` and were not imported.
`make frontier1094-verify` was not run.

## What is not claimed

No selected-frontier change, supplier admission, hosted replay, or κ change.
The degree-1 bound is not a classification of all words of length 8. Frames
outside `Λ`, nonabelian addresses, and free `D += K·H` maps are outside the
proof. Discussion writes were not available in this session's configured
GitHub interface, which can read discussions but not post them. No claim was
posted, and the write was not retried.

## Overlap

Discussion 2091 and PR 2085 already give the four-label floor 8 with 64
minimizers for this target. PR 2112 adds one frame `R = (1, 1/2)^T (1, 1/2)`
outside this index and shows that the six-call layer is empty; a later note
on that thread closes length 7 for that same `R`. This package does not rerun
those word searches. It classifies every rank-one frame of the original
lattice `Λ` and concludes that the whole of that alphabet, not one extra name,
still has minimum 8.

## Open next questions

A target whose address needs a class this lattice cannot represent. The present
target lives in `Λ`, so every legal frame is one of the five classes above and
the floor stays 8. A next target should use an explicit frame outside `Λ`, such
as `E12`, an odd number of times on a named role. The first step is to write
the degree-1 mask equations in `ZA+ZB+ZP+ZE12` and minimize the same rank/trace
floor before searching words. The blocker is a fair direct-word count: a new
target looks cheaper if its unshared bill was not fixed first. One new basis
vector that the target does not use is forced to mask zero and does not answer
this.

## Credit

The four-label equations and the request to price one fifth frame are from
discussion 2091 / PR 2085. The external frame `R`, its six-call exhaustion, and
the length-7 closure for that frame are from PR 2112 and the follow-up on the
same thread. The call shape `I + ([F] - 1) N` is the abelian register model of
eumemic's PR 288, as used by the three-register bound. Prepared by Riquelme
Soares with substantial AI assistance. No independent human review is claimed.
Apache-2.0.
