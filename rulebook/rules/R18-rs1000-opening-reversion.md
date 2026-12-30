---
id: R18
title: Rs 1,000 account, opening-range reversion
kind: decision
status: rejected
status_since: 2026-12-30
claim: >-
  With Rs 1,000, buying when a stock falls below its first-15-minute range (betting
  on a bounce; target 2%, stop 1%, out by the close) makes money after charges and
  the tax reserve.
tests:
  - date: 2026-12-06
    stage: development
    period: 2025-11-12 to 2026-11-12 (stopped at an unscorable day after 108 sessions)
    result: "Rs 851.83 (-14.8%); 1 day at 2%"
    verdict: fail
    evidence: [results/paper/research/README.md, results/paper/recent/README.md]
  - date: 2026-12-30
    stage: fresh
    period: 2026-11-13 to 2026-12-29, 31 sessions
    result: "Rs 982.48 (-1.75%); 0 days at 2%; charges Rs 23.18"
    verdict: fail
    evidence: results/fresh_check/README.md
next: None.
---

## Analysis

Other development scenarios: from 2026-04-23 Rs 773.82; 20 bps slippage Rs 610.36;
with daily costs Rs 23.68. The breakout and its exact opposite both lose about the
same: neither direction has an edge; both pay charges.

## Verdict

**Rejected.** When a rule and its mirror image both lose by the cost, the rule is
noise and the loss is the charges.
