# The 40-stock test: plan written before their prices were downloaded

Written 2026-12-30. No price of these 40 stocks had been downloaded or looked at by
this project when this plan was written. Rules, periods and pass marks below do not
change after the data arrives; any change is added at the end with the reason.

## Why

Every decision rule in the rule book was built and judged on the same 10 stocks, and
almost every price of those 10 has now been looked at. The other 40 members of the
NIFTY 50 are data no rule has seen: a rule that captured something real about large
Indian stocks should work on them too. A rule that only fitted the 10 should not.

## Data

- The 40 stocks in `forecasting/configs/nifty50_others.yaml` (today's NIFTY 50 minus
  the project's 10; NSE Indices list fetched 2026-12-30).
- Kite daily candles from 2005-01-01 (or listing) to **2026-12-29**, into
  `data/kite_daily_n50/` with the same downloader as round 9. Weekend special
  sessions dropped, as before.
- **Data check before any rule is run:** every daily move over 35% is listed. A stock
  whose largest moves are not real events (an unadjusted split, bonus or demerger)
  is left out, and the reason written here. Nothing else is left out for its results.

## Account, charges, tax

Exactly as rounds 9 and 12: Rs 10 lakh accounts, whole shares, next-open execution,
Zerodha delivery charges and 2 bps slippage (`costs_delivery.yaml`), the round 9 tax
ledger with today's rules, after-tax walk-away value, cash at 0%, no dividends.

## Test A: the timing rules (R12-R16), one stock at a time

- Each stock is its own Rs 10 lakh account, from the first day all of its signals are
  ready (about 1.5 years after its first price) to 2026-12-29. Stocks with fewer than
  3 years left after that are left out of Test A.
- Rules exactly as round 9: trend (R12), volatility filter (R13), both (R14), trend +
  2% take-profit (R15), trend + 2% stop-loss (R16), each against that stock's own buy
  and hold.
- A rule passes for a stock under round 9's mark: yearly return at least 2 points above
  buy and hold, or no more than 1 point below with a largest fall at least a third
  smaller.
- **A rule passes Test A if it passes for at least 60% of the eligible stocks** (round 9
  needed 6 of 10).

## Test B: the stock-picking rules (R19-R21)

- Stocks with prices from 2006-01-31 or earlier (enough history to start on
  2007-02-13, like round 12). One Rs 10 lakh account per rule, 2007-02-13 to
  2026-12-29.
- Rules exactly as round 12, except the number of picks: **30% of the eligible stocks,
  rounded to the nearest whole number** (3 of 10 in round 12). Momentum monthly (R19),
  momentum quarterly on calendar quarter ends (R20), lowest forecast volatility
  quarterly (R21).
- Benchmark: equal amounts in every eligible stock on the first day, held to the end.
- Pass mark as round 12: yearly return at least 2 points above the benchmark, or no
  more than 1 point below with a largest fall no more than 2/3 as deep.
- Reported for information, not as a test: 2007-2020 and 2021-2026 separately, and
  momentum on the other two quarter-end calendars (R20's analysis).

## Test C: the tax rule R25

- The Test B benchmark account (all eligible stocks, equal amounts, held), with and
  without R25: harvest on the last trading day of March and buy back at the next open,
  never in the 12 months before the planned sale, which is the last day of the period.
- Two periods, each from cash: 2007-02-13 to 2026-12-29, and 2023-12-29 to 2026-12-29.
- **R25 passes if its after-tax walk-away value is higher than plain holding in both.**

## Fact check: R09

Holding the Test B benchmark: reported as a monthly rate after tax, with the share of
months up 2%+ and 5%+. R09 holds if the benchmark grew no more than about 1.5% a month
over 2007-2026 and no rule averaged 2% a month.

## Known limits

- **Survivorship, worse than before:** these are today's 50 largest companies; some
  were small in 2007, and the companies that dropped out of the index are missing. Buy
  and hold and momentum both look better than an investor could have expected in real
  time. Rules that sell (timing) are compared against that flattered buy and hold.
- Stocks that listed late or changed their trading symbol may have short histories in
  Kite; they drop out of Test B and possibly Test A, as fixed above.
- One run per rule; a pass is evidence, not proof.

## Changes after the data arrived

Data check (written before any rule was run on these stocks):

- Downloaded 2026-12-30 from 12:07 IST (plan saved 12:06:56): all 40 stocks, 2005-01-03
  or listing to 2026-12-29.
- **BAJFINANCE left out:** 17 daily moves of exactly +100% or -50%, alternating, in
  2005-2009 (for example +100% on 2008-12-19, -50% on 2008-12-22, +100% on 2008-12-23).
  Not trading: broken or unadjusted records.
- **ADANIENT left out:** -42% on 2015-06-03, from 183 to 106, staying at the new level,
  with an impossible opening price of 556 that day: a demerger Kite has not adjusted for.
  Holding it would show a loss that a shareholder did not have (they received the
  demerged shares).
- **TMPV kept:** its +36% (2019-10-25 to 2019-10-29) is two real days (+16% in the Diwali
  session, +17% the next day) joined when the weekend session is dropped. Its
  2025-10-14 demerger shows -13%, under the 35% line and therefore kept; it is probably
  partly an adjustment artefact and could understate its buy and hold by a few points
  over that year.
- 38 stocks remain. Test A: 37 (JIOFIN has under 3 years after its signals are ready).
  Test B and C: the 24 with prices from 2005 (TECHM starts 2006-08-28, after the
  2006-01-31 cut; ADANIPORTS, BAJAJ-AUTO, BAJAJFINSV, COALINDIA, NESTLEIND, POWERGRID
  start 2007 or later in Kite; the rest listed later). 30% of 24 = 7 picks.
