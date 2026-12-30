# Fresh check: 31 unseen sessions 2026-11-13 -> 2026-12-29

- experiment: rv_fresh_2026_12
- data: real:kite (data/kite)
- split: final: scored sessions 2026-11-13 -> 2026-12-29 (LOCKBOX)
- symbols: RELIANCE, HDFCBANK, ICICIBANK, INFY, TCS, BHARTIARTL, SBIN, ITC, LT, KOTAKBANK
- models: naive = random_walk; hist_mean = historical_mean; seasonal_mean_5d = seasonal_naive, n_sessions=5; ewma_hl1 = ewma, halflife_sessions=1.0; ewma_hl5 = ewma, halflife_sessions=5.0; har = har, pooled=False; har_pooled = har, pooled=True; har_mix = har, intraday_beta=0.5, pooled=True; arma_logrv_mix = arma_logrv, intraday_beta=0.5, order=[1, 1]; garch = garch, asymmetric=False; gjr_garch = garch, asymmetric=True; lgbm = lightgbm
- git: 54721fb-dirty
- walk-forward: expanding window, first 248 sessions for training, refit every 5 sessions

## Results vs naive

### 30min - RV over next 6 bars, origins every 1 bar(s) intraday

20,770 scored forecasts per model over 2,077 origins; mean target RV 0.1021 %^2; 0 (origin, symbol) pairs excluded (missing bars in the target window, zero RV, or a model without a forecast).

| model | QLIKE | QLIKE / naive | MSE | MSE / naive | MASE | DM stat | DM p | beats naive (symbols) | QLIKE / best lower rung | p vs best lower rung |
|---|---|---|---|---|---|---|---|---|---|---|
| naive | 1.0897 | 1.000 | 0.1192 | 1.000 | 1.000 | - | - | - | - | - |
| hist_mean | 0.5817 | 0.534 | 0.04583 | 0.385 | 0.834 | -8.67 | 4.41e-18 | 10/10 | - | - |
| seasonal_mean_5d | 0.5244 | 0.481 | 0.04445 | 0.373 | 0.694 | -9.13 | 6.62e-20 | 10/10 | - | - |
| ewma_hl1 | 0.4148 | 0.381 | 0.0385 | 0.323 | 0.599 | -11.20 | 3.87e-29 | 10/10 | 0.791 | 1.66e-19 |
| ewma_hl5 | 0.4199 | 0.385 | 0.03832 | 0.321 | 0.624 | -11.30 | 1.26e-29 | 10/10 | 0.801 | 1.61e-12 |
| har | 0.4381 | 0.402 | 0.03796 | 0.318 | 0.667 | -10.85 | 2.03e-27 | 10/10 | 0.835 | 1.03e-08 |
| har_pooled | 0.4362 | 0.400 | 0.03783 | 0.317 | 0.665 | -10.88 | 1.49e-27 | 10/10 | 0.832 | 8.31e-09 |
| har_mix | 0.4284 | 0.393 | 0.03837 | 0.322 | 0.647 | -11.25 | 2.35e-29 | 10/10 | 0.817 | 9.46e-10 |
| arma_logrv_mix | 0.4285 | 0.393 | 0.03842 | 0.322 | 0.632 | -11.24 | 2.46e-29 | 10/10 | 0.817 | 1.38e-10 |
| garch | 0.3979 | 0.365 | 0.03908 | 0.328 | 0.599 | -11.93 | 8e-33 | 10/10 | 0.759 | 1.72e-15 |
| gjr_garch | 0.3979 | 0.365 | 0.03905 | 0.328 | 0.598 | -11.94 | 7.33e-33 | 10/10 | 0.759 | 1.78e-15 |
| lgbm | **0.3835** | 0.352 | 0.03688 | 0.309 | 0.583 | -12.04 | 2.12e-33 | 10/10 | 0.964 | 1.01e-05 |

### next_session - RV over next 72 bars, origins at each session open

