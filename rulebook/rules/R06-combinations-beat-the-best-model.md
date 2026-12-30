---
id: R06
title: Combining models beats the best single model
kind: fact
status: rejected
status_since: 2026-11-15
claim: >-
  An equal or error-weighted mix of LightGBM, GARCH, ARMA and HAR forecasts beats the
  best single model at either horizon.
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "30min: combo_opt 0.999 x lgbm (p = 0.68); next day: combo_equal 0.987 x arma (p = 0.48)"
    verdict: fail
    evidence: results/run_kite/results.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12 (scored, nothing claimed)
    result: "30min 1.000 x lgbm; next day combo_opt 0.928 x lgbm (p = 0.18)"
    verdict: info
    evidence: results/lockbox_kite/results.md
next: None.
---

## Analysis

The member models make similar mistakes (they all lean on the same recent
volatility), so averaging them cancels little.

## Verdict

**Rejected.** No measurable gain, more moving parts.
