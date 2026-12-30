# Which stocks to hold: plan written before any picking rule was run

Written 2026-12-30, before any stock-picking rule below was simulated. The rules,
periods and pass mark do not change after results are seen. Any change is added at
the end with the reason.

What had been looked at before this plan: the invest / stay-out study (round 9)
ran buy and hold and timing rules on each stock separately, for both periods below,
and earlier today each stock's long-run growth and best 3-year run were computed to
answer a question about monthly returns. No rule that chooses between stocks has been
run on this data.

## The question

The earlier study asked *when* to be invested in a stock. This one asks *which* of the
10 stocks to hold, judged after Zerodha delivery charges, slippage and Indian
capital-gains tax, against simply holding all 10.

## Data and account

- Daily prices from Kite, 2005-01-03 to 2026-11-23 (`data/kite_daily`, split-adjusted),
  for RELIANCE, HDFCBANK, ICICIBANK, INFY, TCS, BHARTIARTL, SBIN, ITC, LT, KOTAKBANK;
  NIFTYBEES for context. Weekend special sessions dropped, as before.
- One Rs 10 lakh account. Whole shares, long only, no borrowing; cash earns nothing;
  dividends are not included (for any rule or benchmark).
- Charges: `forecasting/configs/costs_delivery.yaml` (STT 0.1% each side, stamp duty,
  exchange and SEBI fees, GST, DP charge per stock sold, 2 bps slippage).
- Tax: `forecasting/configs/taxes.yaml`, the same ledger as round 9: 20% short-term,
  12.5% long-term above Rs 1.25 lakh a year, 4% cess, set-off and 8-year carry-forward
  under the Income Tax Act, paid on the first trading day after 31 March. If cash is
  short, shares of the largest holding are sold to pay it.
- Value: what the account is worth each evening if everything were sold at the close
  and the year's tax paid (after-tax walk-away value), as in round 9.

## Periods (the same as round 9)

- Development: 2007-02-13 to 2023-11-23.
- Final: 2023-11-24 to 2026-11-23. Run once, after the finalist is chosen on
  development. This period was used for round 9's buy and hold numbers, so it is held
  out from these rules but not unseen in every sense.

## Rules

Each rule picks 3 of the 10 stocks at a month-end close and trades at the next open.
At each rebalance, a stock that leaves the pick is sold in full; a stock that stays is
left as it is (no trimming, to keep charges and short-term tax down); the cash is split
equally between the stocks that enter. At the start of a period the account buys the
rule's latest pick, in equal amounts.

| Rule | Picks the 3 stocks with | Rebalanced |
|---|---|---|
| `MOM-M` | the highest return from 12 months ago to 1 month ago (momentum) | every month |
| `MOM-Q` | the same momentum ranking | every quarter (end of Mar, Jun, Sep, Dec) |
| `LOWVOL-Q` | the lowest forecast volatility: round 9's HAR forecast of the next day's variance, made at that close | every quarter |

Benchmarks (not candidates):

- `B10`: Rs 1 lakh in each of the 10 stocks on the first day, held to the end.
- `NIFTY`: Rs 10 lakh in NIFTYBEES on the first day, held to the end.

Why these: momentum is the best-documented pattern for choosing between stocks;
monthly versus quarterly shows how much trading costs; the low-volatility rule uses the
one thing this project has shown it can forecast.

## Pass mark (the same as round 9, against B10)

A rule passes if, over the period, its after-tax yearly return is

- (a) at least 2 points above `B10`, or
- (b) no more than 1 point below `B10`, with a largest fall no more than 2/3 as deep.

The finalist is the rule with the highest after-tax yearly return among those passing
on development. The final period is then run once for the finalist and the
benchmarks. If no rule passes on development, the final period is still run once for
all three rules, for information only, and nothing is confirmed.

Also reported for the owner's goal (not pass marks): the yearly return as a monthly
rate, the share of months up 2% or more and 5% or more after tax, the largest fall,
charges and tax paid, and trades a year.

## Known limits, stated before the results

- **Survivorship:** the 10 stocks are today's large companies. Holding them since 2007
  looks better than an investor in 2007 could have expected, and a rule picking among
  them inherits that. A fair test would use the large companies as they were at each
  date; Kite does not provide past index members.
- 10 stocks is a small choice set; 3 picks are concentrated (more ups and downs).
- One path per rule: a pass is evidence, not proof.

## Changes after results were seen

None. One fix before any real-data run, found by the new tests: the quarterly
momentum rule first measured momentum on quarter ends only (12 quarters back to 1
quarter back, not 12 months back to 1 month back). It was fixed to match this plan,
with a test that the quarterly picks equal the monthly picks on quarter ends, before
`picking-study` was first run on real prices. Results: [README.md](README.md).
