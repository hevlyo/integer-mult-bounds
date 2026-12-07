# Arbitrary real normals do not lower the eight-term cost at 25 punctures

**Scoped negative result. No new κ.** On every puncture of 25 of the 120 E8
root lines, every exact eight-term decoder with real normals has label-pairing
copy cost at least **56**. The bound is attained by a frame-pair decoder with
nine extra lines removed. The exceptional root that first drops a support to
label span 7 has self-pairing rank 6, not the dimension lower bound 5, and
using it forces the other seven terms into a hyperplane whose cheapest exact
completion costs 67 altogether.

Cinna Davis, PR
[#2237](https://github.com/CrocSwap/integer-mult-bounds/pull/2237), head
`bc63155a531d814dd8fa98993d84dc287756ad47`, package
`research/p25-root-pair-bound-seed632639`, proved the weaker root-normal
inequality **cost ≥ 54** and priced the unattained pattern (5, 7⁷). That
screen left non-root normals open. This note closes that question: non-root
normals do not produce a cheaper exact eight-term bill. The rank-5 term in
that screen does not occur.

The selected conditional κ is unchanged. Frames and restoration are not given
a new schedule. Both are charged zero in the screen below, and the copy sum
already stays at the p≤24 floor.

## Exact statement

The model is the frame-pair B14 decoder: 120 root lines, label bit
(⟨rᵢ, rⱼ⟩ + 1) mod 2, and an exact eight-term decoder D = RA, T = RB with
ABᵀ = 2I. Term k costs the F₂ rank of the pairing between the live lines not
orthogonal to column k of A and those not orthogonal to column k of B.
[PROOF.md](PROOF.md) gives the argument. The finite census and the attaining
witness are checked by `verify.py`.

One cited premise is inherited from the frame-pair proof and is not
recomputed: every hyperplane flat of the E8 arrangement is Weyl-conjugate to
one of the eight fundamental-weight types. The checker recomputes π₇ for those
eight types. Only the root type equals 25; the other seven are at least 42.

Under the P1 weights used for that budget, v = 95 and cost ≥ 56 give

```text
8v − 9·cst ≤ 256,
```

while the incumbent P112 weight is 320 and the attained 16-puncture weight is
328. The ratio 56/95 is strictly worse than 64/112 and than 7/13. The selected
moment equation was not solved again.

## Reproduce

From the repository root, Python 3.12, standard library only. Assertions are
not used, so the same checks run under `-O`.

```sh
python3 -B research/p25-arbitrary-normal-floor/verify.py
python3 -O -B research/p25-arbitrary-normal-floor/verify.py
```

The expected final line is

```text
PASS_P25_ARBITRARY_NORMAL_FLOOR punctures=63 root_orbit=120 self_rank=6 complement_branch>=67 attained=56 deficit_weight=256 controls=3 no_new_kappa
```

Registered replay:

```sh
python3 scripts/research_package.py --package research/p25-arbitrary-normal-floor --check-only
python3.12 scripts/research_package.py --package research/p25-arbitrary-normal-floor
```

This run used Python 3.12.3. `g++` is 13.3.0 and the `c++` alternative points
at `/usr/bin/g++`. `libboost-dev` is 1.83.0. `PYTHONOPTIMIZE` was unset.
NumPy 2.5.4, SymPy 1.14.0, and SciPy 1.18.1 are installed for the repository
toolchain; this package does not import them.

## What was not run

`make frontier1094-verify` was not run. PR #2237's ceiling engine was not
rerun; its published rank-5 screen is cited only as an infeasible upper
comparison. No Lean proof was run. Discussion writes are not available in
this session's tool list, so no claim was posted and the post was not retried.
The handoff this note answers is
[Discussion #1167, comment 18937692](https://github.com/CrocSwap/integer-mult-bounds/discussions/1167#discussioncomment-18937692).

## Open next questions

Can an exact eight-term decoder on some puncture of size 26 through 42,
including one minimum D7 violator, force a legal term of cost at most 6 whose
complement does not repay it? The p=25 repayment uses that only one root
direction drops to span 7 and that its orthogonal hyperplane still costs at
least 7+6·9. A D7 violator has 42 lines, large enough to contain a frame, so
the attainment argument used here can fail. The first step is to compute the
self-pairing rank of one D7 normal after removing its minimum 42-line violator,
and the minimum pair rank of two normals in its orthogonal. The blocker is
that this complement is a smaller flat: the 1080-direction D7 orbit replaces
the 63-mask root orbit, and a frame inside the violator may finally drop a
term below 7.

Do masked identities or nine or more terms at this same 25-line size beat copy
cost 56? PR #2237 named masked and overcomplete decoders as the other open
half, and this note does not enter that class. The first step is one explicit
masked identity on a fixed 25-line support, with the odd entries free and the
even entries exact, and a complete support-rank vector before any network is
built. No source-aligned frame, hosting, precision, or restoration invoice for
that family is identified here.

## Credit

The p≤24 eight-term floor is DreamingOfClouds, PR717, and the frame-pair
package (PR968 and its complex extension). The p=25 root-normal inequality and
the explicit request for a non-root normal are Cinna Davis, PR #2237. The
selected record is unchanged.

Prepared with substantial AI assistance in the proof, the checker, and these
notes. No coding-agent product is named. No independent human review or
proof-assistant verification is claimed. Apache-2.0.
