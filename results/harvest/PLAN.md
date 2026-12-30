# Using the yearly long-term exemption (rule book R24): plan written before running

Written 2026-12-30, before the rule below was simulated. Nothing changes after the
results are seen; any change is added at the end with the reason.

## The rule

Start as "hold all 10" (`B10` in `results/picking/`): Rs 1 lakh in each of the 10
stocks on the first day, held to the end. Add one thing:

- On the **last trading day of March** each year (still inside the financial year),
  if fewer than Rs 1.25 lakh of long-term gains have been realised so far that year,
  sell, at that day's open, shares from lots held for more than 12 months, oldest lots
  first, across all stocks, stopping before the realised long-term gain would pass
  Rs 1.25 lakh. Only lots with a gain are sold.
- At the **open of the next trading day** (in April), buy back the same number of
  shares of each stock sold. If the cash is short because the price rose, buy as many
  whole shares as the cash allows.

Not the same day: selling holdings and buying the same shares back on the same day
nets out at the exchange and is treated as an intraday trade, so the cost price would
not reset. The next-day buy-back carries one day of price risk, up or down.

## Account, charges, tax, value

As in round 12 (`results/picking/PLAN.md`): Rs 10 lakh, whole shares, delivery
charges from `forecasting/configs/costs_delivery.yaml` on every sale and buy-back
(STT 0.1% each side, stamp duty, DP charge per stock sold, 2 bps slippage), the round 9
tax ledger, after-tax walk-away value. Dividends are not included.

## Periods

The same two periods as rounds 9 and 12: 2007-02-13 to 2023-11-23 and 2023-11-24 to
2026-11-23, each starting from cash. Both are run at once: this rule needs no forecast
and was not tuned on either period, so there is no finalist to pick.

## Pass mark

The rule passes in a period if its final after-tax walk-away value is higher than
plain `B10`'s. Reported: the gain in rupees and in yearly return, tax saved, extra
charges, and the effect of the one-day buy-back gap.

## Known limits

- Today's tax rules are applied to every year (as in round 9); the exemption was
  Rs 1 lakh until July 2024 and long-term gains on shares were untaxed before
  April 2018. This tests the rule as it would work now, not what happened.
- Shares bought back in April are short-term the next March (under 12 months), so a
  harvested lot can only be harvested again every other year.
- Whether this is fully allowed for a particular person is a question for a tax
  professional; this test only measures the arithmetic.

## Changes after results were seen

None to the test. After the results, an explanation table was added to `results.md`
(gains left at the end, and the same rule without harvesting in the last 12 months).
That variant is rule book R25; it was then tested on 24 other stocks in
`results/wide/`.
