---
id: R17
title: Rs 1,000 account, opening-range breakout
kind: decision
status: rejected
status_since: 2026-12-30
claim: >-
  With Rs 1,000, whole shares and no borrowing, buying when a stock breaks above its
  first-15-minute range (target 2%, stop 1%, out by the close) makes 2% of opening
  equity a day after charges and a 31.2% tax reserve, or at least makes money.
tests:
  - date: 2026-12-06
    stage: development
    period: 2025-11-12 to 2026-11-12 (stopped at an unscorable day after 108 sessions)
    result: "Rs 855.36 (-14.5%); 1 day at 2%; largest fall -16.1%"
    verdict: fail
    evidence: [results/paper/research/README.md, results/paper/recent/README.md, results/paper/stress/README.md, results/paper/overhead/README.md]
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29, 31 sessions
    result: "Rs 991.86 (-0.8%); 0 days at 2%; charges Rs 20.65 were more than the loss"
    verdict: fail
    evidence: results/fresh_check/README.md
next: None.
---

## Analysis

- Other development scenarios: 2026-04-23 to 2026-11-12, Rs 795.37; with 20 bps
  slippage Rs 628.90; with Rs 23.81 a day of data and account costs, Rs 3.07.
- Even with perfect hindsight, 2% net was possible on 6 of 247 days (Rs 1,000, whole
  shares, one round trip a day). The target is out of reach before any rule is tried.
- At Rs 1,000, the Kite data plan (listed at Rs 500 a month) is half the account
  every month.

## Verdict

**Rejected, and the experiment itself is the problem.** Rs 1,000 measures costs,
not skill. A 2% daily target is not a goal any rule can meet.
