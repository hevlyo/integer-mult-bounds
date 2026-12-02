# One-sided rank-6 trims of the P112 root-star family meet at most 1120 frames

This note answers the frame-coverage question left after the exact root-star
support theorem. It is a finite census plus the inherited frame-substitution
lemma. It is not a decoder construction and it does not change kappa.

## 1. Object

Use the masked E-graph model on P112: the 120 E8 root lines with the eight
coordinate-frame lines removed, even pairs exact and odd pairs unpaid. A
root-star support is `C(alpha)`, the live lines not orthogonal to a root line
`alpha`, or its self-trim `N(alpha)`. The 7,616 ordered pairs of these supports
whose F2 label-pairing rank is 7 are the atoms. Their exact-support assembly
cost is 64, and every inclusion-minimal extra deletion that lowers the pairing
rank removes at least 20 support lines. Those facts are cited from the
predecessor papers named in the README. This package recomputes the atoms, the
codes and the frames; it does not import predecessor code.

Fix an atom with left support `L` and right support `R`, and let `M` be the
F2 pairing matrix on `L x R`. Its column space, written as bit masks on the
120 line indices, is 7-dimensional and therefore contains 127 nonzero words.
Deleting the lines in a nonzero word `v` is the one-sided trim studied here.
The right support stays fixed.

## 2. Rank and frames after a codeword trim

Masking the bits of `v` out of a column basis of `M` is the pairing rank of
the trimmed left support against `R`. The census evaluates that rank for every
nonzero word of every atom:

- there are 7,616 atoms and 967,232 words;
- every trimmed rank is exactly 6.

A frame is an 8-clique of the even graph. The same run finds 1,260 frames in
P112, with each live line in 90 frames. Every support that occurs in a rank-7
atom meets each frame in either 0 or 4 lines. A one-sided trim keeps a frame
when the right support still meets it and at least one of those four left-hand
lines remains. Across the 967,232 trims the number of surviving frames is at
most 1120, and 21,504 trims meet exactly 1120 frames.

The published 20-line witness on tags 47 and 65 is one of these words. It
meets 1,030 of that atom's 1,080 frames. Deleting any 19 of its lines restores
rank 7. Deleting the four lines in which the left support meets the published
frame `(2,3,16,17,46,47,52,53)` keeps rank 7 and drops the frame count from
1,080 to 1,077.

## 3. Why every one-sided rank-6 trim, not only a codeword, is covered

The columns that remain after a left deletion are linearly dependent if and
only if some nonzero word of the column space is supported inside the deleted
set. Thus every deletion that lowers the rank contains some codeword `v`.
Deleting still more lines can only destroy frames, so the trimmed atom meets
at most as many frames as the trim by `v`. Every codeword trim meets at most
1120 frames and has rank 6, so every one-sided deletion that leaves rank
exactly 6 meets at most 1120 frames.

## 4. The covering bound

Restricting the masked identity to one frame produces an `8 x 8` invertible
block. Each term contributes a rank-at-most-one block and contributes nothing
unless both of its supports meet the frame, so at least eight terms meet every
frame. If every paid term is a one-sided rank-6 trim of one of these atoms,
then each term has pairing cost `beta = 6` and meets `h <= 1120` frames, hence
`beta / h >= 6/1120`. Writing `h_k` for the number of frames term `k` meets,

```text
cst = sum_k beta_k >= (6/1120) * sum_k h_k >= (6/1120) * 8 * 1260 = 54.
```

The ratio `6/1120` is attained by 21,504 explicit trims, so this substitution
argument cannot replace 54 by any larger constant. In particular it does not
restore the exact-support floor 64. The gap is `64 - 54 = 10`.

## 5. What is not claimed

- No coefficients are given, so these supports are not shown to satisfy the
  masked identity, and no decoder of cost 54 or of any cost below 64 is
  constructed.
- A trim that leaves rank 5 or less can contain a codeword and therefore still
  meets at most 1120 frames, but its ratio `beta / h` may be smaller than
  `6/1120`. Those trims are outside the bound.
- Deletions that remove lines from both supports at once are outside the
  census. Containing a one-sided codeword is not necessary for a two-sided
  rank drop, so the 1120-frame ceiling is not claimed for split cuts.
- Frame substitution does not charge restoration, hosting, source access,
  frame changes or the recursive moment. Because 54 is below 64, those charges
  can still consume the slack.
- The selected construction, its cold replay and the eight-term all-pairs
  theorem are unchanged.

Prepared by hevlyo with substantial AI assistance. Apache-2.0.
