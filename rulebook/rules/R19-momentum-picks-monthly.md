---
id: R19
title: Hold the 3 strongest stocks, rebalanced monthly
kind: decision
status: rejected
status_since: 2026-12-30
claim: >-
  Holding the 3 of the 10 stocks with the highest return from 12 months ago to 1
  month ago, rebalanced monthly (leavers sold, stayers kept), beats holding all 10
  after delivery charges and tax: 2+ points a year more, or no more than 1 point less
  with a largest fall no more than 2/3 as deep.
tests:
  - date: 2026-12-30
    stage: development
    period: 2007-02-13 to 2023-11-23, Rs 10 lakh
    result: "12.9% a year against 12.5% (+0.4 points); largest fall -61.8% against -58.6%; Rs 11.3 lakh tax paid along the way"
    verdict: fail
    evidence: [results/picking/PLAN.md, results/picking/development.md]
  - date: 2026-12-30
    stage: held-out
    period: "2023-11-24 to 2026-11-23 (run for information: development had failed)"
    result: "12.1% a year against 9.0% (+3.1 points)"
    verdict: info
    evidence: results/picking/final.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 24 stocks with prices from 2005, 7 picks, 2007-02-13 to 2026-12-29"
    result: "18.5% a year against 17.9% (+0.6 points); largest fall -52.3% against -52.1%"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: See R22 (forward record) and R23 (the condition it may need).
---

## Analysis

See R20 and `results/picking/momentum_analysis.md`. Monthly trading adds about twice
the charges of quarterly (2.1% against 0.9% of capital a year in development) and far
more short-term tax. Its worst year against holding was the 2009 rebound (-28 points):
the classic "momentum crash", when last year's losers bounce hardest.

## Contradictions

Lost over 17 years, won over the last 3. Resolved as for R20: the edge is not reliable.

## Verdict

**Rejected.** Same picture as R20, with more charges and tax.
