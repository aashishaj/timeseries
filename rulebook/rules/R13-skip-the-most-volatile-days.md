---
id: R13
title: Stay out when forecast volatility is in its top 20%
kind: decision
status: rejected
status_since: 2026-11-23
claim: >-
  Holding a stock unless tomorrow's forecast volatility (HAR on daily variance) is
  above its own past-year 80th percentile beats buy and hold after charges and tax,
  for at least 6 of the 10 stocks and NIFTYBEES.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23
    result: "median 6.3% a year against 11.9%; passed for 1 of 10 stocks (picked as the finalist)"
    verdict: fail
    evidence: results/timing/development.md
  - date: 2026-11-23
    stage: held-out
    period: 2023-11-24 to 2026-11-23 (lockbox, opened once)
    result: "0 of 10 stocks, NIFTYBEES no; -9.6 points a year; falls 7% deeper; 21 trades a year"
    verdict: fail
    evidence: results/timing/lockbox.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 37 stocks"
    result: "1 of 37 pass; median -7.0 points a year; falls 98% as deep; 17 trades a year"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## Analysis

The most volatile days include the biggest up days, which often come right after
the biggest down days. Stepping out on high-volatility days misses both, and the
selling and buying back costs charges and short-term tax.

## On 37 other stocks (2026-12-30)

Run on the NIFTY 50 stocks outside the 10, which no rule had seen
(`results/wide/results.md`). It failed again, by a wide margin; see the test record.

## Verdict

**Rejected.** Using the project's best forecast to time the market made things worse.
