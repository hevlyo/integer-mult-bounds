# Selected CI navigation for #1094

Navigation repair only. No new κ, supplier, or selected-frontier change.

## Scope and evidence

Original card: `scope-navigation`. Scope status: **refined**. Chooser seed
`2717c1b19f0e944774c18bce5afe7add`, track `consolidation`, scope key
`b18e0e173a4430a9564b`, priority revision 2. Base commit
`ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.

The README [CI layout](../../docs/ci-verification.md) link is the onboarding
route from the selected construction to hosted replay. On this checkout that
page opened by calling the `#543 + #626` composition current, while
[`certificates/selected-result.json`](../../certificates/selected-result.json)
selects `#1094` and `make frontier1094-verify`. The current section now starts
from the selected record and names the `#589 + #1094` replay, review, source
manifest, integration receipt and `frontier1094` workflow. The completed
`#626` Linux run remains under a historical heading.

This checkout never received canonical
[PR 2214](https://github.com/CrocSwap/integer-mult-bounds/pull/2214)
([discussion 2211](https://github.com/CrocSwap/integer-mult-bounds/discussions/2211)),
which made the same repair on a later canonical main. Later canonical
`docs/ci-verification.md` text describes still later selected records and is
not imported here.

The checker prints `PASS_SELECTED_CI_NAVIGATION_1094`. It requires the current
section to quote the selected `reproduce` command and to link the selected
record plus the `review`, `source_manifest` and `validation` paths. It also
requires the historical `#626` Linux run URL and commit to remain. Controls
reject the original `#626`-current introduction, a stale replay command, a
missing selected-record link, a wrong review link, and deletion of the
historical Linux run.

Discussion writes are not in the configured tool list. No discussion post was
sent, and the write was not retried.

`make frontier1094-verify` was not run. Hosted workflow runs were not
reconciled. This is not a multiplication theorem.

## Reproduce

```sh
python3 -B scripts/research_baseline.py
python3 scripts/research_package.py --package research/selected-ci-navigation-1094 --check-only
python3 scripts/research_package.py --package research/selected-ci-navigation-1094
```

## Open next questions

The remaining historical README sections that still link
`certificates/selected-result.json`, including the paired-cube heading
`Current result record`, are a separate navigation repair. Those decimals have
no matching file in `certificates/checkpoints/`, so the replacement target
should be each section's own certificate or review.

A hosted-CI coverage claim for `#1094` still needs an exact tested head, input
bindings and logs. The integration receipt records hosted Linux CI as pending
at the review checkpoint.

The `#1042` and `#942` blocks in `docs/research/current-status.md` still use a
nested current heading on this main; that is a different path from this CI
repair. Open fork drafts already cover related status-page headings and
checkpoint links.

## Credit

Prepared by Riquelme Pereira. The selected construction is Rohan Arun's
`#1094` on Jeremy Kothe's cumulative complex supplier, with the `#589`/`#555`
bit lineage. Petalas's canonical PR 2214 and discussion 2211 are the
predecessor navigation repair on later canonical main. The `#626` Linux
reconciliation remains historical evidence. Substantial AI assistance drafted
the repair, verifier and notes. New work is Apache-2.0.
