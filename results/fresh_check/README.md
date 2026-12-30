# Fresh-data check, 2026-12-30: 31 sessions no model had seen

The tests were written down in [PLAN.md](PLAN.md) at 10:48:11 IST, before the new
candles were downloaded (10:48:28-10:48:38). Scored once: 2026-11-13 to 2026-12-29,
31 sessions, 10 stocks, data complete (no missing minutes, 09:15-15:15 window as
before). Models and paper rules were exactly as committed at 54721fb; the run is
marked `54721fb-dirty` only because this folder, the fresh-check config and two
non-code files (README, a CI workflow) were not yet committed. The opening is the
2026-12-30 row of `results/lockbox_log.csv`.

## Test 1: volatility forecasts

| Claim | Last lockbox (Sep-Nov 2026) | Fresh check (Nov-Dec 2026) | Verdict |
|---|---|---|---|
| 30min: `lgbm` beats naive | 0.299 x naive | **0.352 x naive**, p = 2e-33, 10/10 stocks | confirmed again |
| 30min: `lgbm` beats best rung 2 | 0.952 x, p = 0.005 | **0.964 x `garch`/`gjr_garch`**, p = 1e-5 | confirmed again |
| next_session: `arma_logrv_mix` beats naive | 0.694 x naive | **0.713 x naive**, p = 0.0001, 10/10 stocks | confirmed again |
| next_session: `arma_logrv_mix` beats best rung 1 | 0.840 x, p = 0.0009 | **0.947 x `hist_mean`**, p = 0.36 | same direction, not significant |

- 30min: 20,770 forecasts per model. LightGBM is again the most accurate model, and
  its gain over the best classical model (about 3.6% lower QLIKE) is about the same
  size as on the lockbox (4.8%).
- next_session: only 310 forecasts per model (one per stock per day), so this test
  has little power, as the plan said in advance. `arma_logrv_mix` still beats the
  naive forecast clearly, but its lead over the plain historical average shrank and
  is not significant over these 31 days. `har_pooled` had the lowest QLIKE (0.706 x
  naive); that was not a claim under test and is not a new finding.
- Full tables: [forecasts/results.md](forecasts/results.md).

## Test 2: the two Rs 1,000 paper rules

| Rule | End equity | Net | Days reaching 2% | Profit / loss / no-trade days | Charges | Largest fall |
|---|---:|---:|---:|---|---:|---:|
| Stay in cash | 1,000.00 | 0.00 | 0 | 0 / 0 / 31 | 0.00 | 0.00% |
| Opening breakout | 991.86 | **-8.14** | 0 | 11 / 13 / 7 | 20.65 | -2.58% |
| Opening reversion | 982.48 | **-17.52** | 0 | 14 / 12 / 5 | 23.18 | -2.70% |

- Both rules lost money again, as on every earlier sample. Charges alone (Rs 21-23)
  were larger than either loss.
- Even with perfect hindsight, 2% net was possible on 1 of the 31 days with Rs 1,000
  (whole shares, one round trip a day).
- For comparison, holding all 10 stocks in equal amounts from the 2026-11-12 close to
  the 2026-12-29 close returned -0.24% before charges (best KOTAKBANK +5.2%, worst
  RELIANCE -9.0%). The market was roughly flat; both rules did worse than holding
  and worse than cash.
- Details: [paper/README.md](paper/README.md).

## What this means

- The one thing that has worked keeps working: the forecasts of how much a stock
  will move in the next 30 minutes stay well ahead of simple methods on data none of
  them had seen. The next-day forecast still beats the naive one; whether it beats
  a plain average needs more days.
- Nothing here says which way prices move, so it does not by itself make money.
  The two trading rules still lose after charges.
