# The 2% daily paper experiment

Historical exploratory replay — not unseen validation or live fills

| Strategy | Sessions | End equity | Net P&L | Days reaching 2% | Max drawdown |
|---|---:|---:|---:|---:|---:|
| cash | 108 | 1000.00 | 0.00 | 0 | 0.00% |
| opening_breakout | 108 | 855.36 | -144.64 | 1 | -16.13% |
| opening_reversion | 108 | 851.83 | -148.17 | 1 | -15.98% |

All scheduled scored sessions count, including days without trades. Equity compounds; the target is 2% of each day's opening equity.

An unscorable session stops the account path; incomplete runs cannot establish success. Target/stop triggers are observed at closes; next-open gaps can miss them.

## Assumptions

```json
{
  "engine_version": "paper-v1",
  "config": {
    "capital": 1000.0,
    "target": 0.02,
    "stop": 0.01,
    "tax_reserve_rate": 0.312,
    "daily_overhead": 0.0,
    "slippage_bps": 5.0,
    "participation": 0.01,
    "opening_minutes": 15,
    "entry_deadline": 285,
    "exit_minute": 345
  },
  "fees_source": "https://zerodha.com/charges/",
  "fees_verified": "2026-12-06",
  "execution": "Long only, no borrowing, whole shares, one round trip per day. Signals at minute close; fills at next minute open plus adverse slippage. Price gaps can exceed the loss threshold. No live orders.",
  "tax": "Scenario reserve on positive daily P&L, not a tax return. No loss offsets or refunds. Intraday equity uses personal business-income rules, not the delivery capital-gains ledger.",
  "overhead": "Daily allocated data/API/AMC costs are configurable. Zero means excluded. Kite Connect lists INR 500/month; check your invoice and allocate shared costs.",
  "data": "Pre-existing historical data is exploratory. Adjusted prices may not equal the historical tradable share price. Future ledgers freeze rules before sessions. Replay fills do not establish live execution feasibility."
}
```

## Data or execution issues

[
  {
    "strategy": "cash",
    "session": "2026-04-22",
    "error": "missing or nonfinite/nonpositive minute prices"
  },
  {
    "strategy": "opening_breakout",
    "session": "2026-04-22",
    "error": "missing or nonfinite/nonpositive minute prices"
  },
  {
    "strategy": "opening_reversion",
    "session": "2026-04-22",
    "error": "missing or nonfinite/nonpositive minute prices"
  }
]

## Optimistic feasibility diagnostic (not a strategy)

{
  "description": "Perfect-hindsight ceiling, NOT a strategy or achievable return. One long round trip, whole shares, fixed initial capital each day; ignores volume limits.",
  "valid_sessions": 247,
  "expected_sessions": 248,
  "target_possible_sessions": 6,
  "unscored": [
    {
      "session": "2026-04-22",
      "error": "missing or nonfinite/nonpositive minute prices"
    }
  ]
}

No automated selection from these results. Future evidence requires rules fixed before its first session. No real orders are sent.