310 scored forecasts per model over 31 origins; mean target RV 1.584 %^2; 0 (origin, symbol) pairs excluded (missing bars in the target window, zero RV, or a model without a forecast).

| model | QLIKE | QLIKE / naive | MSE | MSE / naive | MASE | DM stat | DM p | beats naive (symbols) | QLIKE / best lower rung | p vs best lower rung |
|---|---|---|---|---|---|---|---|---|---|---|
| naive | 0.1899 | 1.000 | 1.726 | 1.000 | 1.000 | - | - | - | - | - |
| hist_mean | 0.1430 | 0.753 | 1.172 | 0.679 | 0.871 | -2.50 | 0.0123 | 8/10 | - | - |
| seasonal_mean_5d | 0.1683 | 0.886 | 1.35 | 0.783 | 0.964 | -1.54 | 0.124 | 7/10 | - | - |
| ewma_hl1 | 0.1660 | 0.874 | 1.306 | 0.757 | 0.882 | -2.37 | 0.0176 | 8/10 | 1.161 | 0.242 |
| ewma_hl5 | 0.1457 | 0.767 | 1.219 | 0.706 | 0.899 | -2.63 | 0.00857 | 9/10 | 1.019 | 0.72 |
| har | 0.1372 | 0.722 | 1.157 | 0.671 | 0.919 | -3.03 | 0.00243 | 10/10 | 0.960 | 0.593 |
| har_pooled | **0.1342** | 0.706 | 1.135 | 0.658 | 0.905 | -3.21 | 0.00131 | 10/10 | 0.938 | 0.414 |
| har_mix | 0.1342 | 0.706 | 1.135 | 0.658 | 0.905 | -3.21 | 0.00131 | 10/10 | 0.938 | 0.414 |
| arma_logrv_mix | 0.1355 | 0.713 | 1.137 | 0.659 | 0.869 | -3.90 | 9.71e-05 | 10/10 | 0.947 | 0.356 |
| garch | 0.1520 | 0.800 | 1.253 | 0.726 | 0.850 | -3.08 | 0.00204 | 8/10 | 1.063 | 0.466 |
| gjr_garch | 0.1522 | 0.801 | 1.251 | 0.725 | 0.851 | -3.13 | 0.00177 | 8/10 | 1.064 | 0.465 |
| lgbm | 0.1599 | 0.842 | 1.277 | 0.740 | 0.904 | -3.23 | 0.00123 | 9/10 | 1.192 | 0.11 |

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

- sessions: 279 (2025-11-12 -> 2026-12-29)
- source rows read: 1,034,038; used: 1,004,399
- duplicate rows dropped: 0
- invalid price rows dropped: 0
- rows on non-session dates dropped: 550
- rows outside 09:15-15:15 dropped: 29,089
- continuous trading ends at 15:15 from 2026-08-03 (normally 15:30); every session uses the common 09:15-15:15 window so all days are comparable
- known special sessions ignored: 2026-11-08 (Muhurat trading (Sunday))

| symbol | full_sessions | partial_sessions | missing_sessions | bars_missing | pct_bars_missing |
|---|---|---|---|---|---|
| BHARTIARTL | 279 | 0 | 0 | 0 | 0.00 |
| HDFCBANK | 279 | 0 | 0 | 0 | 0.00 |
| ICICIBANK | 279 | 0 | 0 | 0 | 0.00 |
| INFY | 279 | 0 | 0 | 0 | 0.00 |
| ITC | 279 | 0 | 0 | 0 | 0.00 |
| KOTAKBANK | 279 | 0 | 0 | 0 | 0.00 |
| LT | 279 | 0 | 0 | 0 | 0.00 |
| RELIANCE | 279 | 0 | 0 | 0 | 0.00 |
| SBIN | 279 | 0 | 0 | 0 | 0.00 |
| TCS | 279 | 0 | 0 | 0 | 0.00 |
