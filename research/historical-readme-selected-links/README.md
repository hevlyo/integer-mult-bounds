# Historical README selected-record links

Navigation repair only. No new κ, supplier, or selected-frontier change.

## Scope and evidence

Original card: `scope-navigation`. Scope status: **refined**. Chooser seed
`a5ee5d088ee22e851e84855c5b5be47e`, track `consolidation`, scope key
`fff26335d457e528d9c4`, priority revision 2. Base commit
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.

The live README opening still names `#1094` and links
[`certificates/selected-result.json`](../../certificates/selected-result.json).
Three later historical sections still called that live file their selected or
current record, while stating older kappa values:

| Section | Stated κ | Frozen certificate |
|---|---|---|
| Coordinated frames and completed entrance banks | `330942774629799/500000000000000000` | `research/coordinated-frames-and-entrance-banks/certificate.json` |
| Recycled bit registers and shared cores | `472154791/1000000000000` | `research/recycled-bit-integration/certificate.json` |
| Paired-cube and shared-core construction | `4609169/10000000000` | `certificates/paired-cube-network.json` |

Each of those frozen certificates already stores the section's stated kappa.
No file in `certificates/checkpoints/` stores these three decimals, so the
replacement target is the section's own certificate. The live opening still
links the selected record. Historical kappa prose, reviews and exact-certificate
links are unchanged.

The checker prints `PASS_HISTORICAL_README_SELECTED_LINKS`. It requires the
live opening to keep the selected-record link, requires each historical
section to link its frozen certificate, and requires that certificate's
top-level `kappa` to equal the stated fraction. Controls reject the original
README, a restored paired-cube `Current result record` link, a round-eight
link retargeted to the live selected record, a missing live selected-record
link, a mutated paired-cube certificate kappa, and a replaced recycled-bit
certificate kappa.

Discussion writes are not in the configured tool list. No discussion post was
sent, and the write was not retried.

`make frontier1094-verify` was not run. Historical construction replays were
not run. This is not a multiplication theorem.

## Reproduce

```sh
python3 -B scripts/research_baseline.py
python3 scripts/research_package.py --package research/historical-readme-selected-links --check-only
python3 scripts/research_package.py --package research/historical-readme-selected-links
```

## Open next questions

The coordinated-frames and paired-cube blocks in
`docs/research/current-status.md` still link the live selected record. Those
decimals match the same frozen certificates used here. A separate status-page
repair can retarget those two links without changing this README family.

Open fork drafts already cover later `current-status.md` headings and
checkpoint links, and the CI-layout route. Those remain separate from this
README repair.

## Credit

Prepared by Riquelme Pereira. The historical constructions remain Dugongue's
`#186`, the recycled-bit composition of `#147`/`#150`/`#146`/`#148`, and
icekylinx's paired-cube `#144`. Open fork drafts `#44`, `#52` and `#72`
recorded these leftover README links while repairing other navigation paths.
Substantial AI assistance drafted the repair, verifier and notes. New work is
Apache-2.0.
