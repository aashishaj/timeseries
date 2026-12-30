---
id: R16
title: Trend rule with a 2% stop-loss
kind: decision
status: rejected
status_since: 2026-11-23
claim: >-
  R12, but selling after a 2% fall from the entry price (then waiting for the next
  fresh trend entry), beats buy and hold.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23
    result: "median 0.8% a year against 11.9%"
    verdict: fail
    evidence: results/timing/development.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 37 stocks"
    result: "1 of 37 pass; median -8.0 points a year"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## Analysis

These stocks move 1.5-2% on an ordinary day, so a 2% stop is hit by normal noise
and sells near the bottom of ordinary dips, again and again, each time with charges.

## On 37 other stocks (2026-12-30)

Run on the NIFTY 50 stocks outside the 10, which no rule had seen
(`results/wide/results.md`). It failed again, by a wide margin; see the test record.

## Verdict

**Rejected, badly.** A stop this tight is a way of selling low.
