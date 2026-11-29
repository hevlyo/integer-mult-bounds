# Selected PR589 bit linear-diagnostic gap

**Independent exact check of one selected price. No new kappa.**

The selected assembly cites the unchanged PR589 nine-stage bit supplier.
For that profile the pre-surcharge diagnostic sits strictly above the published
charged endpoint, by one locked unit at denominator \(10^{18}\):

\[
\frac{5130210833478}{10^{18}} < \frac{D}{E} - a < \frac{5130210833479}{10^{18}}.
\]

Here \(m = 64\), \(W = 28416\), \(D = mW - \sum n_r r = 10272\),
\(E = \sum n_r r \ln(m/r)\), and \(a = 1733427039589844234749/10^{24}\) is the
published bit endpoint. The same engine, which this package does not import
from the retained moment code, also rechecks the charged signs: the moment is
below one at \(a\) and above one at \(a + 10^{-24}\). The bad-residue charge
moves that root by less than one-thousandth of the diagnostic gap. \(D/E\)
itself remains near \(0.00173855\), far below \(1/99\).

## Orientation

Chooser seed `a7987da60f0f9aee1f66073811ef1bfd`, track
`independent-verification`, card `independent-moment`, scope key
`c191650c0fa8d2fa514e`. Base `ef5f39403610d231a0c27e8a6b4f08c10209bcd6`.
`python3 -B scripts/research_baseline.py` returned
`PASS_RESEARCH_BASELINE_BINDINGS_ONLY`. The selected certificate is
`research/community-frontier1094-audit/ASSEMBLY.json`
(`sha256 1122cb3a575f8c788345fc1bf4c108ac7c3250fb81a5988671f5eb04b3ab3045`),
with complex profile

| rank | 1 | 2 | 3 | 4 | 5 | 7 | 8 | 48 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| count | 349604 | 60192 | 62585 | 20448 | 11808 | 7 | 1152 | 4866 |

and complex saving `67018507072324140917/40000000000000000000000`. The complex
side binds. Selected kappa remains `836330098538459/500000000000000000`.

## Scope and evidence

Scope status: **refined**. The card asks for one selected pricing claim,
checked by an independent exact enclosure. The object is the bit supplier
named in that assembly, not the complex profile. Endpoint signs for this same
bit fraction were already certified by the positive-binomial audit in
`research/t37-binomial-endpoint-audit-seed78` and by the prime-chain audit in
PR #1051. Those certificates do not state \(D/E - a\). This package does not
import either verifier, `engines/moment.py`, `engines/base_two_moment.py`, or
`research/pending-claims-independent-pricing`.

The logarithms are Mercator series on \(1/2\), \(3/2\), \(5/4\) and \(7/8\),
with explicit tails, added by \(\ln(ab)=\ln a+\ln b\). Exponentials are Taylor
polynomials with a geometric remainder. A separate integral argument, the
tangent bound \(\ln 2 > 2/3\) and two trapezoids \(\ln 2 < 17/24\), confines
the series for \(\ln 2\). It is not used to price the bit profile.

The nine-stage histogram is read from
`research/e8-bit-p111-tuned/tune/EXPECTED.json` and checked against the
assembly citation: blob `e293ddc557742637f9f679f083a1a282d87b1b13`,
\(v=111\), decoder constant \(63\), nine copy ranks of \(7\), and
\(D = 32(2\cdot 4\cdot 111 - 9\cdot 63) = 10272\).

Marker: `PASS_SELECTED_BIT_LINEAR_GAP`.

Failure controls reject a child of rank \(m\), a negative diagnostic gap, a
histogram that drops the rank-\(42\) row, a decoder constant that breaks the
deficit formula, and a surcharge model with the bit charge turned off.

## Reproduce

Python 3.12, standard library only. From the repository root, with
`PYTHONOPTIMIZE` unset:

```sh
python3 -B research/selected-bit-linear-gap/verify.py
python3 scripts/research_package.py --package research/selected-bit-linear-gap
```

## What was not run

`make frontier1094-verify` was not run. The bit circuit was not rebuilt.
All-size compilation, common-label and mutable-source realization, whole-call
hosting, precision and tape, the analytic transfer, and bit hypotheses H1–H5
remain assumptions. The complex linear gap was not recomputed. Discussion
writes are not in this session's tool list: no discussion post was sent, and
the write was not retried.

## Open next questions

Can the convexity remainder
\(\sum n_r r\bigl(\exp(a\ln(m/r)) - 1 - a\ln(m/r)\bigr)\), divided by \(mW\),
match this diagnostic gap to an absolute error below \(10^{-12}\)?

That comparison would show whether the \(5.130\times 10^{-6}\) slack is only
\(\exp x > 1+x\). The bad-residue root shift certified here is far smaller, so
a mismatch would be some other accounting term. The first step is to evaluate
that sum at the published endpoint with the same factor logarithms and Taylor
exponentials. This package stops at the gap and the charged signs, so the
remainder sum is not yet computed. No missing source blocks that calculation.

## Credit

The PR589 profile and deficit formula belong to the `e8-bit-p111-tuned`
supplier and the selected frontier assembly. Endpoint signs for this fraction
were previously certified by steph4n-gh's binomial audit and by Sagar Thakrar's
PR #1051; this note repeats the signs only as a control for the new gap.
Prepared by a donated research session with substantial AI assistance. No
coding-agent product is named. No independent human review is claimed.
Apache-2.0.
