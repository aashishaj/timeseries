# Progress log

Working notes for the self-paced loop. Newest first. The leaderboard has the numbers.

## Goal and stopping rule

Find forecasting models that beat the naive baseline **and** the previous ladder rung,
out of sample, then confirm the final set once on the lockbox. "Positive result" means
a lockbox win on **real** NSE data; synthetic wins only show the pipeline works.

## Ladder status

- [x] Rung 1: naive, historical mean, seasonal naive (1d), seasonal mean (5d)
- [x] Rung 2a: seasonal EWMA, HAR-RV (per-symbol, pooled), HAR mix (daily x
      time-of-day x intraday correction)
- [x] Rung 2b: GARCH / GJR on seasonally filtered returns, ARMA(1,1) on log daily RV
- [x] Compare each rung against the best of the previous rung (ratio + DM p-value)
- [x] Rung 3: indicators (ATR, range-based vol, Bollinger width, volume, RSI) + LightGBM
- [x] Ensembles (equal and QLIKE-optimized geometric combinations): no significant gain
- [x] Simulated paper trading with NSE costs (vol targeting)
- [x] Real-data tooling: `kite-login`, `backfill-kite`, `run-all`, REAL_DATA.md
- [x] Rung 4: N-BEATS (two sizes) and zero-shot Chronos, on synthetic and real data:
      none beats rung 3 at 30 min or rung 2 at next session.
- [x] Real data: one year of Kite 1-minute candles (10 large caps), development
      results in `results/run_kite/REPORT.md`.
- [x] Lockbox (opened once, 2026-11-15, at commit 2bc461f): both claims confirmed on
      real data. `lgbm` at 30 min, `arma_logrv_mix` at next session.
- [x] Held, volatility-managed basket with banded rebalancing (2026-11-16): charges
      about 1% a year instead of 26%; risk near target; no profit from it.

## Blockers / needs from the owner

- None. The Kite access token expires every morning; `uv run forecasting kite-login`
  is only needed again before downloading new candles.

## Log

### 2026-12-30 (evening), round 15: 2027 calendar and the momentum forward ledger
- `nse_calendar.yaml` 2027: 10 weekday holidays and Muhurat on 2027-10-29, from NSE's
  2026-12-22 notice as listed identically by calendarlabs.com and teamleaseregtech.com.
  NSE's API is bot-protected (not used) and its circular PDF timed out: verify it.
- `forecasting/picking/forward.py`: append-only ledger of each finished month end's
  momentum picks (the calendar that rebalances that month) and R23's ranking
  stability, with timestamps, `on_time` and data/code fingerprints. The app records
  after every Daily prices download. Judging rules for January 2030 fixed in
  `results/forward/README.md`. First row: the 2026-12-31 close, after the next daily
  download.

### 2026-12-30, round 14: the tax rule and the 40-stock test
- R24 (`results/harvest/`, `forecasting/picking/harvest.py`): hold all 10, sell
  long-held shares each March within the Rs 1.25 lakh long-term exemption, buy back at
  the next open (same-day buy-back nets out as intraday). Plan first. 2007-2023 +Rs 2.49
  lakh; 2023-2026 -Rs 3,161: contradicted. Cause found: the period ends 8 months after
  a buy-back, so those gains are short-term. R25 = R24 without harvesting in the 12
  months before a planned sale (+Rs 2.39 lakh, +Rs 18,120 on the same data, so not proof).
- 40-stock test (`results/wide/`, `forecasting/picking/wide.py`,
  `configs/nifty50_others.yaml`): plan first, then Kite daily prices for the 40 NIFTY 50
  stocks outside the 10 (`data/kite_daily_n50`). Data check left out BAJFINANCE
  (alternating +100%/-50% records) and ADANIENT (unadjusted 2015 demerger).
  - Timing rules R12-R16 on 37 stocks: 0-2 pass (23 needed), median -7 to -14 points.
  - Picking on 24 stocks (7 picks): momentum +0.6 / +1.7 points (2 needed), low
    volatility -6.3; momentum's good era was 2007-2020 here, the reverse of the 10.
  - R25 passes both periods (+Rs 1.18 lakh over 20 years, +Rs 20,384 over 3); smaller
    than the tax saved because buy-backs come up a share or two short and those shares
    miss years of growth.
