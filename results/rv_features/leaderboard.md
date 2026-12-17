# Leaderboard

Latest result per model configuration. `trials` counts every distinct configuration
ever run on that data/split/horizon (losers included). The more trials, the more
a top result may be luck, so the lockbox (`split = final`) is the number that counts.

## real:kite / dev / 30min (6 trials)

| model | QLIKE / naive | MSE / naive | MASE | DM p | beats naive | spec | run |
|---|---|---|---|---|---|---|---|
| lgbm_signed | 0.331 | 0.253 | 0.574 | 7.1e-67 | 10/10 | `lightgbm, semivariance_features=True` | 2026-12-12 12:17 |
| lgbm_market_signed | 0.331 | 0.254 | 0.572 | 5.8e-67 | 10/10 | `lightgbm, market_features=True, semivariance_features=True` | 2026-12-12 12:17 |
| lgbm_market | 0.331 | 0.253 | 0.574 | 4.8e-67 | 10/10 | `lightgbm, market_features=True` | 2026-12-12 12:17 |
| lgbm | 0.331 | 0.255 | 0.574 | 6.6e-67 | 10/10 | `lightgbm` | 2026-12-12 12:17 |
| ewma_hl1 | 0.350 | 0.263 | 0.596 | 6e-62 | 10/10 | `ewma, halflife_sessions=1.0` | 2026-12-12 12:17 |
| naive | 1.000 | 1.000 | 1.000 | - | - | `random_walk` | 2026-12-12 12:17 |
