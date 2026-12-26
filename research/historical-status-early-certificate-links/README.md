# Historical status early certificate links

Navigation repair only. No new κ, supplier, or selected-frontier change.

## Scope and evidence

Original card: `scope-navigation`. Scope status: **refined**. Chooser seed
`6a5e48ff30be35524dacdb98aa9aa410`, track `consolidation`, scope key
`b18e0e173a4430a9564b`, priority revision 2. Base commit
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.

The live opening of [`docs/research/current-status.md`](../../docs/research/current-status.md)
still states the `#1094` decimal and still links
[`certificates/selected-result.json`](../../certificates/selected-result.json).
Two earlier historical blocks stated older kappa values and still called that
live file their selected record:

| Block | Stated κ | Frozen certificate |
|---|---|---|
| Coordinated frames and completed entrance banks | `330942774629799/500000000000000000` | `research/coordinated-frames-and-entrance-banks/certificate.json` |
| Paired-cube construction | `4609169/10000000000` | `certificates/paired-cube-network.json` |

Each of those frozen certificates already stores the block's stated kappa.
No file in `certificates/checkpoints/` stores either decimal, so the
replacement target is the block's own certificate. Historical kappa prose,
reviews and construction links are unchanged. Later historical blocks that
still link the live selected record are outside this patch.

The checker prints `PASS_HISTORICAL_STATUS_EARLY_CERTIFICATE_LINKS`. It
requires the live opening to keep the selected-record link, requires each
named historical block to link its frozen certificate, and requires that
certificate's top-level `kappa` to equal the stated fraction. Controls reject
the original status page, a restored coordinated-frames selected-record link,
a restored paired-cube selected-result-record link, a round-eight link
retargeted to the live selected record, a missing live selected-record link,
a mutated paired-cube certificate kappa, and a replaced round-eight
certificate kappa.

Discussion writes are not in the configured tool list. No discussion post was
sent, and the write was not retried.

`make frontier1094-verify` was not run. Historical construction replays were
not run. This is not a multiplication theorem.

## Reproduce

```sh
python3 -B scripts/research_baseline.py
python3 scripts/research_package.py --package research/historical-status-early-certificate-links --check-only
python3 scripts/research_package.py --package research/historical-status-early-certificate-links
```

## Open next questions

Later historical blocks in `docs/research/current-status.md` still link the
live selected record, including `#1042`, `#942` and the superseded `#890`
through `#588` snapshots. Open fork drafts already propose those later
checkpoint-link repairs. A remaining independent question is whether any
other onboarding page still labels one of these two early certificates as
the live selected record.

The recycled-bit decimal `0.000472154791` is mentioned in the coordinated-frames
block without a selected-record link; that mention is outside this patch.

## Credit

Prepared by Riquelme Pereira. The historical constructions remain Dugongue's
`#186` and icekylinx's paired-cube `#144`. Open fork draft
[PR 73](https://github.com/hevlyo/integer-mult-bounds/pull/73) recorded these
leftover status-page links while repairing the matching README family. Open
fork drafts `#44` and `#52` cover later status-page headings and checkpoint
links. Substantial AI assistance drafted the repair, verifier and notes. New
work is Apache-2.0.
