---
id: R04
title: Deep and foundation models beat classical ones
kind: fact
status: rejected
status_since: 2026-11-15
claim: >-
  N-BEATS (a deep network) or Chronos (a pretrained time-series foundation model)
  forecast realized variance better than LightGBM and the classical models.
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "30min: chronos_tiny 1.149 x lgbm, nbeats_deep 1.150 x, nbeats 1.206 x; next day: all worse than arma, nbeats worse than naive"
    verdict: fail
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12 (scored, nothing claimed)
    result: "30min: 1.18-1.25 x lgbm; next day: chronos 0.99 x naive, nbeats 1.42 x naive"
    verdict: info
    evidence: results/lockbox_kite/results.md
next: None. Revisit only with several years of minute data.
---

## Why it might have worked

Foundation models are trained on huge amounts of time series and might spot
patterns a small model misses.

## Analysis

With one year of minute data and 10 stocks, there is too little data for a deep
network, and Chronos does not know the time-of-day pattern that drives most of the
accuracy. They are also slower and harder to run.

## Verdict

**Rejected. Fashionable, not better.** Not worth more effort on this much data.
