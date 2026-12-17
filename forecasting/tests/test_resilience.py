"""Adversarial contracts: corrupt inputs must fail loudly, valid stress must reconcile."""

import numpy as np
import pandas as pd
import pytest

from forecasting.backtest.engine import Horizon, WalkForward, make_folds
from forecasting.backtest.evaluate import evaluate, plain_accuracy
from forecasting.data.panel import PanelError, validate_panel
from forecasting.paper.engine import PaperConfig, replay_day
from forecasting.tests.conftest import make_toy_panel
from forecasting.tests.test_evaluate import _forecasts
from forecasting.tests.test_paper import candles


@pytest.mark.parametrize(
    "kwargs",
    [
        {"window": "rollling"},
        {"window": "rolling", "rolling_train_sessions": -3},
        {"holdout_sessions": -1},
        {"max_folds": 0},
        {"max_folds": -1},
        {"initial_train_sessions": 2.5},
        {"initial_train_sessions": True},
        {"test_block_sessions": 1.5},
    ],
)
def test_reject_invalid_walk_forward_configuration(kwargs):
    with pytest.raises(ValueError):
        make_folds(80, WalkForward(**kwargs))


@pytest.mark.parametrize("kwargs", [{"stride": -1}, {"stride": 0}, {"bars": 1.5}])
def test_reject_invalid_horizon_configuration(kwargs):
    with pytest.raises(ValueError):
        Horizon("stress", **({"bars": 2} | kwargs)).origin_slots(6)


@pytest.mark.parametrize(
    "fault",
    ["delayed_close", "naive_time", "wrong_session", "peer_slot", "time_gap", "empty_symbols"],
)
def test_corrupt_panel_cannot_enter_backtest(fault):
    p = make_toy_panel()
    if fault == "delayed_close":
        p["bar_end"] += pd.Timedelta(days=1)
    elif fault == "naive_time":
        p["ts"] = p["ts"].dt.tz_localize(None)
    elif fault == "wrong_session":
        p.loc[1, "session"] = p["session"].iloc[-1]
    elif fault == "peer_slot":
        p.loc[1, "slot"] = 4
    elif fault == "time_gap":
        p.loc[:1, "ts"] -= pd.Timedelta(minutes=1)
        p.loc[:1, "bar_end"] -= pd.Timedelta(minutes=1)
    else:
        p.attrs["symbols"] = ()
    with pytest.raises(PanelError):
        validate_panel(p)


@pytest.mark.parametrize("score", [evaluate, plain_accuracy])
def test_duplicate_forecasts_are_not_silently_averaged(score):
    f = _forecasts(n=20)
    duplicate = f.iloc[[0]].copy()
    duplicate["yhat"] *= 100
    with pytest.raises(ValueError, match="duplicate"):
        score(pd.concat([f, duplicate], ignore_index=True))


@pytest.mark.parametrize("score", [evaluate, plain_accuracy])
def test_target_missingness_must_agree_between_models(score):
    f = _forecasts(n=20)
    f.loc[f.index[f["model"] == "good"][0], "y"] = np.nan
    with pytest.raises(ValueError, match="disagree"):
        score(f)


def test_plain_accuracy_excludes_infinite_forecasts_on_common_sample():
    f = _forecasts(n=20)
    bad = f.index[f["model"] == "good"][0]
    origin, symbol = f.loc[bad, ["origin_ts", "symbol"]]
    f.loc[bad, "yhat"] = np.inf
    filtered = f.loc[~((f["origin_ts"] == origin) & (f["symbol"] == symbol))]
    pd.testing.assert_frame_equal(plain_accuracy(f), plain_accuracy(filtered))


def test_sparse_forecast_grid_does_not_invent_observations():
    f = _forecasts(n=20)
    # A was not in the universe at origin 0. No model has this observation.
    keep = ~((f["origin_ts"] == f["origin_ts"].min()) & (f["symbol"] == "A"))
    summary = evaluate(f.loc[keep]).summary
    assert (summary["n_obs"] == 39).all()
    assert (summary["excluded_obs"] == 0).all()


@pytest.mark.parametrize("seed", range(20))
def test_random_price_paths_reconcile_cash_without_borrowing(seed):
    rng = np.random.default_rng(seed)
    price = 100 * np.exp(np.cumsum(rng.normal(0, 0.012, 346)))
    cfg = PaperConfig(slippage_bps=float(rng.choice([0, 5, 20, 100])), daily_overhead=2)
    row, orders = replay_day(candles(prices=price), ("AAA",), "opening_breakout", 1000, cfg)
    assert len(orders) in (0, 2)
    cash = 1000.0
    for order in orders:
        assert order["quantity"] > 0 and order["quantity"] == int(order["quantity"])
        sign = -1 if order["side"] == "buy" else 1
        cash += sign * order["quantity"] * order["fill_price"] - order["fees"]
        assert cash >= 0
        assert order["cash_after"] == pytest.approx(cash)
    if orders:
        assert orders[0]["quantity"] == orders[1]["quantity"]
    assert row["closing_equity"] == pytest.approx(cash - 2 - row["tax_reserve"])
    assert row["net_pnl"] == pytest.approx(
        row["gross_pnl"] - row["slippage_cost"] - row["fees"] - 2 - row["tax_reserve"]
    )
