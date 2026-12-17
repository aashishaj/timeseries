# Breaking the project safely: first resilience campaign

## Outcome

The initial 40 adversarial checks produced **18 failures and 22 passes**. These
were multiple cases across three main contract gaps, not 18 independent financial
bugs. The fixes reject invalid experiments, corrupt bar timelines, and ambiguous
scoring inputs. The original LightGBM remains the default.

The expanded campaign has 43 checks. The focused regression suite has 87 checks,
including the original engine, evaluator and resampling tests. Machine-readable
evidence is in `before.xml`, `after.xml`, and `full-suite.xml` next to this report.
The final full suite passed **302 tests**; repository-wide lint and formatting
checks passed. The XML failures in `before.xml` are intentionally preserved evidence
of the original weaknesses, not unresolved failures in the current code.

## What we attacked and changed

| Attack | Observed before | Behavior after |
|---|---|---|
| Misspell a rolling-window setting | Silently used an expanding window | Reject the unknown setting |
| Negative rolling length or holdout; fractional/boolean training sizes | Invalid configuration accepted; later slicing could be wrong or crash | Reject at configuration construction |
| Negative/zero stride or fractional horizon | Empty/invalid origins or incidental division error | Clear validation error before forecasting |
| Move a bar's availability time into the future | Panel still passed validation; positional history could expose unavailable bars | Require bar end to equal start plus duration |
| Remove timestamp timezone | Panel still passed | Require timezone-aware, nonmissing timestamps |
| Corrupt one symbol's session or slot | Panel still passed | Validate every symbol, not just the first symbol's slot |
| Insert a gap in the bar grid | Panel still passed | Require regular intraday time steps and complete session blocks |
| Supply an empty symbol universe | Division by zero | Explicit panel-contract error |
| Duplicate a forecast with a wildly different value | Scoring silently averaged the duplicate | Reject duplicates in evaluation and dashboard accuracy |
| Give two models different target missingness | Scoring skipped the disagreement | Require agreement on values and missingness |
| Use a sparse universe/origin grid | Pivot invented absent observations and counted exclusions | Preserve only observed keys |
| Supply an infinite prediction to the accuracy summary | It could enter the positive-forecast sample | Exclude it from the common sample |

The original saved feature experiment was re-scored after the fixes. QLIKE, MSE,
sample counts, exclusions and DM p-values remain unchanged for all six models.
These fixes improve reliability, not forecasting skill.

## What already held up

- Twenty seeded random price paths with varying slippage preserved whole-share
  quantities, nonnegative cash, equal entry/exit quantity and exact accounting
  reconciliation. These are synthetic invariants, not market evidence.
- Existing future-poisoning tests check that later prices cannot change earlier
  forecasts or orders. Deliberately leaky features test the leakage detector itself.
- Existing tests exercise missing/duplicate candles, impossible OHLC, unaffordable
  entry gaps, zero-volume executions and failed exits.
- Existing ledger tests cover duplicate recording, source revisions, code changes
  and transactional rollback. Tests use temporary ledgers, not the user's account.
- Existing local UI tests check action-token and login-callback protections.

## Controlled cost stress

A synthetic breakout buys and later sells at the same reference price, with a
₹1,000 account. This isolates transaction costs, not predictive ability. The
scenario uses the project's configured fee assumptions; it is not a current
broker contract-note verification.

| Slippage per side | Net P&L | Closing equity |
|---|---:|---:|
| 0 bps | -₹1.040 | ₹998.960 |
| 5 bps | -₹1.949 | ₹998.051 |
| 20 bps | -₹4.676 | ₹995.324 |
| 100 bps | -₹19.210 | ₹980.790 |

Unrounded outputs are saved in `cost_stress.csv`. Do not generalize monotonic
P&L to all strategies: changing costs can change order size or exit timing.

## The repeatable improvement loop

1. **State one invariant or hypothesis.** For example, "future data cannot change
   an earlier forecast" or "sector context reduces development QLIKE."
2. **Make a reproducible counterexample.** Save the seed, corrupt input, or frozen
   experiment configuration. Confirm that the test fails before changing code.
3. **Make the smallest fix or model change.** Preserve valid behavior and record
   the new case as a regression test.
4. **Run the gates below.** Correctness failures block further comparisons.
5. **Measure improvement against the unchanged baseline.** For models, compare
   common samples, stocks and time blocks, costs and uncertainty. Keep unsuccessful
   experiments. Our earlier feature additions did not justify promotion.
6. **Confirm model changes on genuinely unseen sessions.** The old lockbox was
   previously examined. Historical re-analysis is exploratory, even with new code.

### Commands from the repository root

```sh
# Fast adversarial checks; no live orders or real ledger writes.
uv run pytest forecasting/tests/test_resilience.py -q

# Full regression gates (localhost access needed by UI/login tests).
uv run ruff check .
uv run ruff format --check .
uv run pytest -q --junitxml=results/resilience/full-suite.xml

# Separate forecasting-skill experiment, on development data only.
uv run forecasting backtest --config forecasting/configs/rv_features.yaml \
  --data-root data/kite --out results/rv_features \
  --leaderboard results/rv_features/leaderboard.csv
uv run python -m forecasting.backtest.ablation results/rv_features
```

The existing CI workflow runs the full pytest suite, so the new adversarial cases
are included automatically on future runs. No CI run or remote push was performed
as part of this local campaign.

## Next campaigns, in priority order

| Campaign | Failure to expose | Evidence needed before promotion |
|---|---|---|
| Point-in-time data | Revised prices, splits, stale or late candles, calendar mismatch | Known fixtures with explicit publication/availability times |
| Model robustness | Regime changes, missing peers, sensitivity to random seeds and training periods | Predeclared comparisons across time blocks; no test-period tuning |
| Execution realism | Delayed fills, spread widening, partial fills, correlated outages | Quote/execution observations and reconciled scenario tests |
| Statistical false positives | Apparent gains on shuffled labels or repeated searches | Dependence-preserving negative controls and tracked experiment count |
| Operational recovery | Process crash, disk-full or interrupted ledger writes | Fault injection against disposable accounts and recovery checks |

These next campaigns are proposals, not completed checks. Passing the current
suite does not establish profitability, broker execution fidelity, or protection
against every real-world outage. We have strengthened tested contracts while
keeping those claims separate.
