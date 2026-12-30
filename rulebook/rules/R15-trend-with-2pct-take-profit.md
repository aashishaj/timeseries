---
id: R15
title: Trend rule, selling at 2% profit after tax
kind: decision
status: rejected
status_since: 2026-11-23
claim: >-
  R12, but selling as soon as the gain would leave 2% after charges and short-term
  tax (then waiting for the next fresh trend entry), beats buy and hold.
tests:
  - date: 2026-11-23
    stage: development
    period: 2007-02-13 to 2023-11-23
    result: "median 0.1% a year against 11.9%; largest fall -22% (mostly in cash)"
    verdict: fail
    evidence: results/timing/development.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 37 stocks"
    result: "0 of 37 pass; median -14.1 points a year"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: None.
---

## Analysis

Taking 2% and stepping aside caps every gain at 2% but leaves the losses uncapped,
and the account spends most of its time in cash waiting for a fresh entry signal.

## On 37 other stocks (2026-12-30)

Run on the NIFTY 50 stocks outside the 10, which no rule had seen
(`results/wide/results.md`). It failed again, by a wide margin; see the test record.

## Verdict

**Rejected, badly.** "Take 2% and get out" turns 12% a year into nothing.
