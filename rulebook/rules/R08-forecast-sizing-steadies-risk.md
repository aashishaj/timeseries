---
id: R08
title: Sizing a basket by forecast volatility holds its risk near a target, cheaply
kind: fact
status: supported
status_since: 2026-11-16
claim: >-
  A long-only basket of the 10 stocks, sized each day by next-session volatility
  forecasts to a 10% yearly volatility target and traded only when a weight drifts
  more than 25% from target, keeps realized volatility within 0.7-1.3 x the target
  with charges under 2% a year.
tests:
  - date: 2026-11-16
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "realized volatility 10.6%; charges 1.0% a year"
    verdict: pass
    evidence: results/run_kite/paper_trading_delivery.md
  - date: 2026-11-16
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions (checks fixed before running)
    result: "realized volatility 11.7% (1.17 x target); charges 0.98% a year"
    verdict: pass
    evidence: results/lockbox_kite/paper_trading_delivery.md
next: >-
  Open question: does it steady risk better than a fixed position of the same size?
  Yes on 148 sessions, no on 40 (reported, not a test). Needs more sessions.
---

## Analysis

Realized volatility runs 6-17% above target: days with big overnight gaps are wilder
than the forecasts expect, and stocks move together more on those days.

## Contradictions

Against a fixed position of the same average size (`hist_mean`): the forecasts gave
steadier risk on the 148 development sessions (10.6% against 12.1% volatility) but
not on the 40 held-out ones (11.7% against 11.5%). That comparison was reported, not
a pre-registered test, so it is open, not settled.

## Verdict

**True, and modest.** It controls risk and fixes the charges problem of daily trading.
It does not make money (R11).
