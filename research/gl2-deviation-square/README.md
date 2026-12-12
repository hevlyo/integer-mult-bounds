# Length-two GL2 deviations equal their length-four squares

**Scoped identity; no new κ.** In the coordinate-CNOT address group
`G = GL_2(F_2)`, the paid deviations `α(a) = [a]+1` and `α(b) = [b]+1`
satisfy

```text
α(a)^2 = α(b)^2 = 0,
α(a)α(b) = α(a)α(b)α(a)α(b),
α(b)α(a) = α(b)α(a)α(b)α(a).
```

Their commutator is therefore a length-four sum:

```text
[ab] + [ba] = α(a)α(b)α(a)α(b) + α(b)α(a)α(b)α(a).
```

The selected frontier is unchanged. This does not exclude a ten-call word
and does not price a supplier.

## Scope

Assigned card `bit-new-register-model`, scope key `7f5f4426ef796683c485`,
seed `731d4c4a8614349fa609adf2c5c6a2d9`, priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope status: **refined**.

The card asks whether a larger or nonabelian register model escapes the
abelian three-register obstruction. The address group here is nonabelian and
the target in view has four active roles, so the note does not stay inside
that abelian model. The concrete question is the commutator layer named after
the augmentation collapse: can `[ab]+[ba]` give a bound that sees the
commutator while ignoring longer products?

Labels, acting on column vectors over `F_2`:

```text
a = [[1,1],[0,1]],  b = [[1,0],[1,1]],  s = aba = bab.
```

A paid call is `I + α(g) N` with `g in {a,b}` and `N` a rank-one idempotent.
Only these two deviations are used. The four-swap direct bill is twelve calls.
The balanced ten-call case is untouched by the identity below.

## Result

Write products in `F_2[G]`. Then `α(a)α(b) = [1]+[a]+[b]+[ab]` and
`α(b)α(a) = [1]+[a]+[b]+[ba]`, so

```text
α(a)α(b) + α(b)α(a) = [ab] + [ba].
```

The two length-two products are distinct. Each equals its own square, as
displayed above. The span of all length-two words in `{α(a), α(b)}` is
2-dimensional and equals the span of all length-four words. The span of all
length-three words is a complementary 2-dimensional space. Their sum is
4-dimensional, matching `dim J^2` for the augmentation ideal `J`.

The linear functional `φ` that adds the coefficients of `[ab]` and `[s]`
satisfies

```text
φ(α(a)α(b)) = 1,  φ(α(b)α(a)) = 0,  φ([ab]+[ba]) = 1,
```

and `φ` vanishes on every length-three word. It takes the same value on
`α(a)α(b)` and on `α(a)α(b)α(a)α(b)`. So `φ` retains the commutator modulo
odd-length products, and it does not retain it modulo length-four products.

Aaron Wang's package `research/four-swap-balanced-j3-layer` (PR #1755, head
`f41de0127d4557fac52fc3dce386ed869526c17a`, on `canonical-main` and not in this
checkout) already proved `dim(J, J^2, J^3) = (5,4,4)`, hence `J^2 = J^3`, and
named the commutator as the next layer because `R/J^3` cannot see it. This
note rechecks those three dimensions and adds the square identity: the
commutator is visible modulo odd products and invisible once length four is
discarded, because it is itself a length-four sum. No ten-call exclusion
follows. The dimensions `(5,4,4)` are the predecessor's; the square is the
new identity.

## What was counted

The identity is in the group algebra, before the role matrices `N` are
attached. Every role of a later word still multiplies these same coefficients,
since scalar matrices commute with `α(g)`. There is no uncharged copy or
address map in the statement. The one-register word `aba` multiplies to `[s]`
and disagrees with the linear truncation `I + α(b)`; that check only confirms
the group law. A crossed word `α(a)α(b)α(b)α(a)` is not equal to `α(a)α(b)`.

## Reproduce

From the repository root, Python 3.12, standard library only:

```sh
python3 -B research/gl2-deviation-square/verify.py
python3 scripts/research_package.py --package research/gl2-deviation-square --check-only
python3.12 scripts/research_package.py --package research/gl2-deviation-square
```

Marker: `PASS_GL2_DEVIATION_SQUARE`. The verifier checks the group law, both
square identities, the even/odd spans, `φ`, a mutated product `a*b = 1`, and
the contrast that in `F_2[C_4]` the element `[g]+1` squares to something
nonzero and different from its fourth power.

## Checks not run

`make frontier1094-verify` was not run. No ten-call census and no evaluation
of `φ` on a full ten-factor expansion were run. No Lean proof and no
independent human review is claimed.

Discussion writes are not available in this session: the configured GitHub
interface has no discussion-write tool, and earlier writes from this account
were refused. No claim was posted, and the write was not retried.

Local environment: CPython 3.12.3. `g++` 13.2 and `libboost-dev` 1.83 are
installed, and `c++` points at `/usr/bin/g++`. The checkout has
`research/e8-bit-p111-tuned/requirements.txt` installed (numpy 2.5.4, sympy
1.14.0, scipy 1.18.1). This package does not import them. `PYTHONOPTIMIZE`
was unset; the verifier was also run with `python3 -O -B`.

Baseline orientation `python3 -B scripts/research_baseline.py` returned
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY` with the complex primitive binding.
Selected κ stays `836330098538459/500000000000000000`.

## Open next questions

Does `φ`, summed over pair channels and length-four channels together, exclude
any balanced ten-call four-swap word? It matters because those two channels
are the same algebra element, so the commutator no longer gives a purely
quadratic test, but the summed channel might still be nonzero on the target
and zero on every ten-call expansion, or the reverse. The first step is to
evaluate `φ` on the ordered expansion of one fixed `5+5` label pattern at
`r = 4`, with `sum N_i = I_4`. The blocker is that each term carries a product
of noncommuting rank-one matrices, so the algebra identity alone does not
evaluate the sum.

## Credit

The coordinate-CNOT model comes from commdata2338 (PR #1414, PR #1491), with
scalar normalization from Gareth Davidson (PR #1333), the three-swap theorem
from Cinna Davis (PR #1541), the four-register residual from Aaron Wang
(PR #1705), and label saturation from Ross Richardson (Discussion #1715,
PR #1722). The augmentation collapse `(5,4,4)` and the suggestion to use
`[ab]+[ba]` are Aaron Wang's, PR #1755. The abelian three-register bound
remains
[research/bit-three-register-lower-bound](../bit-three-register-lower-bound/README.md).
eumemic (PR #288), Ali Romman (PR #468) and David Govea (PR #720) stay in that
lineage.

Prepared with substantial AI assistance in the calculation, verifier and
packaging. No coding-agent product is named. No independent human or
proof-assistant review is claimed. Apache-2.0.
