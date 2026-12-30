---
id: R14
title: Be invested only when trend and volatility both agree
kind: decision
status: rejected
status_since: 2026-11-23
claim: >-
  Invested only when R12 (above the 200-day average) and R13 (volatility not in its
  top 20%) both say so beats buy and hold after charges and tax.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23
    result: "median 3.6% a year against 11.9%; largest fall -48% against -59%; 0 of 10 pass"
    verdict: fail
    evidence: results/timing/development.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 37 stocks"
    result: "2 of 37 pass; median -9.7 points a year"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## On 37 other stocks (2026-12-30)

Run on the NIFTY 50 stocks outside the 10, which no rule had seen
(`results/wide/results.md`). It failed again, by a wide margin; see the test record.

## Verdict

**Rejected.** Two filters that each miss rebounds miss more of them together.
