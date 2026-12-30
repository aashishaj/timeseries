---
id: R11
title: A forecast-sized held basket earns more than holding
kind: decision
status: rejected
status_since: 2026-11-16
claim: >-
  The volatility-targeted held basket of R08 earns more than buying and holding the
  10 stocks, after delivery charges.
tests:
  - date: 2026-11-16
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions (a falling market)
    result: "Sharpe -1.67 against buy and hold -1.40; no sign it earns more"
    verdict: fail
    evidence: results/run_kite/paper_trading_delivery.md
  - date: 2026-11-16
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions (returns reported, not tested)
    result: "+44.8% a year annualized against buy and hold +67.5%"
    verdict: info
    evidence: results/lockbox_kite/paper_trading_delivery.md
next: >-
  Earning from a volatility forecast needs something that pays on volatility
  (options against their implied volatility). Kite keeps no history for expired
  option contracts, so this cannot be tested yet.
---

## Analysis

All 188 sessions: basket -4.4% a year at 11% volatility, buy and hold -2.2% at 15%.
It is long only and about three quarters invested, so it earns roughly three quarters
of what the stocks earn, with smaller swings. That is a risk choice, not an edge.

## Verdict

**Rejected as a way to earn more.** Volatility forecasts say how big the moves will
be, not which way.
