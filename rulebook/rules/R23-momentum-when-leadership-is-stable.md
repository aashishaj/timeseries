---
id: R23
title: Momentum works only when the same stocks keep leading
kind: decision
status: proposed
status_since: 2026-12-30
claim: >-
  Quarterly momentum (R22's three-calendar average) beats holding all 10 in quarters
  that start with a stable ranking (rank correlation of 12-1 month returns now against
  6 months ago at least 0.5), and does not beat it otherwise.
tests: []
next: >-
  Compute the ranking stability at every quarter end in R22's forward record, written
  before the quarter starts. Judge once with R22 in January 2030, on those quarters
  only. The 0.5 threshold is fixed now and must not be tuned on old data.
---

## Why

R20's 2021-2026 win came from four stocks that led for years. If momentum needs that,
the stability of the ranking should tell in advance when to use it. This idea came from
looking at old data, so old data cannot test it.

## Evidence since this card was written

On 24 other stocks momentum *lost* in 2021-2026 (-2.8 points a year against holding)
and won in 2007-2020 (+3.5). The pattern this card was built on did not repeat on
other stocks. The card stays only because recording it forward costs nothing; expect
it to fail.


## Verdict

Not tested. A condition found by looking backwards usually disappears going forward;
this card exists to find out honestly.