- Rule book: 25 cards, 6 supported, 16 rejected, 1 contradicted, 2 proposed.

### 2026-12-30, round 13: the rule book
- `rulebook/`: one card per fact or decision rule, YAML front matter with every test
  (stage: development / held-out / fresh / live; verdict: pass / fail /
  inconclusive / info) and a blunt verdict. `forecasting/rulebook.py` checks that each
  status follows from the record (e.g. "supported" needs a pass beyond development)
  and writes `rulebook/INDEX.md`; `forecasting/tests/test_rulebook.py` fails CI on a
  broken card or a stale index. Cards live outside `forecasting/`, so editing them
  does not change the live pilot's code hash.
- 24 cards: 5 supported (R01-R03, R08, R09), 16 rejected, 3 proposed (R22 momentum
  forward record over three calendars, R23 momentum only with stable leadership,
  R24 harvesting the yearly long-term exemption).
- Momentum contradiction analysed (`results/picking/momentum_analysis.md`,
  `python -m forecasting.picking.analysis`): beat holding in 9 of 19 years (6 of 6
  since 2021); result swings by up to 6 points a year with the choice of quarter-end
  months; lost before charges in 2007-2020; the 2021-2026 win came from SBIN,
  BHARTIARTL, LT and ICICIBANK. Verdict: rejected as a rule now, forward record next.

### 2026-12-30, round 12: which stocks to hold (picking study)
- Plan first (`results/picking/PLAN.md`): pick 3 of the 10 stocks by 12-1 momentum
  (monthly or quarterly) or lowest HAR volatility forecast (quarterly); sell leavers,
  keep stayers, split cash among entrants; Rs 10 lakh, delivery charges, round 9 tax
  ledger; pass mark vs holding all 10 as in round 9; same periods as round 9.
- New several-stock account (`forecasting/picking/portfolio.py`), identical to round
  9's account on one stock; CLI `forecasting picking-study --split dev|final`.
- Development 2007-2023: no rule passed. Momentum monthly +0.4 pts, quarterly -1.0,
  low volatility -3.2 (holding all 10: 12.5%/yr after tax).
- Final 2023-2026, all three run once for information: momentum +3.1 / +3.6 pts,
  low volatility -8.8. Not a confirmation: momentum did not beat holding over the 17
  development years. Best rate about 1.0% a month after tax. `results/picking/`.

### 2026-12-30, round 11: fresh-data check on 31 unseen sessions
- Tests written down first (`results/fresh_check/PLAN.md`), then 1-minute candles
  for 2026-11-13 -> 2026-12-29 downloaded (31 sessions, complete). Scored once with
  `--final` on rungs 1-3 (config `rv_fresh_2026_12.yaml` = rv_ladder with
  `holdout_sessions: 31`).
- 30min: `lgbm` 0.352 x naive, 0.964 x best rung 2 (p = 1e-5): **confirmed again**.
- next_session: `arma_logrv_mix` 0.713 x naive (p = 0.0001); 0.947 x `hist_mean`
  (p = 0.36): same direction, not significant on 310 forecasts.
- Paper Rs 1,000 rules: breakout -Rs 8.14, reversion -Rs 17.52 over 31 days, no day
  at 2%; equal-weight holding -0.24% before charges. Results: `results/fresh_check/`.

### 2026-11-23, round 10: a local model that explains the results
- The app's "Ask about the results" box runs a small language model on the Mac
  (Apple MLX, `--extra slm`), offline, loaded from the local Hugging Face cache.
  It sees only the project's computed results (README results section, round 9
  findings, the study's summary and per-account tables) plus a glossary, about
  5,000 tokens, cached once per model. Rules: quote numbers exactly, say when
  something is not covered, never predict prices or advise buying or selling.
