# rv_features (real:kite, dev)

- experiment: rv_features
- data: real:kite (data/kite)
- split: dev: scored sessions 2026-02-06 -> 2026-09-11; last 40 sessions held out
- symbols: RELIANCE, HDFCBANK, ICICIBANK, INFY, TCS, BHARTIARTL, SBIN, ITC, LT, KOTAKBANK
- models: naive = random_walk; ewma_hl1 = ewma, halflife_sessions=1.0; lgbm = lightgbm; lgbm_market = lightgbm, market_features=True; lgbm_signed = lightgbm, semivariance_features=True; lgbm_market_signed = lightgbm, market_features=True, semivariance_features=True
- git: 3ad49d1-dirty
- walk-forward: expanding window, first 60 sessions for training, refit every 5 sessions

## Results vs naive

### 30min - RV over next 6 bars, origins every 1 bar(s) intraday

99,158 scored forecasts per model over 9,916 origins; mean target RV 0.09962 %^2; 2 (origin, symbol) pairs excluded (missing bars in the target window, zero RV, or a model without a forecast).

| model | QLIKE | QLIKE / naive | MSE | MSE / naive | MASE | DM stat | DM p | beats naive (symbols) | QLIKE / best lower rung | p vs best lower rung |
|---|---|---|---|---|---|---|---|---|---|---|
| naive | 1.2274 | 1.000 | 0.1647 | 1.000 | 1.000 | - | - | - | - | - |
| ewma_hl1 | 0.4293 | 0.350 | 0.04337 | 0.263 | 0.596 | -16.61 | 6.01e-62 | 10/10 | - | - |
| lgbm | 0.4065 | 0.331 | 0.04193 | 0.255 | 0.574 | -17.28 | 6.57e-67 | 10/10 | - | - |
| lgbm_market | 0.4065 | 0.331 | 0.04175 | 0.253 | 0.574 | -17.30 | 4.81e-67 | 10/10 | - | - |
| lgbm_signed | **0.4063** | 0.331 | 0.04171 | 0.253 | 0.574 | -17.28 | 7.15e-67 | 10/10 | - | - |
| lgbm_market_signed | 0.4063 | 0.331 | 0.0418 | 0.254 | 0.572 | -17.29 | 5.79e-67 | 10/10 | - | - |
Forecasts floored before QLIKE: naive 3

How to read this:
* Target: realized variance (sum of squared 5-min percent log returns) over the horizon;
  the first bar of a session uses open->close, so overnight gaps are excluded.
* QLIKE and MSE are on variance; lower is better. `/ naive` < 1 means better than the
  random walk on the same origins. MASE = MAE / naive MAE on the same origins.
* DM stat: Diebold-Mariano on QLIKE vs naive (negative = lower loss than naive), using
  the cross-sectional mean loss per origin and Newey-West errors. Vol forecast errors are
  persistent, so treat borderline p-values with caution.
* beats naive (symbols): symbols where the model's mean QLIKE is below naive's.
* QLIKE / best lower rung: against the lowest-QLIKE model of all lower rungs, on the
  same sample, with its DM p-value. The ladder rule is that this must be < 1.
* Best QLIKE per horizon in bold.


## Data quality

- sessions: 248 (2025-11-12 -> 2026-11-12)
- source rows read: 920,038; used: 892,799
- duplicate rows dropped: 0
- invalid price rows dropped: 0
- rows on non-session dates dropped: 550
- rows outside 09:15-15:15 dropped: 26,689
- continuous trading ends at 15:15 from 2026-08-03 (normally 15:30); every session uses the common 09:15-15:15 window so all days are comparable
- known special sessions ignored: 2026-11-08 (Muhurat trading (Sunday))

| symbol | full_sessions | partial_sessions | missing_sessions | bars_missing | pct_bars_missing |
|---|---|---|---|---|---|
| BHARTIARTL | 248 | 0 | 0 | 0 | 0.00 |
| HDFCBANK | 248 | 0 | 0 | 0 | 0.00 |
| ICICIBANK | 248 | 0 | 0 | 0 | 0.00 |
| INFY | 248 | 0 | 0 | 0 | 0.00 |
| ITC | 248 | 0 | 0 | 0 | 0.00 |
| KOTAKBANK | 248 | 0 | 0 | 0 | 0.00 |
| LT | 248 | 0 | 0 | 0 | 0.00 |
| RELIANCE | 248 | 0 | 0 | 0 | 0.00 |
| SBIN | 248 | 0 | 0 | 0 | 0.00 |
| TCS | 248 | 0 | 0 | 0 | 0.00 |
