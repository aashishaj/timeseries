---
id: R02
title: Next-day volatility beats yesterday's
kind: fact
status: supported
status_since: 2026-12-30
claim: >-
  An ARMA(1,1) model on log daily realized variance, with a time-of-day profile,
  forecasts the next session's realized variance better than naive (yesterday's).
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "QLIKE 0.627 x naive"
    verdict: pass
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions (lockbox)
    result: "0.694 x naive (p = 1e-7, 10/10 stocks)"
    verdict: pass
    evidence: results/lockbox_kite/results.md
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29, 31 sessions
    result: "0.713 x naive (p = 1e-4, 10/10 stocks)"
    verdict: pass
    evidence: results/fresh_check/README.md
next: Re-check with every new month of minute data.
---

## Why it might work

Daily volatility is persistent but mean-reverting: a wild day is usually followed
by a calmer one that is still busier than normal. Yesterday alone over-reacts.

## Analysis

Beating naive is easy at this horizon: one day is a noisy measure of the level.
Median error on the lockbox 18% against naive's 20%: a real but small gain in
practical terms. See R03 for the harder comparison.

## Verdict

**True, but a low bar.** Almost any averaging beats yesterday's number.
