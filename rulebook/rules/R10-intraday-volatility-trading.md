---
id: R10
title: Intraday volatility-targeted trading makes money
kind: decision
status: rejected
status_since: 2026-11-15
claim: >-
  Buying the 10 stocks at the open and selling at the close each day, sized by the
  volatility forecasts to a fixed risk target, earns a profit after intraday charges.
tests:
  - date: 2026-11-15
    stage: development
    period: 2026-02-06 to 2026-09-11, 148 sessions
    result: "every version loses 32-46% a year; charges alone 24-30% of capital a year"
    verdict: fail
    evidence: results/run_kite/paper_trading.md
  - date: 2026-11-15
    stage: held-out
    period: 2026-09-15 to 2026-11-12, 40 sessions
    result: "every version loses 24-33% a year; charges 25-30% a year"
    verdict: fail
    evidence: results/lockbox_kite/paper_trading.md
next: None.
---

## Analysis

A full round trip every day on the whole account: even at Zerodha's low intraday
rates, about 250 round trips a year cost a quarter of the capital. And the
open-to-close drift of these stocks was negative. Better forecasts did steady the
risk (R08's idea) but cannot pay for the trading.

## Verdict

**Rejected, decisively.** Daily round trips are a cost machine.
