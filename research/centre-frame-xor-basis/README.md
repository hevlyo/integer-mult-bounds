# Centre frames with element-XOR 510

**Negative result for one helper alphabet. No new κ.** The selected frontier
is unchanged. Cold replay was not run.

The selected gauge44 local profile pays eight children of rank 8. On the
pinned seven-slot word those children are the eight `center_frames`. This
package classifies every subset of the 14 masks those frames use. The
optimistic replacement that lowers a centre rank while keeping element-XOR
510 inside that pool is empty: every such subset has size 8 and F2-rank 8.

## Task card

```text
Task ID / scope key: complex-new-helper-inventory / f3b0895a4f9f1cc62e75
Chooser seed: c20b45cab3a391cf03a852059a8b250e
Track: complex-mechanisms. Method: small completed instance and its rank bill.
Base: ef5f39403610d231a0c27e8a6b4f08c10209bcd6
Selected-record SHA256: 10b9e340fd8e354a37a0c4813c90e5de1dd42044b5f6aca4a3fc5a42b685fa32
Scope status: refined. The mass-preserving rank-cap screen of this local word
is already upstream (PR 3701, PR 3811). This package does not repeat it.
Object: the eight centre frames of the pinned word, inside their 14-mask pool.
```

## The pool

Let `E = {2, 4, 8, 16, 32, 64, 128, 256}` and let `P` be `E` together with
`{2^k + 1 : 1 ≤ k ≤ 6}`. These 14 masks are exactly the entries of the eight
pinned centre frames. Write `Σ = 510 = 2 + 4 + … + 256`.

For bit `k` from 1 through 8, the members of `P` that have bit `k` set are:

- bit 8: only `256`
- bit 7: only `128`
- bit `k` for `1 ≤ k ≤ 6`: exactly `{2^k, 2^k + 1}`

A subset has element-XOR `Σ` when each of those bits has odd parity and bit 0
has even parity. Bit 8 forces `256` in, bit 7 forces `128` in, and each lower
bit forces exactly one of its two masks. Bit 0 is the parity of the number of
odd masks `2^k + 1`. An even number of those six choices is required, so there
are `2^5 = 32` such subsets. Each has size `2 + 6 = 8`.

Each of the eight masks in such a subset has a distinct highest bit, so the
subset is an F2-basis of rank 8. No other subset of `P` has element-XOR 510.
In particular there is no subset of size below 8, and no rank below 8, with
that XOR.

The word's eight frames are the subfamily in which the three couples
`(64, 32)`, `(16, 8)` and `(4, 2)` are tied: both bits of a couple are even,
or both are odd. That is `2^3 = 8` frames, all inside the family of 32.
Replacing one mask by its translate partner changes the odd-count parity, so
the element-XOR becomes 511 and the subset leaves the family. Staying inside
the 32 while leaving the tied subfamily takes an even number of untied
couples, at least two. Those neighbours are still rank-8 bases. They are not
the eight frames stored in the word.

## What this does not say

This is not a lower bound on every conceivable centre. A frame that uses a
mask outside `P`, or that is not required to have element-XOR 510, is outside
the argument. The scalar identity that chooses these frames was not
re-derived from the constructor. No owner map, moment, or supplier was
rebuilt. The selected κ stays
`836330098538459/500000000000000000`.

Upstream PR [3701](https://github.com/CrocSwap/integer-mult-bounds/pull/3701)
and PR [3811](https://github.com/CrocSwap/integer-mult-bounds/pull/3811)
already price the selected local mass 5586 under a rank cap. The first cap
that clears the planning value `a = 1/99` there is 44. Those packages are not
in this checkout, and this note does not recompute their curve. Rank 8 is
below that cap, so a centre swap inside this family cannot reach `a = 1/99`
by rank. Ali Romman's heterogeneous-owner catalogue bound does not cover a
new frame alphabet; this alphabet is one explicit helper type, and its
lower-rank optimistic histogram is empty.

A separate question, not answered here, is whether two of these frames can
share a 7-dimensional intersection as one transition. That is the handoff in
[discussion 1166](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-18923839).
Discussion
[1516](https://github.com/CrocSwap/integer-mult-bounds/discussions/1516#discussioncomment-18913740)
records meets of centre frames on this word. This package classifies single
frames by their mask XOR. It does not factor a pair of transitions.

## Reproduce

Python 3.12, standard library only, from the repository root. Leave
`PYTHONOPTIMIZE` unset. The verifier refuses an optimized process.

```sh
python3 -B research/centre-frame-xor-basis/verify.py
python3 scripts/research_package.py --package research/centre-frame-xor-basis
```

Expected final line of the first command:

```text
PASS_CENTRE_FRAME_XOR_BASIS frames=32 tied=8 rank=8 xor=510
```

The word is the seven-slot k8 word, decompressed SHA256
`c2b294300760e1fd6eeab8c22c4d13e4633dca40e52cac8da0d68163a76e3ca8`,
the pin in `research/t16-owner-audit-seed67/SOURCES.json`. The selected
gauge44 `expected_profile` in
`research/complex-t16-rare-pattern-exchanges/data/SPEC.json` matches the
word's `local_profile`, including the eight rank-8 children.

Checked here: the bit construction, exhaustion of all 16384 subsets, equality
of the pinned frames with the tied subfamily, the profile match, and controls
that drop `256`, swap one translate, untie two couples, or introduce the mask
`7`. Not checked:
the gauge44 constructor, cold replay (`make frontier1094-verify`), owner
admission, and any moment or κ claim.

## Open next questions

Does the scalar centre identity force element-XOR 510, or can a centre frame
that uses a mask outside this 14-set have rank below 8? A lower rank would
change the eight rank-8 children. The first step is to read the constructor
that writes `center_frames` and test one outside mask against that identity.
This package does not replay that constructor.

Can one of the other 24 XOR-510 bases replace a tied centre frame without
adding a paid child? The rank would not fall. The first step is to price the
copies in the symmetric difference of one untied basis. Copy and restoration
costs are outside this classification, and rank 8 is already below the
upstream cap-44 screen for `a = 1/99`.

## Credit

The seven-slot word is the PR1018 word, content pin `c2b29430`, copied in
PR1049 by Sagar Thakrar and hashed in Josie Elliston's T16 owner audit.
The selected gauge44 profile is the one admitted with that word. The rank-cap
ceiling cited above is Nick Petalas's, from PRs 3701 and 3811. The catalogue
bound that motivates a new alphabet is Ali Romman's heterogeneous-owner
assembly. Substantial AI assistance was used for the classification, the
verifier, and the overlap check. This is not a claim of human review.
Apache-2.0.

Discussion writes were not available in this session's tools. No discussion
post was sent, and the write was not retried.
