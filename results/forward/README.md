# Momentum, recorded forward (rule book R22 and R23)

`momentum_ledger.csv` is written by `forecasting/picking/forward.py`. The app adds a row
automatically after each **Daily prices** download, once a month's last session has
closed; nothing is traded. Rows are never changed: a row's `recorded_at`, `next_open`
and `on_time` show whether it was written before the next session opened, and
`data_sha256` / `code_sha256` fingerprint the prices and the code that produced it.
Committing the ledger to GitHub after each new row gives every month's picks a public
timestamp.

Each month end belongs to one quarter-end calendar (Mar/Jun/Sep/Dec, Jan/Apr/Jul/Oct,
Feb/May/Aug/Nov) and records that calendar's rebalance: the 3 of the 10 stocks with the
highest return from 12 month ends ago to 1 month end ago (R22), and the rank
correlation of that ranking with the one 6 month ends earlier (R23; "stable" if at
least 0.5). The first row is the 2026-12-31 close.

## How it will be judged (fixed 2026-12-30, before any forward data)

In January 2030, with daily prices to the last session of December 2029:

- **R22.** Three Rs 10 lakh accounts, one per calendar, each starting at the open after
  its first recorded month end (2027-01-01, the first session of February 2027, the first
  session of March 2027) and running to the last session of 2029. Each trades only the
  ledger's picks for its calendar, with round 12's rules (leavers sold, stayers kept,
  cash split equally among entrants; delivery charges; the round 9 tax ledger;
  after-tax walk-away value; no dividends). Each is compared with holding all 10 from
  the same start. **R22 passes if the average of the three yearly-return gaps is at
  least +2 points.**
- **R23.** For each account, every rebalance quarter is labelled stable or not by its
  ledger row. **R23 passes if, over the quarters of all three accounts, the account beat
  holding all 10 by more in stable quarters than in the others, and was ahead of holding
  in stable quarters on average.** Quarterly returns are measured before tax (tax is
  yearly); charges are included.
- Late rows (`on_time` false) are used as recorded and counted in the report.
- If a stock leaves the market or the data, the account sells it at its last price and
  the evaluation says so.

Nothing in this file changes after 2026-12-31. A better idea is a new rule book card.
