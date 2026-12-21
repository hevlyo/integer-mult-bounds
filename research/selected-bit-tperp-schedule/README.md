# Selected 111-port targets reach t-perp in B

**Audit of one restoration/frame implication. No new κ.** On the selected
PR589 tuned word, and on the preceding PR555 word, every one of the 111
targets is already on its live t-perp after phase B. C does not touch
targets. After C, all 661 registers sit on their declared final frames, so
the checker's closing climb is unused.

The pinned interleaved lemma states: "Targets reach t⊥ in B and C does not
touch them." H1–H5 do not force that sentence. The selected word nevertheless
realizes it.

Prepared for **hevlyo** with substantial AI assistance. Apache-2.0. This is
not independent human review.

## Scope and evidence

Original card: `uniform-transfer-audit`, scope key `603f341b99f590f17a76`,
priority revision 2. Assignment seed `4cc98498deedb64fb525f2a9a708decc`.
Scope status: **refined**. The card asks for one restoration implication.
The object is the B-schedule sentence of the pinned PR543 lemma, checked on
the selected 111-port words rather than by another finite supplier replay.

The independent checker reads the two pinned words and does not import
`xcheck_p.py`. Frame rank is exact over Q. Nested climbs use the same
strict-dimension rule as the pinned checker.

On `tune/bitE8mut-p111-tuned.json.gz`:

| Quantity | Value |
| --- | --- |
| Targets on live t-perp after B | 111 / 111 |
| B target-write itineraries | 92 of rank `(2,7)`, 10 of rank `(1,7)`, 9 of rank `(7,)` |
| First t-perp arrival | last B write of that target; B indices 601–711 |
| Last-write legal frames | t-perp, and the unique full frame |
| C gates touching targets | 0 |
| After B, sources / helpers already full | 0 / 0 |
| After C, declared finals matched | 661 / 661 |
| F2 identity on 661 columns | holds |

The PR555 word has the same three itineraries and the same 111 t-perp
arrivals. The two A-section transports in PR589 do not change this schedule.

H1–H5 remain silent on the sentence. A parked target at frame 0 is nested
in t-perp, so the checker's closing-climb predicate would accept it. On this
word that path is unused: omitting target 0's last B write leaves the target
at rank 2, the closing-climb predicate still accepts, and the F2 identity
fails. Retargeting that last write to the full frame preserves F2 and is
rejected by the final-climb test. Retargeting it to a nested rank-6 frame
is rejected as a non-nested climb.

This is a finite schedule check of two pinned words. It is not an all-size
theorem, a replacement interface, or a selected-frontier change.

## Reproduce

From the repository root, Python 3.12, standard library only:

```sh
python3 -B research/selected-bit-tperp-schedule/verify.py
python3 scripts/research_package.py --package research/selected-bit-tperp-schedule --check-only
python3.12 scripts/research_package.py --package research/selected-bit-tperp-schedule
```

Expected status: `PASS_SELECTED_BIT_TPERP_SCHEDULE`. The receipt must equal
[EXPECTED.json](EXPECTED.json). Checks raise, so `python3 -O` remains active.
Source pins are in [SOURCES.json](SOURCES.json).

Not run: `make frontier1094-verify`, native C++ replay, and any Lean build.

Discussion writes are not available in this session. The configured GitHub
interface has no discussion-write tool. No discussion post was sent, and the
write was not retried.

## Open next questions

1. **Question.** Does the same B-schedule sentence hold on the historical
   R420 / R480 120-port words, whose checkers use the same closing-climb
   rule?
   **Why it matters.** Those words are ancestors of the selected bit
   supplier. A parked target there would show that the selected 111-port
   schedule is a later repair, not an inherited identity.
   **First step.** Replay frames on the pinned R420 word and record each
   target's frame after B.
   **Blocked by.** This package loads only the two 111-port words.

2. **Question.** Can a frame-only mutation of the selected word keep F2 and
   H1–H5, leave one target strictly inside t-perp after B, and still pass
   the closing-climb test?
   **Why it matters.** That would exhibit the checker gap on the selected
   catalogue, not only on a deleted write.
   **First step.** Lower the three operand frames of one last B write so a
   nested rank-6 frame becomes legal, without changing XOR sources.
   **Blocked by.** At each last write on the published word, the only legal
   frames are t-perp and the full frame.

## Credit

The lemma sentence is eumemic's, from PR #543, pinned at
`research/e8-bit-r420/README.md`. The closing-climb test is the punctured
checker of `research/e8-bit-p111-tuned/code/xcheck_p.py`. The selected word
is DreamingOfClouds' PR589 tune of the PR555 111-port word. A fork note,
hevlyo pull request 54, showed that H1–H5 do not put targets on t-perp and
left this shipped-word schedule open. This package answers that question
and does not repeat the small-witness climb census. That fork note is not
an upstream merge.

Substantial AI assistance drafted the census, the independent checker, and
these notes.