- Compared Qwen3 4B Instruct (2.3 GB) and Qwen3 8B (4.6 GB), both 4-bit, on 12
  questions whose answers come from the result files
  (`forecasting/ui/explainer_eval.py`, `results/explainer/comparison.md`).
  - First runs (temperature 0.2): both invented precision (44.3% for 44%) and the
    8B misdefined "largest fall". A glossary and per-rule summary table fixed both.
    Answers varied run to run, so answers are now deterministic (temperature 0).
  - Final run: **8B right on 12 of 12, 4B on 10 of 12** (4B said the 30-minute
    forecast was not confirmed on the lockbox, and that the results do not explain
    the trend rule's loss). 8B: 1.8 s an answer, 6.3 GB peak; 4B: 1.1 s, 4.1 GB.
    Both declined advice and predictions every time. Default: 8B.
  - The automatic checks are pattern matches and passed one wrong 4B answer until
    tightened; every answer was also read by hand.

### 2026-11-23, round 9: invest / stay-out signals (written before any data is downloaded)
Goal from the owner: know when to be invested in shares and when not, judged by
profit **after brokerage, statutory charges and income tax**, with 2% as the
yardstick. Fixed now, before the long daily history is downloaded or looked at:

- **Instruments:** the 10 stocks, plus NIFTYBEES (an ETF that tracks the NIFTY 50:
  "the market as a whole"). Each is simulated as its own Rs 10 lakh account.
- **Data:** Kite daily candles, as far back as Kite has them (aim: 10+ years).
  **Lockbox: the last 3 years.** Everything earlier is development. Caveat: the
  most recent year overlaps the minute data already studied; the rules below are
  textbook ones, not tuned on it.
- **Timing:** a signal uses closes up to day t; the trade happens at day t+1's
  open. Delivery (CNC) charges from `configs/costs_delivery.yaml`.
- **Tax:** short-term gains (held <= 12 months) 20%, long-term 12.5% above
  Rs 1.25 lakh a financial year; losses set off as the Income Tax Act allows and
  carried forward 8 years; tax paid out of the account after each 31 March.
  Rates live in a config file marked "verify against the latest Budget".
- **Cash earns 0%** while out of the market (conservative for the rules).
  Dividends are not in Kite prices, for the rules or for buy and hold.
- **Rules (parameters fixed, nothing tuned):**
  - B: buy and hold (the benchmark).
  - T: trend. Invested while the close is above its 200-day average, else cash.
  - V: volatility. Invested unless the forecast of tomorrow's volatility (a
    HAR-style model on daily high/low/open/close variance, the daily cousin of
    the confirmed next-session model) is above its own past-year 80th percentile.
  - TV: invested only when T and V both say so.
  - Overlays on T, each judged separately: **take-profit**, sell once the gain
    is large enough to leave 2% after charges and tax; **stop-loss**, sell after
    a 2% fall from the entry price. After either, wait for T's next fresh entry.
- **Reported for every rule and instrument, after all costs and tax:** yearly
  return and its gap to buy and hold, share of months with a 2%+ gain, average
  profit per trade, worst year, largest fall from a peak, trades a year, time
  invested.
- **One finalist** is picked on development: the rule with the best development
  result under the pass rule below (ties: fewer trades). Only it is judged on the
  lockbox, once.
- **Pass rule (lockbox),** for NIFTYBEES and for at least 6 of the 10 stocks:
  either (a) yearly return at least 2 percentage points above buy and hold, or
  (b) yearly return within 1 point of buy and hold with the largest fall from a
  peak at least a third smaller. Anything else, including 2% a month, is
  reported but not claimed. Three lockbox years are few: a pass is a hint,
  not proof.
- Clarifications written after the download, before any rule was simulated:
  (b) "within 1 point" means *no more than* 1 point below buy and hold (a rule
  1.5 points above it must not fail). Weekend special sessions (Diwali muhurat,
  Budget Saturdays) are dropped. Today's tax rules are applied to every year, to
  judge the rules as they would work now. 4% cess is added to the tax.
  "Time invested" counts days holding shares at the close.
- **Data:** Kite daily candles 2005-01-03 -> 2026-11-23 for all 11 instruments
  (about 5,410 days each). Every move over 18% is a real event (2008, the May 2009
  election rally, INFY Apr 2013, SBIN Oct 2017, Mar 2020); no unadjusted splits.
