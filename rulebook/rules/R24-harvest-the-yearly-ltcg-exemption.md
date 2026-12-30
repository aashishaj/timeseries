---
id: R24
title: Use the yearly Rs 1.25 lakh long-term exemption (sell and buy back)
kind: decision
status: contradicted
status_since: 2026-12-30
claim: >-
  Holding all 10 stocks, but each March selling long-held shares whose gains fit in
  what is left of the yearly Rs 1.25 lakh long-term exemption and buying them back at
  the next open, ends with a higher after-tax value than plain holding, after the extra
  delivery charges.
tests:
  - date: 2026-12-30
    stage: development
    period: 2007-02-13 to 2023-11-23, Rs 10 lakh
    result: "Rs 74.71 lakh against 72.23 lakh (+Rs 2.49 lakh, +0.23 points a year); 16 harvests, Rs 18.8 lakh of gains realised tax-free, Rs 9,839 extra charges"
    verdict: pass
    evidence: [results/harvest/PLAN.md, results/harvest/results.md]
  - date: 2026-12-30
    stage: held-out
    period: 2023-11-24 to 2026-11-23, Rs 10 lakh
    result: "Rs 12.918 lakh against 12.950 lakh (-Rs 3,161); 2 harvests"
    verdict: fail
    evidence: results/harvest/results.md
next: >-
  Superseded in practice by R25 (no harvest in the 12 months before a planned sale),
  which must pass on the 40 Nifty 50 stocks not yet downloaded before it counts.
---

## Why it might work

It needs no forecast. Long-term gains up to Rs 1.25 lakh a financial year are taxed
at 0%; a year's exemption not used is lost. Selling and buying back raises the cost
price, so the same gain is not taxed later. The buy-back must be on the next trading
day: a same-day sell and buy-back nets out at the exchange and is treated as intraday.

## Analysis

- Over 17 years it saved about 13% of Rs 18.8 lakh of harvested gains in tax, for under
  Rs 10,000 of extra charges. The overnight buy-back gap happened to help (Rs -16,471
  paid less than received); it is a coin flip, not part of the edge.
- The 3-year loss is tax arithmetic, checked in `results/harvest/results.md`: the
  account is valued as if sold in November 2026, 8 months after the April 2026
  buy-back. Those shares' gains (Rs 88,060) were short-term, taxed at 20% with no
  exemption; plain holding had only long-term gains and used one more Rs 1.25 lakh
  exemption at the sale. The net tax saving shrank to about Rs 7,400, less than the
  Rs 2,612 of charges plus a Rs 7,490 unlucky overnight gap.

## Contradictions

Pass over 17 years, fail over 3. Resolution:

1. **Mistakes:** none. Without harvesting the account equals round 12's hold-all-10
   exactly (tested); the gains split at the end explains the difference to the rupee
   level.
2. **Noise:** the overnight gap (Rs +7,490) decided the sign, but the size of the
   saving was small because of point 3.
3. **Condition:** harvesting backfires when the holding is sold within 12 months of a
   buy-back. That is known in advance (a person knows when they plan to sell), so it is
   a fair condition, written as a new card, R25. With it, both periods gain (+Rs 2.39
   lakh and +Rs 18,120), but that was found after seeing these results, so it proves
   nothing until tested on other data.
4. **Decision:** R24 as written is contradicted; R25 goes to the 40-stock test.

## Verdict

**Works over long horizons, and it is small:** about a quarter of a point a year on
Rs 10 lakh, less on larger accounts (the exemption is a fixed rupee amount). Do not do
it in the 12 months before you expect to sell. Tax rules change; check with a tax
professional before acting on it.
