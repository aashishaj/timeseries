# Which stocks to hold: results (2026-12-30)

Rules, periods and pass mark were written down first: [PLAN.md](PLAN.md). One Rs 10 lakh
account per rule, after Zerodha delivery charges, slippage and capital-gains tax,
valued as if everything were sold at the end. Dividends are not included. Full tables:
[development.md](development.md), [final.md](final.md).

## Development years, 2007-02-13 to 2023-11-23: no rule passed

| Rule | Yearly return after tax | vs holding all 10 | Largest fall | Trades a year |
|---|---:|---:|---:|---:|
| Momentum, monthly | 12.9% | +0.4 pts | -61.8% | 8.6 |
| Momentum, quarterly | 11.5% | -1.0 pts | -62.2% | 4.6 |
| Lowest forecast volatility, quarterly | 9.3% | -3.2 pts | -51.6% | 6.0 |
| *Hold all 10 stocks* | *12.5%* | | *-58.6%* | |
| *Hold NIFTYBEES* | *9.8%* | *-2.7 pts* | *-56.4%* | |

A pass needed +2 points, or at most 1 point less with a largest fall no more than 2/3
as deep. Monthly momentum earned about the same as holding all 10, with a deeper fall
and Rs 11 lakh of tax along the way. The low-volatility rule fell less (-52% against
-59%), but not enough to make up for 3.2 points a year less.

## Final years, 2023-11-24 to 2026-11-23: run once, for information only

Because no rule passed on development, the plan said to run all three once on the
final years for information, and to confirm nothing.

| Rule | Yearly return after tax | vs holding all 10 | Largest fall | Trades a year |
|---|---:|---:|---:|---:|
| Momentum, monthly | 12.1% | +3.1 pts | -13.6% | 8.3 |
| Momentum, quarterly | 12.6% | +3.6 pts | -14.0% | 5.0 |
| Lowest forecast volatility, quarterly | 0.2% | -8.8 pts | -36.6% | 7.3 |
| *Hold all 10 stocks* | *9.0%* | | *-16.1%* | |
| *Hold NIFTYBEES* | *8.1%* | *-0.9 pts* | *-13.1%* | |

Momentum did better than holding over these three years, but it did not over the 17
years before them. Three good years after seventeen ordinary ones are not evidence of
a reliable edge: they could be luck, or a period that suited the rule. The
low-volatility rule did badly.

## Against the 2% and 5% a month goal

The best rule in either period grew at about 1.0% a month after tax, the same as
holding all 10. No rule came near 2% a month over a period, and 5% is far out of
reach. Single months of +2% or more happened in 3 to 4 months out of 10 for every
rule and benchmark, and +5% in 1 month out of 5 to 7; the falls in other months meant
they never added up to 2% a month.

## Checks

- The several-stock account gives the same values, day by day, as round 9's
  single-stock account on one stock (`forecasting/tests/test_picking.py`).
- Holding all 10, by hand: 13.3% a year before charges and tax, 12.5% after the
  final sale's STT and long-term tax; the simulator gives 12.5%.
- Picks use only past closes (tested by changing every later price).
- The 10 stocks are today's large companies (survivorship): holding them since 2007
  looks better than an investor in 2007 could have expected, and so do rules picking
  among them.

## What would show more

- A forward test: freeze momentum (quarterly, fewer trades) now and record what it
  picks each quarter, without trading, then compare with holding all 10 after a few
  years.
- More stocks, and the large companies as they were at each date, to remove the
  survivorship flattery. Kite does not provide past index members.
