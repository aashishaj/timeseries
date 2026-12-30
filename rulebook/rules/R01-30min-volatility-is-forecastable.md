---
id: R01
title: 30-minute volatility is forecastable
kind: fact
status: supported
status_since: 2026-12-30
claim: >-
  A boosted-tree model (LightGBM) on recent volatility, range and volume measures
  forecasts the next 30 minutes' realized variance of each stock better than naive
  (the last 30 minutes) and better than the best classical model (EWMA, HAR, GARCH).
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions, 10 stocks
    result: "QLIKE 0.329 x naive; 0.950 x garch (DM p = 2e-13)"
    verdict: pass
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions (lockbox, opened once)
    result: "0.299 x naive (p = 1e-6, 10/10 stocks); 0.952 x best classical (p = 0.005)"
    verdict: pass
    evidence: results/lockbox_kite/results.md
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29, 31 sessions downloaded after the plan
    result: "0.352 x naive (p = 2e-33, 10/10 stocks); 0.964 x garch (p = 1e-5)"
    verdict: pass
    evidence: [results/fresh_check/PLAN.md, results/fresh_check/README.md]
next: >-
  Live: the shadow pilot (LIVE_SHADOW.md) records forecasts before the window starts,
  from 2026-12-31. Score after 20 sessions.
---

## Why it might work

Volatility clusters: busy half hours follow busy half hours, and the time of day has
a strong, stable pattern (busy open, quiet lunch, busy close). Both are well known
in markets everywhere.

## Analysis

- Most of the gain over naive comes from the time-of-day pattern and from
  averaging over more than one window; every model from EWMA up gets most of it
  (0.36-0.40 x naive on fresh data). LightGBM adds a further 3.6-5% on top of the best
  classical model, the same size in all three tests.
- In plain terms (lockbox): median error 31% against naive's 40%; 42% of forecasts
  within +-25% of what happened (naive 33%).
- Deep and foundation models did not help (R04). Extra market-wide and up/down
  inputs did not help (R07).

## Verdict

**Real and repeatable.** This is the project's one solid result: three tests, three
passes, the last on data that did not exist when the model was fixed. But it is a
fact about *how much* prices move, not *which way*. On its own it has not made money
(R10, R11).
