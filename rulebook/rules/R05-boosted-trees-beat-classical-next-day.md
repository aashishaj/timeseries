---
id: R05
title: LightGBM beats classical models for the next day
kind: fact
status: rejected
status_since: 2026-11-15
claim: >-
  LightGBM, which wins at 30 minutes (R01), also beats the best classical model for
  next-session variance.
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "1.076 x arma_logrv_mix (worse, p = 0.02)"
    verdict: fail
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12 (scored, nothing claimed)
    result: "0.956 x arma (p = 0.35), 0.995 x har_pooled (p = 0.91)"
    verdict: info
    evidence: results/lockbox_kite/results.md
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29 (scored, nothing claimed)
    result: "lgbm 0.842 x naive; arma 0.713 x naive (lgbm 1.19 x the best classical model, har_pooled)"
    verdict: info
    evidence: results/fresh_check/README.md
next: None.
---

## Analysis

One forecast per stock per day gives about 2,000 training rows a year: too few for
a boosted tree to learn more than ARMA's two parameters. On the fresh sessions it was
one of the worst models.

## Verdict

**Rejected.** Use the simple model for the daily horizon.
