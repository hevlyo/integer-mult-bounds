# Slack-3 three-bin cycles on the selected owner map

**Negative result. No new κ.** On the selected PR1094 owner map, every directed
three-role cycle on three distinct occupied bins that touches a slack-3 bin,
avoids every slack-7 bin, and strictly majorizes the slack triple is illegal
for the selected source-event windows. The complex primitive still binds. The
selected record is unchanged.

Selector nonce `238d1b1d7fcb6bd62bf8214d5cd2cf67`, track
`incumbent-optimization`, card `selected-packing` (scope key
`2eb6f6918b10e182033b`), priority revision 2. Base
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope is **refined** to this one
residual. The baseline binding check returned
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY`.

## Cycle and sign

A directed cycle of roles A, B, C in three distinct occupied bins sends A into
B's bin, B into C's bin, and C into A's bin. The slack update is

```text
slack' = slack + departing width - arriving width
```

and every new slack must be nonnegative. The test keeps total width inside
capacity. It does not rebuild charts.

The selected idle slacks on occupied bins are only `{0,1,3,7}`. There are 754
slack-3 roles, in classes `(3,4)` and `(3,9)`. Those roles occupy 377 bins, and
each such bin holds one width-4 helper and one width-9 helper. This census
anchors at those two classes and drops any second or third class with slack 7.
That leaves 10 remaining classes and `2 * 10 * 10 = 200` anchored patterns:

| sign | patterns |
|---|---:|
| uniformly improving | 7 |
| uniformly worsening | 6 |
| histogram-neutral | 26 |
| capacity-infeasible | 161 |
| not majorization-ordered | 0 |

For an equal-sum triple, strict majorization is the usual strict partial-sum
order. For every real `0<a<1`, `t -> t^(1-a)` is strictly concave, so a
strictly majorizing new triple has a strictly smaller idle power sum.

Every one of the seven improving patterns uses the unique `(1,7)` class. That
class contains one role: stage 1, replica 15, helper 226, bin `(11,8,103)`,
time 71. No `(3,9)` pattern is uniformly improving in this domain.

## Constant block and census

Every occupied slack-3 window ends at or before time 15. Time 71 is therefore
outside all 377 slack-3 windows. Five of the seven improving patterns require
the unique `(1,7)` role to land in a slack-3 bin, so those five patterns are
empty independently of the other two roles. The remaining improving pattern
with positive capacity is

```text
(3,4) -> (1,7) -> (0,7) -> (3,4)
```

and its three-window join is empty. The last improving pattern,
`(3,4),(1,7),(1,7)`, has capacity 0 because the `(1,7)` class has one role.

The complete capacity-feasible census is:

| classes `(slack, width)` | capacity | window-legal |
|---|---:|---:|
| `(3,4), (0,4), (1,7)` | 2,039,193 | 0 |
| `(3,4), (1,4), (1,7)` | 857,675 | 0 |
| `(3,4), (0,8), (1,7)` | 6,622,759 | 0 |
| `(3,4), (3,4), (1,7)` | 141,752 | 0 |
| `(3,4), (1,7), (0,7)` | 1,628,263 | 0 |
| `(3,4), (1,7), (3,4)` | 141,752 | 0 |
| `(3,4), (1,7), (1,7)` | 0 | 0 |
| total | 11,431,394 | 0 |

Same-call cycles inside this improving domain: 0. The identity check accepts
all 69,120 selected roles inside their own windows.

## Controls

A repair control opens the three landing windows of one
`(3,4),(1,7),(0,7)` triple and then finds at least one window hit, so an empty
real count is not a blind counter. A mutation control deletes the unique
`(1,7)` time from its own window and is rejected. Sign controls accept the
rank-4 improvement `(3,0,1)->(0,0,4)` and reject the reverse, an incomparable
triple, and a negative slack. No repaired map is part of the mathematical
claim.

## What this does not show

Active-pair exclusion, per-call family uniqueness, chart reconstruction,
controller emission, native replay, invoice, moment repricing and the outer
assembly were not run. The window lists were not regenerated from the parent
execution schedule; the census uses the committed `PLAN.json` lists. Windows
already reject every candidate, so those later checks cannot create a legal
cycle inside this domain. Cycles that never touch a slack-3 bin, cycles that
touch a slack-7 bin, cycles on fewer than three bins, and sequential moves
are outside the count. Later canonical packing witnesses start from improved
maps that already contain slack 2; they are a different object. No supplier
adoption or selected-frontier change is claimed.

Discussion writes are not available in this session's configured tools, so no
claim was posted.

## Reproduce

Python 3.12, standard library, from the repository root. `PYTHONOPTIMIZE` was
unset for the first command. The C++ toolchain was aligned for the session and
is not used by this census.

```sh
python3 -B research/selected-slack3-cycle-obstruction/verify.py
python3 -I -O -B research/selected-slack3-cycle-obstruction/verify.py
python3 -B scripts/research_package.py --package research/selected-slack3-cycle-obstruction
```

Expected primary status:

```text
PASS_SELECTED_SLACK3_CYCLE_OBSTRUCTION improving_patterns=7 capacity=11431394 window=0 same_call=0 pivot_time=71 slack3_window_max=15 synthetic_window_hits=3724 roles=69120 no_new_kappa
```

## Open next questions

Does any directed three-bin cycle that uses only slack-0 and slack-1 bins
strictly improve the selected idle histogram and land inside the committed
source-event windows? A yes answer would be an idle-histogram witness on the
binding complex side. The smallest next join classifies those class patterns
and starts from the smallest products. The blocker is the large slack-0
classes, together with three-component transitions that are not
majorization-ordered.

## Credit

The owner map is Rohan Arun's PR1094, retaining Jeremy Kothe's packing lineage
and Hao Yan's window geometry. Two-role swaps on this map were exhausted by
Aaron Wang / navinor in PR1790. Same-call three-role cycles were exhausted in
PR1873. The rank-8 slack-7 slice is PR2145. The later slack-7-touching census
is the open fork draft [PR 7](https://github.com/hevlyo/integer-mult-bounds/pull/7).
Josie Elliston's PR1091 owner audit remains the geometry predecessor and was
not rerun. Later T16 cycle improvements on successor maps, including PR3354
and PR3367, are credited as different objects and were not replayed here.
Apache-2.0.

Prepared with substantial AI assistance for the census design, exact checks,
implementation and write-up. No independent human review or formal-kernel
verification is claimed.
