---
id: R03
title: Next-day volatility beats plain averages
kind: fact
status: supported
status_since: 2026-12-30
claim: >-
  The same ARMA model beats the best simple average (long-run mean, or the same
  session time over the last 5 days) at forecasting next-session variance.
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "0.866 x seasonal_mean_5d (p = 0.0004)"
    verdict: pass
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions (lockbox)
    result: "0.840 x seasonal_mean_5d (p = 0.0009)"
    verdict: pass
    evidence: results/lockbox_kite/results.md
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29, 31 sessions
    result: "0.947 x hist_mean (p = 0.36): same direction, not significant"
    verdict: inconclusive
    evidence: results/fresh_check/README.md
next: >-
  Pool the fresh sessions as they arrive (about 60 more by the end of March 2027) and
  re-test once on the pooled fresh data only.
---

## Why it might work

ARMA reacts to recent changes in the level; a plain average does not.

## Analysis

The edge shrank from 13-16% to 5% and lost significance on fresh data. Only 310
forecasts (one per stock per day), so the test was weak, as the plan said in advance.
Two readings: bad luck in a calm month, or the edge is smaller than it looked.
`har_pooled` was the best model on the fresh data (0.706 x naive) but was not the
claim; picking it now would be choosing after the fact.

## Verdict

**Supported, but weakening.** If the pooled fresh test also fails to show a gain,
this becomes "rejected": a plain average is as good, and simpler.
