---
id: R22
title: Momentum, recorded forward from 2027 (no trading)
kind: decision
status: proposed
status_since: 2026-12-30
claim: >-
  From the end of 2026, quarterly momentum (the 3 strongest of the 10 stocks, 12
  months to 1 month), run as three accounts started on the three quarter-end calendars
  and averaged so no calendar is favoured, beats holding all 10 after delivery charges
  and tax by 2+ points a year over the 3 years to the end of 2029.
tests: []
next: >-
  Recorder built (forecasting/picking/forward.py): each month end's picks go to
  results/forward/momentum_ledger.csv after every Daily prices download in the app.
  Judge once, in January 2030, exactly as results/forward/README.md says.
---

## Why test it this way

R20's analysis showed the calendar alone moves the result by up to 6 points a year.
Averaging the three calendars removes that luck. Recording picks before the next open
makes it a live test: nobody can choose after the fact.

## Verdict

Not tested. Expect it to fail; that would close the momentum question for these
stocks.
