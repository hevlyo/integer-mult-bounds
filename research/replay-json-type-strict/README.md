# Type-strict JSON comparison for the #741 replay trees

**Tooling repair; no new κ.** The pinned #741 comparator
`research/complex741-parallel-replay/compare_replays.py` decides JSON leaf
equality with Python `==`. In that language `True == 1`, `False == 0` and
`1 == 1.0`. Those pairs are different JSON values. An opt-in successor keeps
the predecessor's byte, gzip-payload, timing-key and digest rules, and requires
JSON leaves to have the same type as well as the same value.

The predecessor file is left byte-identical. Historical
`CONTENT-COVERAGE.json` records, including the frontier890 batch, pin its
SHA-256 `2841bb60acfae21c0c5c4a17533dea78c34b420b7b0bb87be18411f406665781`.
`scripts/verify_pr_reconciliation.py` rejects a changed integrated file.

## Scope and evidence

Original card: `portable-replay`, assignment seed
`dda27e9d4e7fc667cfaa0e2322c8eec6`, scope key `91a9a2afec282c926282`.
Scope is **refined** to this one comparison. See [TASK.json](TASK.json).
Base commit `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Selected κ stays
`836330098538459/500000000000000000`.

The #741 package itself stores boolean admission fields, including
`research/complex-sw4-frame8/provenance/ADMISSION-DIFF.json`
(`byte_identical: true`). A work-tree mutation that rewrote such a flag as
`1` would still be accepted by the predecessor.

On the six fixtures below, the predecessor reports an empty accepted diff and
exit-equivalent success. The successor lists the changed path under `other`.

| Fixture | Predecessor | Successor |
|---|---|---|
| `{"kappa": 1}` vs `{"kappa": true}` | accepted | `/kappa` |
| `{"ok": 0}` vs `{"ok": false}` | accepted | `/ok` |
| `{"n": 1}` vs `{"n": 1.0}` | accepted | `/n` |
| nested `byte_identical` true vs 1 | accepted | `/flags/byte_identical` |
| list `[true, 2]` vs `[1, 2]` | accepted | `/rows/0` |
| admission-style `byte_identical` true vs 1 | accepted | `/byte_identical` |

Positive controls retained by the successor: identical JSON, a timing-only
`seconds` change, and gzip containers that differ only in `mtime` while the
decompressed payload matches. Negative controls: a `kappa` string change and a
changed gzip payload.

These are finite fixture checks, not a 304-file #741 replay and not a proof of
the multiplication theorem.

## Reproduce

From the repository root, Python 3.12, `PYTHONOPTIMIZE` unset:

```sh
python3 -B scripts/research_baseline.py
python3 -B research/replay-json-type-strict/verify.py
python3 -B -m unittest tests.test_complex741_parallel
python3 -B scripts/research_package.py --package research/replay-json-type-strict --check-only
python3.12 -B scripts/research_package.py --package research/replay-json-type-strict
```

Expected marker:

```text
PASS_REPLAY_JSON_TYPE_STRICT predecessor_sha256=2841bb60acfae21c0c5c4a17533dea78c34b420b7b0bb87be18411f406665781 predecessor_accepted=6 successor_rejected=6 positive=identical,timing,gzip-payload negative=kappa-string,gzip-payload no_new_kappa
```

Compare two work trees with the successor:

```sh
python3 -B research/replay-json-type-strict/compare_type_strict.py SEQ_DIR PAR_DIR
```

`make frontier1094-verify`, `make complex741-parallel-verify` and
`scripts/verify_pr_reconciliation.py` were not required for this finite
comparison audit. The last of those still needs the predecessor bytes to stay
pinned.

## Open next questions

The structured list is in [TASK.json](TASK.json).

1. Should later #741 comparisons call this successor, or should the pinned
   predecessor become type-strict after a coverage-record update? This matters
   because `tests/test_complex741_parallel.py` still imports the predecessor.
   First step: run the successor on one saved sequential tree and one saved
   parallel tree. Blocked here: no 304-file work tree is in the checkout.
2. The predecessor timing-key exemption is a separate omitted-field gap and is
   left unchanged in this package.

## Credit

The predecessor comparator is navinor's (Aaron Wang), from the #741 parallel
replay package. Boolean-versus-integer JSON distinctions are already required
elsewhere, including `scripts/verify_pr_reconciliation.py` and
`research/ledger-decision-binding`. Gzip payload comparison follows the
gzip-container reproducibility note. Apache-2.0.

Substantial AI assistance located the type-coercion gap, drafted the successor,
and wrote the fixtures and notes.

Discussion writes: no Discussion write tool is configured for this session.
Canonical Discussions were readable. No claim or finding was posted.

Nearest overlap: an earlier fork repair of the same comparator's timing-leaf
rule is a different omitted field and is not resubmitted here. Payload-binding
packages such as `research/pr626-native-payload-binding` compare decompressed
bytes, not JSON types after `json.loads`. A separate discussion question asked
whether a retained `compare_payloads.py` for the later #1094 stage could hide a
JSON type change; that object is not this #741 comparator, and
`compare_payloads.py` is not in this checkout. Overlap refresh at
2026-12-31 12:18 UTC covered 334 open PRs and 8072 discussion records.
