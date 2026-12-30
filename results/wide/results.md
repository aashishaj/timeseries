# The 40-stock test: results

Plan, data check and exclusions: [PLAN.md](PLAN.md). After Zerodha delivery
charges, slippage and today's income tax rules; after-tax walk-away value; no
dividends. These are today's NIFTY 50 members (survivorship, see the plan).
Left out by the data check: BAJFINANCE (alternating +100% / -50% records in 2005-2009), ADANIENT (unadjusted demerger on 2015-06-03 (-42%)).

## Test A: timing rules, each of 37 stocks its own account

Left out of Test A: JIOFIN: under 3 years after signals are ready.

| card | rule | stocks passing | needed (60%) | median yearly return vs buy and hold | median largest fall vs buy and hold | trades a year | passes |
|---|---|---|---|---|---|---|---|
| R12 | Trend (above 200-day average) | 2 of 37 | 23 | -7.0 points | 76% as deep | 3.9 | no |
| R13 | Volatility (skip the most volatile 20%) | 1 of 37 | 23 | -7.0 points | 98% as deep | 17.3 | no |
| R14 | Trend and volatility | 2 of 37 | 23 | -9.7 points | 78% as deep | 13.0 | no |
| R15 | Trend + sell at 2% net profit | 0 of 37 | 23 | -14.1 points | 55% as deep | 3.9 | no |
| R16 | Trend + 2% stop-loss | 1 of 37 | 23 | -8.0 points | 73% as deep | 3.9 | no |

Buy and hold across these stocks: median 14.1% a year after tax, median largest fall -59.3%.

## Test B: stock-picking rules on the 24 stocks with prices from 2005

7 picks (30% of 24); benchmark: equal amounts in all 24, held. The test is 2007-2026; the two shorter periods are for information.

| card | rule | period | yearly return | as a monthly rate | vs holding all | largest fall | months +2% | months +5% | trades a year | passes |
|---|---|---|---|---|---|---|---|---|---|---|
|  | Hold all, equal amounts | 2007-2026 | 17.9% | 1.4% |  | -52.1% | 47.1% | 26.1% | 1.2 |  |
|  | Hold all, equal amounts | 2007-2020 | 17.7% | 1.4% |  | -52.1% | 47.0% | 27.1% | 1.7 |  |
|  | Hold all, equal amounts | 2021-2026 | 19.1% | 1.5% |  | -20.8% | 50.0% | 13.9% | 4.0 |  |
| R19 | Momentum, monthly | 2007-2026 | 18.5% | 1.4% | +0.6 pts | -52.3% | 48.7% | 26.9% | 17.9 | no |
| R19 | Momentum, monthly | 2007-2020 | 17.7% | 1.4% | +0.1 pts | -52.3% | 48.8% | 26.5% | 17.9 | (info) |
| R19 | Momentum, monthly | 2021-2026 | 21.2% | 1.6% | +2.1 pts | -22.7% | 50.0% | 27.8% | 18.9 | (info) |
| R20 | Momentum, quarterly | 2007-2026 | 19.6% | 1.5% | +1.7 pts | -55.0% | 47.9% | 28.6% | 10.1 | no |
| R20 | Momentum, quarterly | 2007-2020 | 21.2% | 1.6% | +3.5 pts | -55.0% | 50.0% | 29.5% | 10.2 | (info) |
| R20 | Momentum, quarterly | 2021-2026 | 16.3% | 1.3% | -2.8 pts | -25.7% | 44.4% | 26.4% | 10.7 | (info) |
| R21 | Lowest forecast volatility, quarterly | 2007-2026 | 11.7% | 0.9% | -6.3 pts | -44.2% | 43.3% | 16.4% | 13.1 | no |
| R21 | Lowest forecast volatility, quarterly | 2007-2020 | 12.5% | 1.0% | -5.2 pts | -44.2% | 44.6% | 18.1% | 13.3 | (info) |
| R21 | Lowest forecast volatility, quarterly | 2021-2026 | 9.9% | 0.8% | -9.2 pts | -17.0% | 38.9% | 9.7% | 13.4 | (info) |

Momentum quarterly on the other quarter-end calendars, 2007-2026, against holding all (information): Jan/Apr/Jul/Oct: +1.0 points; Feb/May/Aug/Nov: +0.1 points.

## Test C: R25, the yearly exemption except in the last 12 months

| period | plain hold: end value | with R25 | gain | harvests | gains realised tax-free | extra charges | short-term gains at the end | passes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2007-02-13 to 2026-12-29 | Rs 26,601,100 | Rs 26,718,939 | Rs +117,839 | 18 | Rs 2,144,153 | Rs 10,800 | Rs 0 | yes |
| 2023-12-29 to 2026-12-29 | Rs 1,313,452 | Rs 1,333,836 | Rs +20,384 | 1 | Rs 124,952 | Rs 1,840 | Rs 0 | yes |

R25 passes the test: yes (it must gain in both periods).
