---
id: R12
title: Be invested only above the 200-day average
kind: decision
status: rejected
status_since: 2026-11-23
claim: >-
  Holding a stock (or NIFTYBEES) only while its close is above its 200-day average,
  in cash otherwise, beats buy and hold after delivery charges and tax: 2+ points a
  year more, or no more than 1 point less with a largest fall a third smaller.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23, 11 accounts
    result: "median 6.0% a year against buy and hold 11.9%; largest fall -55% against -59%; 0 of 10 stocks pass, NIFTYBEES fails"
    verdict: fail
    evidence: results/timing/development.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 37 stocks, from signals ready to 2026-12-29"
    result: "2 of 37 stocks pass (23 needed); median -7.0 points a year against buy and hold; falls 76% as deep"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## Analysis

- Not a cost artefact: with zero charges and tax it still trails by 2-9 points on
  most stocks (NIFTYBEES -2.3). Charges add about 1-1.5 points, tax 0.5-1.5.
- It did what it promises in 2008 (+21 to +30 points against holding), then sat in
  cash through the 2009 rebound (-34 points on NIFTYBEES, -64 on INFY) and lost
  small amounts on every false signal in flat years.
- Missing the best rebound days costs more than avoiding the worst falls saves.

## On 37 other stocks (2026-12-30)

Run on the NIFTY 50 stocks outside the 10, which no rule had seen
(`results/wide/results.md`). It failed again, by a wide margin; see the test record.

## Verdict

**Rejected.** It protects against long crashes and pays for that every other year.
