---
id: R21
title: Hold the 3 calmest stocks, rebalanced quarterly
kind: decision
status: rejected
status_since: 2026-12-30
claim: >-
  Holding the 3 of the 10 stocks with the lowest forecast volatility (HAR on daily
  variance), rebalanced quarterly, beats holding all 10 after charges and tax.
tests:
  - date: 2026-12-30
    stage: development
    period: 2007-02-13 to 2023-11-23, Rs 10 lakh
    result: "9.3% a year against 12.5% (-3.2 points); largest fall -51.6% against -58.6% (88% as deep, needed 67%)"
    verdict: fail
    evidence: [results/picking/PLAN.md, results/picking/development.md]
  - date: 2026-12-30
    stage: held-out
    period: 2023-11-24 to 2026-11-23 (run for information)
    result: "0.2% a year against 9.0% (-8.8 points); largest fall -36.6% against -16.1%"
    verdict: info
    evidence: results/picking/final.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 24 stocks, 7 picks, 2007-02-13 to 2026-12-29"
    result: "11.7% a year against 17.9% (-6.3 points)"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## Analysis

The "low-volatility" pattern documented in other markets (calm stocks earn about the
same with smaller falls) did not show here: the calm stocks earned less, and in
2023-2026 the calmest stocks were the ones that went flat or fell. Among 10 large
companies, low volatility mostly means "nothing is happening in this business".

## Verdict

**Rejected.** The one thing this project forecasts well (volatility) does not pick
better stocks.
