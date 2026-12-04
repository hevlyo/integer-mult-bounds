# superseded-checkpoint-links

**Navigation repair; no new κ.** Six superseded blocks in
[current status](../../docs/research/current-status.md) stated a historical
decimal and linked the live selected record. Each now links the frozen
checkpoint whose decimal is the κ in that block.

## Scope and evidence

Original card: `scope-navigation` (scope key `b18e0e173a4430a9564b`), chooser
seed `e44c15c33a0c7b497cf14f67bdcf1029`, track `consolidation`, priority
revision 2. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`. Scope status:
**refined**. The card allows one historical-current ambiguity. This package
repairs one family of six blocks whose stated decimals already equal frozen
checkpoint files. It does not retitle the nearer #1042 and #942 blocks, does
not survey every historical page, and does not edit frozen scientific packages.

| Block | Stated decimal | Checkpoint |
|---|---|---|
| Superseded through #890 | 0.001661957774647029 | `certificates/checkpoints/frontier890.json` |
| Superseded through #799 | 0.001661634653669567 | `certificates/checkpoints/frontier799.json` |
| Superseded through #626 | 0.001635527380375392 | `certificates/checkpoints/k492626.json` |
| Superseded through #617 | 0.001635183729255778 | `certificates/checkpoints/cold617.json` |
| Superseded through #599 | 0.0016127213726553 | `certificates/checkpoints/hyperplane596.json` |
| Snapshot through #588 | 0.001602278921983212 | `certificates/checkpoints/family588.json` |

The #599 block states Jeremy Kothe's #596 saving, and its replay command is
already `make frontier596-verify`. The matching frozen file is
`hyperplane596.json`. The #626 block keeps `make frontier626-verify`; the
frozen file on this checkout is `k492626.json`. In each checkpoint,
`Fraction(kappa)` equals `Decimal(decimal)`. The live opening still states
**0.001672660197076918** and still links `certificates/selected-result.json`.
The #799 block keeps its existing #741 checkpoint citation, and the #588 block
keeps its existing #535/#510 citation. Those incidental decimals differ from
the block's stated κ.

The selected frontier is unchanged. This is not a supplier, a paid-profile
change, or a multiplication theorem.

Source commits, Git blobs and SHA256 pins are in [SOURCES.json](SOURCES.json).
The selected record and catalogue are historical provenance. The six checkpoint
files are live inputs and must match their pins. Full Git history is needed to
resolve provenance.

Overlap search refreshed at 2026-12-04T12:10:27Z, complete for 326 open PRs
and 8063 discussion records. Earlier navigation threads and receipt packages
exist. Two local packages already read `k492626.json` as the frozen #626
record rather than the moving selected pointer:
[complex-ck-target-forest](../complex-ck-target-forest/README.md) and
[outer-bernstein-certificate](../outer-bernstein-certificate/README.md).
Those packages bind the #626 witness for their own arithmetic. This package
adds the status-page link. Closed work is covered only through local
notes and the ledger. An empty search would not be a novelty certificate.

## Reproduce

From the repository root, with Python 3.12 and `PYTHONOPTIMIZE` unset:

```sh
python3 -B scripts/research_baseline.py
python3 scripts/research_package.py --package research/superseded-checkpoint-links --check-only
python3 scripts/research_package.py --package research/superseded-checkpoint-links
```

The baseline command is orientation only. It printed
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY` on this checkout. The package command
prints `PASS_SUPERSEDED_CHECKPOINT_LINKS`.

Environment used for the local run: Python 3.12.3; `c++` alternative
`/usr/bin/g++`; g++ `4:13.2.0-7ubuntu1`; libboost-dev `1.83.0.1ubuntu2`;
`research/e8-bit-p111-tuned/requirements.txt` already satisfied (numpy 2.5.4,
sympy 1.14.0, scipy 1.18.1). This verifier uses the standard library only.
`make frontier1094-verify` was not run. No proof obligation of the selected
construction was rechecked.

Discussion writes are not in the configured tool list. No discussion post was
sent, and the write was not retried.

## Open next questions

The historical blocks through #1042 and #942 still use a nested heading
"Current reviewed status" and still link `certificates/selected-result.json`.
Their stated decimals are 0.001672188119205421 and 0.001661960547713947, which
equal `frontier1042.json` and `frontier942.json`. Repairing those two links
matters because they are the first historical blocks after the live status.
The first step is the same decimal-and-link check used here. Nothing
mathematical blocks it. A separate local draft may already edit those lines;
review that draft before writing a second copy.

The coordinated-frames block (κ = 0.000661885549259598) and the paired-cube
block (κ = 0.0004609169) still link the live selected record. No file in
`certificates/checkpoints/` stores either decimal, so the repair above cannot
be copied onto them until a maintainer names the historical record those
sentences should open.

## Credit

Prepared by Riquelme Soares. The checkpoint files, status prose and selected
record remain the maintainers' and the cited constructors' work; this package
only retargets six links and checks them. Substantial AI assistance drafted
the link edit, the verifier and these notes. New work is Apache-2.0.
