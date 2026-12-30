---
id: R09
title: Holding these stocks grows about 1% a month after tax; nothing sustains 2%
kind: fact
status: supported
status_since: 2026-12-30
claim: >-
  Over long periods, holding the 10 stocks (or NIFTYBEES) grew about 0.7-1.0% a month
  after charges and tax, and no buy-and-hold account or tested rule averaged 2% a
  month over a full test period.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23, each stock its own account
    result: "buy and hold median 11.9% a year; no rule or account averaged 2% a month"
    verdict: pass
    evidence: results/timing/development.md
  - date: 2026-11-23
    stage: held-out
    period: 2023-11-24 to 2026-11-23
    result: "months up 2%+ after tax: 38% for buy and hold; no account averaged 2% a month"
    verdict: pass
    evidence: results/timing/lockbox.md
  - date: 2026-12-30
    stage: held-out
    period: 2023-11-24 to 2026-11-23, one Rs 10 lakh account
    result: "hold all 10: 9.0% a year (0.7% a month); best rule 12.6% (1.0% a month)"
    verdict: pass
    evidence: results/picking/final.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 24 stocks held, 2007-02-13 to 2026-12-29"
    result: "holding all 24: 17.9% a year after tax (1.4% a month); best rule 1.5% a month; none averaged 2%"
    verdict: pass
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: >-
  Add dividends (not in Kite prices: roughly 1-2% a year for these stocks) so the
  figure is complete.
---

## Analysis

- 2% a month is 27% a year; 5% a month is 80% a year. No stock here averaged 5% a
  month even over its best 3 years (best: TCS 4.6%, from the 2009 low).
- Single good months are common (+2% in 3-4 months out of 10, +5% in 1 out of 5-7),
  which is why a 2% month feels normal. The bad months in between cancel them.
- Survivorship flatters these numbers: they are today's large companies.

## On 24 other stocks (2026-12-30)

Holding the 24 other NIFTY 50 stocks with prices from 2005 grew 17.9% a year after tax,
1.4% a month: above the 0.7-1.0% range in the claim (they are today's index members,
including big winners, so survivorship flatters them more than the 10). The part that
matters held: no rule averaged 2% a month (best 1.5%). The claim's range is a fact about
the 10 stocks; for large Indian stocks in general it is closer to 1-1.5% a month.


## Verdict

**This is the benchmark every rule must beat.** A goal of 2% a month needs a rule
roughly twice as good as holding, after charges and tax. Nothing tested so far is.
Over time the reliable levers are the amount invested and low charges and tax.