- **Development (2007-02-13 -> 2023-11-23, after charges and tax, medians over the
  11 accounts):** buy and hold 11.9% a year, largest fall -59%. Trend 6.0% (-55%),
  volatility 6.3% (-57%), both 3.6% (-48%), trend + stop-loss 0.8%, trend +
  take-profit 0.1% (-22%: mostly in cash). Rules passing: volatility 1 of 10 stocks,
  every other rule 0; NIFTYBEES fails every rule.
  - Not a cost or code artefact: with zero charges and zero tax the trend rule still
    trails buy and hold by 2-9 points on most stocks (NIFTYBEES -2.3); charges add
    ~1-1.5, tax ~0.5-1.5. A separate vectorised calculation matches the simulator
    to 3 decimals. The trend rule dodged 2008 (+21 to +30 points) but sat out the
    2009 rebound (-34 on NIFTYBEES, -64 on INFY) and whipsawed in flat years.
- **Finalist:** volatility (the only rule with a pass). **Lockbox, opened once
  (2023-11-24 -> 2026-11-23): fails.** 0 of 10 stocks, NIFTYBEES no; -9.6 points a
  year against buy and hold (median), falls 7% deeper, 21 trades a year.
  `results/timing/development.md`, `results/timing/lockbox.md`.
- **The 2% question:** no rule and no buy-and-hold account averaged 2% a month
  after tax (buy and hold: 1.3% a month on average in development). Months with a
  2%+ after-tax gain: buy and hold 44% (development), 38% (lockbox); the rules
  fewer. Trades that ended 2%+ up after tax: rare for every rule.
- **Conclusion:** for these 10 large caps and NIFTYBEES, none of these textbook
  timing rules beat staying invested after charges and tax, in 17 years of
  development data or in the last 3 years. The app shows these results.

### 2026-11-16, round 8: a held basket instead of daily round trips
- New `forecasting papertrade-delivery` (`forecasting/trading/vol_managed.py`): the
  stocks are held overnight (delivery), sized by the next-session forecasts, and a
  stock is traded only when its weight is more than a band away from its target.
  - Forecast intraday RV -> close-to-close volatility with each stock's past ratio of
    close-to-close variance to intraday RV (about 1.1 to 1.8 here).
  - Inverse-volatility weights; basket volatility from those volatilities and the
    correlation of the last 60 sessions (shrunk halfway to its average); scaled to a
    10% a year target; never more than 1x invested, the rest in cash at 0%.
  - Whole shares, trades at the session's first price, Zerodha delivery charges
    (`configs/costs_delivery.yaml`: no brokerage, STT 0.1% each side, stamp duty
    0.015%, Rs 15.34 depository charge per stock sold) + 2 bps slippage per side.
  - Kite prices are split-adjusted: the largest overnight move in the year is 9%.
- **Development sessions** (148, 2026-02-06 -> 2026-09-11; the basket fell about 21%
  a year annualized over them). `results/run_kite/paper_trading_delivery.md`:
  - Costs: `arma_logrv_mix` with the 25% band trades 4.8x capital a year, about 18
    orders a month, for 1.0% a year in charges. The intraday version paid 26.6%.
  - Risk: realized volatility 10.6% against the 10% target; std of return / forecast
    volatility 1.12.
  - What the forecasts add: `hist_mean` (long-run average volatility, so an almost
    constant position) was invested the same on average (0.74 vs 0.73) but ran at
    12.1% volatility, worst day -2.8% (arma -2.2%), max drawdown -14.6% (arma
    -12.3%). The forecasts cost 0.7% a year more in charges.
  - Returns: all negative because the market fell. Sharpe is no better than buy and
    hold (-1.67 vs -1.40). There is no evidence here that sizing by volatility earns
    more; it only steadies the risk.
  - Band (`paper_trading_delivery_bands.md`, arma): 0% -> 3.9% a year in costs, 10% ->
    2.2%, 25% -> 1.0%, 50% -> 0.5%, with realized volatility between 10.4% and 10.9%
    for all four. Default 25%; 50% is the low-effort option (3 orders a month).
  - `nbeats_deep` has no forecast for its first 20 sessions and sat in cash while the
    market fell; its smaller loss is that, not skill. The report now flags it.
