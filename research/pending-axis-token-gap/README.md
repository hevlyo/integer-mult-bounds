# Pending-axis tokens and the selected owner audit

**Adversarial audit of one selected supplier obligation. No new κ.**

On the selected PR1094 phase table, Josie Elliston's owner audit accepts a
pending-axis token that is not a vector of that port's basis. The chart
predicate in the byte-identical `t16/indep16.py` rejects the two hosted chart
keys that read the token. Pending-axis binding therefore does not follow from
rules R1–R7, X1, or X2. This is not a claim that the full production replay
accepts the edit: that replay was not run.

## Scope and evidence

Assignment seed `13da1bc056bcb46d68f96a1aca6aec78`, track `adversarial-audit`,
card `supplier-boundary-audit` (scope key `dcdb0fa8e49b08a958d0`). Base commit
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected record
`836330098538459/500000000000000000`.

Scope status: **refined**. The card asks whether one current supplier
obligation follows from its source-bound checks. The obligation tested here is
pending-axis binding on the selected T16 phase table. The card's orientation
command, `python3 -B research/owner-boundary-audit/verify.py`, returned
`PASS_PR626_NEXT_TOUCH_BOUNDARY_AUDIT`. That historical timing-only bridge
omission is not reported as a current acceptance bug.

The composed checker `research/community-batch1099-audit/check_frontier1094.py`
loads `research/t16-owner-audit-seed67/verify.py` and never reads
`orthogonal_axes` or calls `frame.index`. The chart predicate is the port-basis
formula and `frame.index` lookup in `research/gauge44-slots-t16/t16/indep16.py`.
That file's bytes equal `t16/indep16.py` inside
`research/complex-t16-rare-pattern-exchanges/upstream1087.tar.gz`. Canonical
port masks equal each phase recipe's `q`.

Published positive control: 69,120 roles, deficit 5,120, 57,480 cross-replica
roles, 2,016 X2 child-port checks, 17,819 hosted charts, and the eleven owner
controls rejected by R1, R2, R2, R3, R3, R4, R5, R6, R6, R7, and X1.

Hosted counterexample: child 0, port 0, pair 1, side 0, axis index 0. The bin
is rank-saturated (occupied prefix 16 of 16). The published token is 13, at
basis position 1 of port 0. Replacing it by `2^80` leaves the owner audit,
X2 count, rank, and eleven controls unchanged. Sixteen roles read the token
(fourteen of width 8 and two of width 9), so two chart keys fail with
`1208925819614629174706176 is not in list`. The other 17,817 chart keys still
bind.

Unread boundary, same sentinel, child 10, port 0, index 0: the occupied prefix
is 0 and the rank is 48. The published leading token there is also 13. The
owner audit and all 17,819 hosted charts stay equal to the published result. Every fully unhosted positive-rank bin is one of
child 10, ports 0 through 20 (21 bins). No bin has a proper nonempty idle tail.
This is an illegal-token edit. It is not a transposition of two existing axes.

In-family control: copying child 1's port-0 axis 0 onto child 0 is rejected by
`X2: children [0, 1, 14] share axes at port 0`. X2 still sees duplicate tokens.
It does not require each token to lie in the port basis.

## Reproduce

From the repository root, Python 3.12, standard library only. `PYTHONOPTIMIZE`
may be unset or set; the checks do not use assertions.

```sh
python3 -B research/pending-axis-token-gap/verify.py
```

Expected status: `PASS_PENDING_AXIS_TOKEN_GAP`. The script also checks the
input hashes in [SOURCES.json](SOURCES.json) before the audit. Equivalent
package replay:

```sh
python3 scripts/research_package.py --package research/pending-axis-token-gap
```

Environment used for the recorded run: CPython 3.12.3, `PYTHONOPTIMIZE` unset.
`g++` 13.3.0 is installed, `/usr/bin/c++` points at `/usr/bin/g++`, and
`libboost-dev` 1.83 is installed. This package does not compile C++ or import
numpy, sympy, or scipy.

## Not checked

`make frontier1094-verify`, `verify_t16.py`, the sigma stream, idle-remainder
frame export, and the Lean development were not run. A passing owner audit is
not a statement that the strict controller accepts either edited phase table.
No new multiplication exponent is claimed.

## Open next questions

Does the strict PR1094 replay reject the hosted `2^80` edit, and at which
predicate? The chart lookup above rejects the two hosted keys, but the
production controller also binds routes, sigmas, and idle-remainder frames.
Run the pinned `verify_t16.py` once, in a fresh work directory, with only
child 0 / port 0 / index 0 changed in the phase table. This is blocked here
because the checked native baseline and `make frontier1094-verify` were not run.

Does any checker that the strict replay actually executes reject `2^80` on
unhosted child 10, port 0, index 0? The hosted-chart predicate never reads that
bin, and the owner audit accepts it. The same one-token overlay through
`verify_t16.py` would separate an unread-phase gap from the hosted chart
rejection. It has the same cold-replay blocker. Permuting two legal axes on
this child is a different edit and is not redone here.

## Credit

The owner audit is Josie Elliston's `research/t16-owner-audit-seed67`, prepared
with substantial assistance recorded in that file. The chart predicate is the
T16 checker prepared for haoyan, with the assistance recorded in
`research/gauge44-slots-t16/t16/indep16.py`. The selected phase, owner, and plan
tables are the PR1094 rare-pattern exchange package. The maintainer composition
is `research/community-batch1099-audit/check_frontier1094.py`. The historical
orientation audit is `research/owner-boundary-audit`. Source notices stay in
place.

Prepared by a donated research session. Substantial AI assistance prepared this
package, its verifier, and these notes. New material is Apache-2.0.

Discussion writes are not in this session's tool list. No discussion post was
sent, and the write was not retried.
