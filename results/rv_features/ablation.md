# Thirty-minute volatility feature experiment

Exploratory development results. The last 40 sessions are excluded. The historical lockbox was already examined in earlier research; fresh unseen sessions are required for confirmation. No default model is changed.

Scored 148 sessions (2026-02-06 to 2026-09-11), 99,158 common stock/origin observations; 2 excluded.

All four LightGBM models use the same hyperparameters, training windows and seed. Market features are the equal-weight mean of stock variance relative to each stock's own anchor (6 and 36 bars), requiring 80% universe coverage. This measures common activity, not index-return variance. Signed features separate positive/negative return variance over the same windows, using log1p normalization to preserve zeros. Missing returns remain missing.

| Model | QLIKE | Change vs original | Daily loss difference interval |
|---|---:|---:|---:|
| lgbm | 0.406499 | baseline | — |
| lgbm_market | 0.406481 | -0.005% | [-0.001619, +0.001652] |
| lgbm_signed | 0.406257 | -0.060% | [-0.001108, +0.000607] |
| lgbm_market_signed | 0.406276 | -0.055% | [-0.001687, +0.001482] |

Negative changes are better. Intervals use daily mean QLIKE differences (variant minus original), 2,000 circular five-session block resamples, and a Bonferroni adjustment for the three comparisons. They are approximate and do not account for earlier research/model selection. No parameter search was run.

Conclusion: none of the additions has a loss-difference interval wholly below zero. Keep the original LightGBM as the default; these results do not establish a forecasting improvement.

## By stock

Percentage change in QLIKE versus original; negative is better.

| Group | lgbm_market | lgbm_signed | lgbm_market_signed |
|---|---:|---:|---:|
| BHARTIARTL | +0.10% | -0.08% | -0.15% |
| HDFCBANK | -0.27% | -0.00% | -0.17% |
| ICICIBANK | +0.64% | +0.23% | +0.27% |
| INFY | -0.66% | -0.41% | -0.57% |
| ITC | +0.20% | -0.28% | +0.10% |
| KOTAKBANK | +0.29% | +0.23% | +0.30% |
| LT | +0.03% | -0.19% | +0.15% |
| RELIANCE | -0.48% | +0.03% | -0.43% |
| SBIN | +0.17% | -0.04% | -0.11% |
| TCS | -0.09% | -0.01% | +0.06% |

## By chronological test block

Percentage change in QLIKE versus original; negative is better.

| Group | lgbm_market | lgbm_signed | lgbm_market_signed |
|---|---:|---:|---:|
| 0 | +0.54% | +0.11% | -0.34% |
| 1 | -1.64% | -0.56% | -1.38% |
| 2 | +0.08% | -0.22% | -0.20% |
| 3 | +2.19% | +0.89% | +2.13% |
| 4 | +2.63% | +0.10% | +3.30% |
| 5 | -1.07% | -1.74% | -0.64% |
| 6 | +0.15% | +0.08% | +0.33% |
| 7 | +0.57% | +0.30% | +0.64% |
| 8 | +0.55% | -0.62% | -0.22% |
| 9 | -0.76% | -0.48% | -0.45% |
| 10 | -0.63% | -0.14% | -0.39% |
| 11 | -0.07% | +0.66% | -0.00% |
| 12 | -0.90% | -0.17% | -1.23% |
| 13 | +0.84% | +0.10% | +1.21% |
| 14 | +0.50% | +0.54% | +0.34% |
| 15 | -0.45% | +0.04% | -0.51% |
| 16 | +1.42% | +0.31% | +0.67% |
| 17 | -2.31% | -0.38% | -1.89% |
| 18 | -0.07% | +0.28% | -0.04% |
| 19 | -0.81% | -0.11% | -0.17% |
| 20 | -0.06% | +0.10% | +0.32% |
| 21 | -0.50% | -0.08% | -0.82% |
| 22 | -0.36% | -0.16% | -0.40% |
| 23 | -0.37% | -0.07% | +0.02% |
| 24 | +0.56% | -0.38% | -0.36% |
| 25 | -0.50% | +0.21% | -0.13% |
| 26 | -0.31% | -0.51% | -0.66% |
| 27 | -0.02% | -0.58% | -0.53% |
| 28 | +0.72% | -0.12% | +0.13% |
| 29 | +1.75% | +0.55% | +1.58% |

Reproduce the backtest with the command in `provenance.json`, then run `python -m forecasting.backtest.ablation results/rv_features`. Source/data fingerprints are in `provenance.json`. Full metrics, predictions and split details are in the neighboring run artifacts.
