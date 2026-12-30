---
id: R20
title: Hold the 3 strongest stocks, rebalanced quarterly
kind: decision
status: rejected
status_since: 2026-12-30
claim: >-
  As R19, but rebalanced only at the end of March, June, September and December.
tests:
  - date: 2026-12-30
    stage: development
    period: 2007-02-13 to 2023-11-23, Rs 10 lakh
    result: "11.5% a year against 12.5% (-1.0 points); largest fall -62.2% against -58.6%"
    verdict: fail
    evidence: [results/picking/PLAN.md, results/picking/development.md]
  - date: 2026-12-30
    stage: held-out
    period: "2023-11-24 to 2026-11-23 (run for information: development had failed)"
    result: "12.6% a year against 9.0% (+3.6 points); largest fall -14.0% against -16.1%"
    verdict: info
    evidence: results/picking/final.md
  - date: 2026-12-30
    stage: fresh
    period: "38 NIFTY 50 stocks outside the 10, never seen by any rule; 24 stocks, 7 picks, 2007-02-13 to 2026-12-29"
    result: "19.6% a year against 17.9% (+1.7 points, 2 needed); largest fall -55.0% against -52.1%"
    verdict: fail
    evidence: [results/wide/PLAN.md, results/wide/results.md]
next: See R22 (forward record) and R23 (the condition it may need).
---

## Analysis

From `results/picking/momentum_analysis.md` (explanation on data already seen):

- **Year by year it is a coin flip:** it beat holding all 10 in 9 of 19 years. Wins
  cluster in 2021-2026 (6 of 6 years); before that 3 of 13.
- **Not explained by up or down markets:** the correlation between its yearly gap and
  the market's year is +0.08.
- **Very sensitive to arbitrary choices:** with 2-5 picks and the three possible sets of
  quarter-end months, 2007-2020 gaps range from -6.1 to +2.7 points a year. The
  Jan/Apr/Jul/Oct calendar beats holding in both eras for 3, 4 and 5 picks, and
  Feb/May/Aug/Nov loses in both. A rule whose result depends on which month the
  calendar starts is mostly measuring luck. Picking the Jan/Apr/Jul/Oct version
  now would be choosing the winner after the race.
- **It lost even before charges and tax** in 2007-2020 (11.9% against 14.3% a year).
  Charges and tax take 2.1-2.5 points a year from it, against about 1 point from
  holding.
- **The recent win came from four stocks that trended for years:** SBIN, BHARTIARTL,
  LT and ICICIBANK (21-28% a year each in 2021-2026), held 42-62% of quarters, while
  IT and private banks went flat. In 2007-2020 leadership kept changing, and the rule
  kept buying last year's leader near its top.

## On 24 other stocks (2026-12-30)

7 of 24 picks, 2007-2026: +1.7 points a year against holding all 24, with a deeper
largest fall (-55% against -52%). The other two quarter-end calendars: +1.0 and +0.1.
So momentum was slightly ahead on every calendar, but never by the 2 points needed.
By era (information only) it was the **opposite of the 10 stocks:** +3.5 points in
2007-2020, -2.8 in 2021-2026. The "it works since 2021" pattern did not carry over to
other stocks: it was a feature of those 10, not of the market.


## Contradictions

Development says no, the last 3 years say yes. Resolution, following the rule book:

1. **Mistakes:** none found. The several-stock account matches the tested single-stock
   account exactly; the hold-all-10 result matches a hand calculation (12.5%).
2. **Noise:** the year-by-year spread and the ±6-point swing from the calendar alone
   are as large as the effect, so three good years are within normal luck.
3. **Condition:** momentum did well when a few stocks led for years. That can be
   measured at the time (how stable the ranking is), so it becomes a new rule, R23,
   to be tested only on data that comes later.
4. **Decision:** rejected as a rule to follow now. A forward record (R22) costs nothing
   and will show, in about 3 years, whether the 2021+ pattern continues.

## Verdict

**Rejected, now on 34 stocks.** On other stocks it is a small, unreliable plus (0 to 2 points a year, deeper falls); on the 10 it was a coin flip. Not enough to pay for the extra risk and tax. Survivorship also
flatters it: these are today's winners, and momentum among known winners looks better
than it could have in real time.
