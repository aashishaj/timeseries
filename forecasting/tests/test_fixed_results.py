"""Fixed-result check: a small fixed-seed backtest must keep producing the same scores.

Every other test checks a property (no lookahead, shapes, edge cases). This one fails
when the numbers themselves move, so a change that quietly alters a model, the walk-
forward split or the scoring shows up here even if every property still holds.

If a change is meant to move the numbers, regenerate the snapshot and commit it with
the change, saying why in the commit message:

    FORECASTING_UPDATE_FIXED_RESULTS=1 uv run pytest forecasting/tests/test_fixed_results.py
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from forecasting.backtest.engine import Horizon, WalkForward, run_walk_forward
from forecasting.backtest.evaluate import evaluate
from forecasting.models import build_model
from forecasting.tests.conftest import make_toy_panel

SNAPSHOT = Path(__file__).with_name("fixed_results.json")
UPDATE = os.environ.get("FORECASTING_UPDATE_FIXED_RESULTS") == "1"

HORIZONS = {
    "h3": Horizon("h3", 3, "intraday"),
    "day": Horizon("day", 12, "session_open"),
}
MODELS = [
    ("naive", "random_walk", {}),
    ("hist_mean", "historical_mean", {}),
    ("ewma_hl1", "ewma", {"halflife_sessions": 1.0}),
    ("har_pooled", "har", {"pooled": True}),
    ("arma_logrv_mix", "arma_logrv", {"order": [1, 1], "intraday_beta": 0.5}),
    ("garch", "garch", {"asymmetric": False}),
    ("lgbm", "lightgbm", {"n_estimators": 30, "min_child_samples": 5, "min_train_rows": 20}),
]
# Plain arithmetic must match to float precision. Models fitted by an optimizer or by
# boosting may differ in the last digits between operating systems and library builds.
EXACT = {"naive", "hist_mean", "ewma_hl1"}
RTOL_EXACT, RTOL_FITTED = 1e-9, 1e-3


def _scores() -> dict[str, dict[str, dict[str, float]]]:
    panel = make_toy_panel(
        n_sessions=60, symbols=("AAA", "BBB", "CCC"), bars_per_session=12, seed=11
    )
    wf = WalkForward(initial_train_sessions=40, test_block_sessions=5)
    forecasts = pd.concat(
        [
            run_walk_forward(panel, build_model(type_, name, params), horizon, wf)
            for name, type_, params in MODELS
            for horizon in HORIZONS.values()
        ],
        ignore_index=True,
    )
    summary = evaluate(forecasts, baseline="naive", horizons=HORIZONS).summary
    return {
        h: {
            row.model: {"QLIKE": float(row.QLIKE), "MSE": float(row.MSE), "n_obs": int(row.n_obs)}
            for row in summary[summary["horizon"] == h].itertuples()
        }
        for h in HORIZONS
    }


@pytest.fixture(scope="module")
def scores():
    return _scores()


def test_scores_match_the_snapshot(scores):
    if UPDATE:
        SNAPSHOT.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")
        pytest.skip(f"snapshot rewritten: {SNAPSHOT.name}")
    expected = json.loads(SNAPSHOT.read_text())
    assert scores.keys() == expected.keys()
    for horizon, models in expected.items():
        assert scores[horizon].keys() == models.keys(), horizon
        for model, want in models.items():
            got = scores[horizon][model]
            assert got["n_obs"] == want["n_obs"], (horizon, model)
            rtol = RTOL_EXACT if model in EXACT else RTOL_FITTED
            for metric in ("QLIKE", "MSE"):
                np.testing.assert_allclose(
                    got[metric], want[metric], rtol=rtol, err_msg=f"{horizon} {model} {metric}"
                )


def test_every_model_is_scored(scores):
    """The snapshot is only a check if every model produced forecasts."""
    for horizon in HORIZONS:
        assert set(scores[horizon]) == {name for name, _, _ in MODELS}, horizon