- **Check on the 40 lockbox sessions, fixed before running it.** These sessions were
  not used to design the strategy (the intraday version's results on them are known).
  The basket is run straight through from the development sessions, positions carried
  over. Model `arma_logrv_mix`, 10% target, 1x cap, 25% band; the 50% band and
  `hist_mean` are reported next to it. Pass if, over those 40 sessions:
  1. charges are below 2% a year, and
  2. realized volatility is within 0.7 to 1.3 x the target (40 sessions pin a
     volatility down to about +-11%, one standard error).
  Nothing is claimed about returns: 40 sessions cannot show them.
- **Result on those 40 sessions** (2026-09-15 -> 2026-11-12; the basket rose about 11%
  in them). `results/lockbox_kite/paper_trading_delivery.md`:
  - Check 1 passed: charges 0.98% a year (5.5x turnover, about 20 orders a month).
  - Check 2 passed: realized volatility 11.7%, 1.17 x the target.
  - 50% band: charges 0.07% a year, volatility 10.6%, about 1 order a month.
  - Not repeated: the gain over `hist_mean`. On these sessions `hist_mean` ran at 11.5%
    volatility with 0.73 invested, arma at 11.7% with 0.76. So whether the forecasts
    beat a fixed position of the same size is open (yes on 148 sessions, no on 40).
  - Returns, for the record only: arma +44.8% a year annualized, buy and hold +67.5%.
- All 188 sessions: arma -4.4% a year at 11.0% volatility, max drawdown -14.6%; buy
  and hold -2.2% at 15.2%, max drawdown -16.8%. The basket is long only, about three
  quarters invested, and earns what the stocks earn. The forecasts fix the cost
  problem and hold risk near a chosen level; they are not a source of profit.
- Realized volatility runs 6-17% above target and std of return / forecast volatility
  is about 1.1: days with large overnight gaps are fatter-tailed than the forecasts
  imply, and correlations on those days are higher than the trailing estimate.
- Open: earning from a volatility forecast needs an instrument that pays on
  volatility (options against implied volatility). That needs option-chain history,
  which the Kite historical API does not keep for expired contracts.

### 2026-11-15, round 7: lockbox
- Opened once, with the code and final set of commit 2bc461f: 40 sessions
  (2026-09-15 -> 2026-11-12), every model refit every 5 sessions on all earlier data.
  26,800 forecasts per model at 30 min, 400 at next session, nothing excluded.
  `results/lockbox_kite/results.md`.
- **Claim 1, 30min, `lgbm`: confirmed.** QLIKE 0.299 x naive (DM p=1e-06, better on
  10/10 symbols). Against rung 2: 0.946 x garch (the comparator picked on development
  data, p=4e-08) and 0.952 x ewma_hl1 (the best rung-2 model on the lockbox itself,
  p=0.005).
- **Claim 2, next_session, `arma_logrv_mix`: confirmed.** QLIKE 0.694 x naive
  (p=1e-07, 10/10 symbols) and 0.840 x seasonal_mean_5d, the best rung-1 model
  (p=0.0009).
- Not claimed, for the record:
  - Rung 3 at next session: lgbm 0.663 x naive, 0.956 x arma (p=0.35) and 0.995 x
    har_pooled (p=0.91): still no significant gain over rung 2.
  - Rung 4 fails on the lockbox too. 30min: chronos_tiny 1.18 x lgbm, nbeats_deep
    1.18 x, nbeats 1.25 x. Next session: chronos_tiny 0.99 x naive (no better than
    naive), nbeats_deep 1.17 x naive, nbeats 1.42 x naive (worse than naive).
  - Combinations: combo_opt 0.928 x lgbm at next session (p=0.18), 1.000 x at 30min:
    not significant.
- Size of the win in plain terms (lockbox): at 30 min lgbm's median volatility error
  is 31% (naive 40%) and 42% of its forecasts land within +-25% of what happened
  (naive 33%). At next session arma: 18% median error (naive 20%), 63% within +-25%
  (naive 57%).
- Paper trading on the lockbox (40 sessions, too few to read returns): every version
  loses 24-33% a year annualized, costs 25-30% a year. Risk control is again better
  with the better forecasts (std of return / forecast vol: combo_opt 1.07, har_pooled 1.08,
  arma 1.11, naive 1.18, nbeats 1.30).
- **This is the project's positive result:** on real NSE data, out of sample and on
  a lockbox used once, a boosted-tree model with volatility indicators forecasts
  30-minute realized variance better than every simpler model, and ARMA on log daily
  RV forecasts next-session variance better than the baselines. Deep and foundation
  models (at this size, with one year of data) do not help. The forecasts are useful
  for risk sizing, not as a source of intraday profit after costs.
- The lockbox is now spent for this data. New claims need new data (later sessions
  from `backfill-kite`), with a new lockbox.

### 2026-11-15, round 6: real data
- **First run on real Kite data** (2025-11-12 -> 2026-11-12, 248 sessions, RELIANCE,
  HDFCBANK, ICICIBANK, INFY, TCS, BHARTIARTL, SBIN, ITC, LT, KOTAKBANK). Three things
  had to be fixed before the numbers meant anything:
  1. *Crash.* Chronos was not installed (it is in the `foundation` extra), returned NaN
     everywhere, and the common-sample rule left zero rows to score. Models that
     forecast < 50% of targets are now listed as "not scored" instead.
  2. *Trading hours changed.* Every session from 2026-08-03 ends at 15:15, not 15:30
     (closing auction session). Those days were counted as "partial", which threw
     away a third of the next-session targets in development and would have thrown
     away all of them in the lockbox. Sessions now use the window they all share,
     09:15-15:15 (72 bars); `close_changes` in `nse_calendar.yaml` records the date.
     Cost: 15:15-15:30 held ~2% of a day's variance before the change. `validate`
     now warns when the newest sessions all stop early.
  3. *Forecast floor.* Naive forecast exactly zero twice in 88,698 (ITC did not move
     for 30 minutes on 2026-08-10). With the old floor (1e-6 of the median target)
     those two rows took naive's 30-min QLIKE from 1.3 to 10.0, so every model
     looked like "0.04 x naive". The floor is now 1e-3 of the median target (about
     the smallest RV a one-tick move allows).
- **Development results** (148 scored sessions, 2026-02-06 -> 2026-09-11; QLIKE vs
  naive; vs best lower rung, DM p):
  - 30min: lgbm 0.329 (0.950 x garch, p=2e-13): rung 3 passes. chronos_tiny 0.378
    (1.149 x lgbm), nbeats_deep 0.379 (1.150 x), nbeats 0.397 (1.206 x): rung 4
    does NOT pass. combo_opt 0.329 (0.999 x lgbm, p=0.68): no gain.
  - next_session: arma_logrv_mix 0.627 (0.866 x seasonal_mean_5d, p=0.0004): rung 2
    passes. lgbm 0.675 (1.076 x arma, p=0.02): rung 3 does NOT pass. chronos_tiny
    0.790, nbeats_deep 0.828, nbeats 1.025: rung 4 does NOT pass. combo_equal 0.619
    (0.987 x arma, p=0.48): no gain.
  - Same ranking as on synthetic data. Common sample: 85,758 (30min) and 1,280
    (next session) forecasts per model; the only exclusions are the first 20 scored
    sessions, where nbeats_deep (60-day lookback) has no forecast yet.
- **Paper trading** (long at the open, flat at the close, vol targeting): every
  version loses 32-46% a year; costs alone are 24-30% of capital a year and the
  open-to-close drift of these stocks was negative. Better forecasts still give
  better risk control (std of return / forecast vol: har 1.01-1.02, lgbm 1.05,
  naive 1.21). Daily intraday round trips are not a way to earn from this.
- **Final set for the lockbox, fixed before opening it** (last 40 sessions,
  2026-09-15 -> 2026-11-12, all after the trading-hours change):
  - 30min: `lgbm`. Claim: QLIKE below naive and below the best rung-2 model.
  - next_session: `arma_logrv_mix`. Claim: QLIKE below naive and below the best
    rung-1 model.
  - A claim is confirmed if the ratio is < 1 with DM p < 0.05. Rungs 4 and 5 are
    scored too, but nothing is claimed for them.

### 2026-11-12, round 5
- Rung 4: N-BEATS (4 blocks, width 64, lookback 30d, QLIKE loss, pooled across symbols).
  Runs torch in a persistent subprocess (spawn) to avoid macOS OpenMP conflict with lgbm.
  Synthetic dev results (QLIKE vs naive; vs best of rung 3, DM p):
  - 30min: nbeats 0.506 (1.23 x lgbm 0.412, p=2e-137): rung 4 does NOT pass.
  - next_session: nbeats 1.036 (1.61 x arma 0.644, p=2e-21): worse than naive.
  - Default params under-fit on synthetic: 30d lookback may be too short, 100 epochs
    too few, or the architecture not expressive enough for intraday patterns.
  - Chronos (zero-shot amazon/chronos-t5-tiny) registered but not benchmarked yet;
    needs network access to download ~32 MB weights on first run.
- Fixed macOS libomp conflict: lgbm and torch cannot share OpenMP in one process.
  Solution: torch subprocess pool (ProcessPoolExecutor, spawn context); lgbm runs
  in the main process, torch runs in a fresh child process for every fold.
  brew install libomp done; KMP_DUPLICATE_LIB_OK=TRUE also set as belt-and-suspenders.
- Real-data run still pending (kite-login requires owner at the terminal).
  When ready: `uv sync --extra kite --extra deep` then the three run-all commands.
- Next: run on real data; tune nbeats (longer lookback, more epochs) if real data
  shows promise, or move to Chronos / PatchTST.

### 2026-11-11, round 4
- Combinations (members: lgbm, garch, arma_logrv_mix, har_mix), synthetic dev:
  - 30min: combo_opt 0.412 = lgbm (1.00x, p=0.99); combo_equal 1.06x lgbm (worse).
  - next_session: both combos 0.638 vs arma 0.642 (0.99x, p=0.65/0.87): not significant.
  - Combinations do not pass the ladder rule here.
- Paper trading (vol targeting, intraday MIS, Rs 10 lakh):
  - Daily open-to-close round trips cost ~25-30% of capital per year (STT + slippage
    dominate): any intraday strategy needs >0.1%/day edge just to break even.
  - Better forecasts = modestly better risk control (std of return / forecast vol
    1.03-1.04 vs 1.11 for naive; worst day -0.87% vs -1.00% naive, -1.46% constant).
  - Sizing assumes perfectly correlated names, so realized vol is ~1/3 of target.
    Next: lower-turnover vol-managed basket (delivery, banded rebalancing) on real data.
- Built real-data tooling (Kite backfill/login, run-all). Loop paused until real data.

### 2026-11-11, round 3
- Indicator library (18 finite-window indicators, all lookahead-tested) and a pooled
  LightGBM model: HAR-like anchor x boosted correction, gamma objective (= QLIKE).
- Synthetic dev results (QLIKE vs naive; vs best of previous rung, DM p):
  - 30min: lgbm 0.412 (0.89 x garch, p~1e-100): rung 3 passes.
  - next_session: lgbm 0.663 (1.03 x arma_logrv_mix, p=0.21): rung 3 does NOT pass.
    Only ~1-2k daily training rows; not tuned further to avoid fitting the dev split.
- Next: forecast combinations (best daily + best intraday models), weights from past
  errors only.

### 2026-11-11, round 2
- GARCH(1,1) / GJR on de-seasonalized returns; ARMA(1,1) on log daily RV (with the
  same time-of-day + intraday-correction wrapper as HAR); previous-rung comparison.
- Synthetic dev results (QLIKE vs naive; vs best of rung 1, DM p):
  - 30min: garch 0.463 (0.727, p~1e-82), arma_logrv_mix 0.469, har_mix 0.474.
  - next_session: arma_logrv_mix 0.645 (0.922, p=0.0002); har_pooled 0.678 (0.969,
    p=0.21, not significant); garch 0.814 (worse than rung 1: intraday GARCH has no
    day-to-day memory).
- Rung 2 passes the ladder rule on both horizons. Next: rung 3 (indicators + LightGBM).

### 2026-11-11, round 1
- Added the lockbox (last 40 sessions) and the trial leaderboard.
- Synthetic data v2: added price jumps, surprise news days and a Tuesday expiry bump,
  so persistence-based models do not win by construction.
- Rung 2a on synthetic dev data:
  - 30min: `har_mix` 0.474 x naive QLIKE, `ewma_hl1` 0.486, best baseline 0.637.
  - next_session: `har_pooled` 0.678, best baseline (`seasonal_mean_5d`) 0.700.
- Next: GARCH family + ARIMA on log RV; add "vs previous rung" comparison.
