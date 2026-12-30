---
id: R07
title: Market-wide and up/down volatility inputs improve LightGBM
kind: fact
status: rejected
status_since: 2026-12-12
claim: >-
  Adding the average volatility of all 10 stocks, or separate up-move and down-move
  variance, improves LightGBM's 30-minute forecasts.
tests:
  - date: 2026-12-12
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions (lockbox excluded)
    result: "QLIKE change -0.005% (market), -0.060% (up/down), -0.055% (both); every interval includes zero"
    verdict: fail
    evidence: results/rv_features/ablation.md
next: None. Default LightGBM unchanged.
---

## Analysis

The existing inputs already carry the information: each stock's own recent
volatility moves with the market's, and down moves are already in the range measures.

## Verdict

**Rejected.** A tenth of a percent is not an improvement.
