# Fresh-data check: plan written before the new sessions were downloaded

Written 2026-12-30 (about 10:45 IST), before any candle after 2026-11-12 was on this
machine. Nothing below changes after the data arrives. If something has to change
(a download fails, the market changed its hours), the change and the reason are
added at the end, under "Changes after the data arrived".

## Why this is a fair test

Every result so far used minute candles from 2025-11-12 to 2026-11-12, and the
last 40 of those sessions (the lockbox) were opened once on 2026-11-15. The models,
their settings and the paper rules were all fixed before anyone downloaded a session
after 2026-11-12. The sessions from **2026-11-13 to 2026-12-29** (about 31 trading
days; 2026-11-24 and 2026-12-25 are holidays) are therefore unseen by every model
and rule. Today's session (2026-12-30) is not complete and is not used.

## What is downloaded

1-minute candles for the same 10 stocks (RELIANCE, HDFCBANK, ICICIBANK, INFY, TCS,
BHARTIARTL, SBIN, ITC, LT, KOTAKBANK), 2026-11-13 to 2026-12-29, into `data/kite`,
using the owner's own Kite login. Run `forecasting validate` on the combined data
before scoring and record any warning (for example, changed trading hours).

## Test 1: volatility forecasts

- Config: `forecasting/configs/rv_ladder.yaml` exactly as committed at 54721fb, with
  `holdout_sessions` set to the number of new complete sessions, so that the scored
  sessions are exactly the new ones. Training is expanding from 2025-11-12, refit
  every 5 sessions, as before.
- Models: rungs 1-3 only (naive, hist_mean, seasonal_mean_5d, ewma_hl1, ewma_hl5,
  har, har_pooled, har_mix, arma_logrv_mix, garch, gjr_garch, lgbm), same
  parameters. Rung 4 (N-BEATS, Chronos) and rung 5 (combinations) are left out:
  they did not hold up on the last lockbox.
- Claims tested, each with the Diebold-Mariano test on QLIKE, 5% level:
  - **30min:** `lgbm` beats naive, and beats the best rung 2 model.
    (Last lockbox: 0.299 x naive; 0.952 x best rung 2, p = 0.005.)
  - **next_session:** `arma_logrv_mix` beats naive, and beats the best rung 1 model.
    (Last lockbox: 0.694 x naive; 0.840 x best rung 1, p = 0.0009.)
- Reading the result: a claim is "confirmed again" if both comparisons are
  significant, "same direction, not significant" if the ratio is below 1 but
  p >= 0.05, and "not confirmed" if the ratio is 1 or above. About 31 sessions is
  fewer than the 40 of the last lockbox, so next_session (one forecast per stock per
  day, about 310 in all) has much less power than 30min.
- The `--final` run is logged in `results/lockbox_log.csv` like every opening.

## Test 2: the two paper rules (Rs 1,000 account)

- `forecasting paper research --start 2026-11-13 --end 2026-12-29`, default
  settings (Rs 1,000, 5 bps slippage, 31.2% tax reserve, no daily overhead), engine
  as committed. Reported: end equity, net profit, days reaching 2%, worst day,
  largest fall, compared with staying in cash.
- No pass mark is set in advance beyond "does it make money after charges": both
  rules lost money on every earlier sample.

## Yardstick for the owner's goal

The owner's aim is to grow money towards 2% and, over time, 5% a month after all
charges and tax. That is a direction, not a pass mark. Every result is shown next to
simply holding the same stocks over the same days, and as a monthly rate where that
makes sense. 31 sessions is far too short to say anything about monthly returns, so
Test 2 is read as "does this rule make or lose money", nothing more.

## Changes after the data arrived

None to the tests. Two notes:

- The data arrived complete: 31 new sessions, 279 in all, no missing minutes, no
  validation warning, the same 09:15-15:15 window.
- The first attempt at the scoring command was rejected while its arguments were
  read (a shell quoting slip passed the 12 model names as one argument), before any
  data was loaded. Nothing was scored or logged; the same command was run again
  unchanged. Results: [README.md](README.md).
