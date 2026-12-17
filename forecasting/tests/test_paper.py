"""Accounting, causality, missing-data handling, and forward-ledger invariants."""

import datetime as dt
import json
from dataclasses import replace
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from forecasting.paper.engine import PaperConfig, affordable, fees, hindsight_ceiling, replay_day
from forecasting.paper.workflow import advance_forward, forward_status, metrics, start_forward
from forecasting.tests.test_ui import running  # noqa: F401  shared localhost fixture


def candles(day="2026-11-12", prices=None, symbol="AAA"):
    close = np.full(346, 100.0) if prices is None else np.asarray(prices)
    op = np.r_[close[0], close[:-1]]
    return pd.DataFrame(
        {
            "ts": pd.date_range(f"{day} 09:15", periods=346, freq="min", tz="Asia/Kolkata"),
            "symbol": symbol,
            "open": op,
            "close": close,
            "high": np.maximum(op, close) + 0.01,
            "low": np.minimum(op, close) - 0.01,
            "volume": 10000.0,
        }
    )


def rising(day="2026-11-12"):
    prices = np.full(346, 100.0)
    prices[16:] = np.linspace(101.0, 110.0, 330)
    return candles(day, prices)


def test_fee_components_and_affordability():
    f = fees(100_000, True)
    assert f["brokerage"] == 20 and f["exchange"] == 3.07 and f["stamp"] == 3
    assert fees(100_000, False)["stt"] == 25
    assert all(v == 0 for v in fees(0, True).values())
    q = affordable(1000, 100, 100)
    assert q == 9
    assert q * 100 + sum(fees(q * 100, True).values()) <= 1000
    assert affordable(1000, 1001, 100) == 0
    assert affordable(1000, 100, 2) == 2


def test_roundtrip_reconciles_every_rupee_and_hits_net_target():
    cfg = PaperConfig(daily_overhead=0.5)
    row, orders = replay_day(rising(), ("AAA",), "opening_breakout", 1000, cfg)
    assert row["target_hit"] and len(orders) == 2
    a, b = orders
    assert a["quantity"] == b["quantity"] == 9
    assert a["cash_after"] >= 0
    assert pd.Timestamp(a["signal_ts"]) == pd.Timestamp(a["fill_ts"])
    assert pd.Timestamp(a["fill_ts"]).minute == 32  # signal after 09:31 candle completes
    pnl = a["quantity"] * (b["fill_price"] - a["fill_price"]) - row["fees"]
    assert row["pnl_before_tax_reserve"] == pytest.approx(pnl - cfg.daily_overhead)
    assert row["net_pnl"] == pytest.approx(
        row["gross_pnl"] - row["slippage_cost"] - row["fees"] - row["overhead"] - row["tax_reserve"]
    )
    assert row["closing_equity"] == pytest.approx(1000 + row["net_pnl"])
    assert json.loads(json.dumps(row))["target_hit"] is True


def test_no_signal_and_unaffordable_shares_stay_cash_and_count_days():
    for df in (
        candles(),
        rising().assign(
            open=lambda d: d.open * 20,
            high=lambda d: d.high * 20,
            low=lambda d: d.low * 20,
            close=lambda d: d.close * 20,
        ),
    ):
        row, orders = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
        assert not orders and row["net_pnl"] == 0 and not row["target_hit"]
        m = metrics([row], PaperConfig())
        assert m["sessions"] == m["no_trade_days"] == 1 and m["target_hit_rate"] == 0


def test_gap_cancels_fixed_entry_quantity_instead_of_borrowing():
    df = rising()
    df.loc[17:, ["open", "high", "low", "close"]] *= 2
    row, orders = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    assert not orders and row["canceled_entries"] == 1 and row["closing_equity"] == 1000


def test_stop_is_not_a_guaranteed_price_and_first_day_drawdown_counts():
    df = rising()
    df.loc[18:, ["open", "high", "low", "close"]] *= 0.8
    row, orders = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    assert row["return"] < -0.1 and row["tax_reserve"] == 0
    assert orders[-1]["reason"] == "loss threshold observed at close"
    assert metrics([row], PaperConfig())["max_drawdown"] == pytest.approx(row["return"])


def test_scheduled_close_and_volume_limit():
    df = candles(prices=np.r_[np.full(16, 100.0), np.full(330, 101.0)])
    row, orders = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    assert orders[-1]["reason"] == "scheduled close"
    assert "15:00:00" in orders[-1]["fill_ts"] and row["net_pnl"] < 0
    df["volume"] = 50  # < one share at the fixed participation cap
    assert replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())[1] == []


@pytest.mark.parametrize("fault", ["missing", "duplicate", "ohlc", "nan"])
def test_bad_data_is_explicit_not_a_profitable_no_trade_day(fault):
    df = rising()
    if fault == "missing":
        df = df.drop(100)
    elif fault == "duplicate":
        df = pd.concat([df, df.iloc[[10]]])
    elif fault == "ohlc":
        df.loc[100, "high"] = 1
    else:
        df.loc[100, "close"] = np.nan
    with pytest.raises(ValueError):
        replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())


def test_future_prices_cannot_change_earlier_orders():
    df = rising()
    _, before = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    df.loc[100:, ["open", "high", "low", "close"]] *= 1.5
    _, after = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    cutoff = df.ts.iloc[100]
    assert [o for o in before if pd.Timestamp(o["fill_ts"]) < cutoff] == [
        o for o in after if pd.Timestamp(o["fill_ts"]) < cutoff
    ]


def test_higher_slippage_reduces_fixed_holding_profit():
    df = candles(prices=np.r_[np.full(16, 100.0), np.full(330, 101.0)])
    cfg = PaperConfig()
    low = replay_day(df, ("AAA",), "opening_breakout", 1000, cfg)[0]
    high = replay_day(df, ("AAA",), "opening_breakout", 1000, replace(cfg, slippage_bps=20))[0]
    assert high["net_pnl"] < low["net_pnl"]


def test_reversion_requires_a_reclaim_and_next_minute_execution():
    prices = np.full(346, 100.0)
    prices[16] = 98.0
    prices[17:] = 100.0
    _, orders = replay_day(
        candles(prices=prices), ("AAA",), "opening_reversion", 1000, PaperConfig()
    )
    assert len(orders) == 2 and "09:33:00" in orders[0]["fill_ts"]


def test_overhead_applies_on_flat_days_without_borrowing():
    cfg = PaperConfig(daily_overhead=23.81)
    row, _ = replay_day(candles(), ("AAA",), "cash", 1000, cfg)
    assert row["net_pnl"] == pytest.approx(-23.81) and row["tax_reserve"] == 0
    with pytest.raises(ValueError, match="insufficient cash"):
        replay_day(candles(), ("AAA",), "cash", 20, cfg)


def test_no_execution_without_prints_and_no_hiding_failed_exit():
    df = rising()
    df.loc[17, "volume"] = 0
    row, orders = replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())
    assert not orders and row["canceled_entries"] == 1
    df = candles(prices=np.r_[np.full(16, 100.0), np.full(330, 101.0)])
    df.loc[345, "volume"] = 0
    with pytest.raises(ValueError, match="unresolved position"):
        replay_day(df, ("AAA",), "opening_breakout", 1000, PaperConfig())


def test_forward_refuses_history_and_is_idempotent_and_detects_revisions(tmp_path, monkeypatch):
    from forecasting.paper import workflow as w

    path = tmp_path / "account.sqlite"
    now = dt.datetime(2026, 11, 11, 16, tzinfo=ZoneInfo("Asia/Kolkata"))
    original_config = w.load_config

    def config():
        c = original_config()
        c.symbols = ["AAA"]
        return c

    monkeypatch.setattr(w, "load_config", config)
    start_forward(path, PaperConfig(), now=now)
    with pytest.raises(ValueError, match="already exists"):
        start_forward(path, PaperConfig(), now=now)
    assert advance_forward(path, tmp_path, now=now)["processed"] == 0
    df = rising()
    monkeypatch.setattr(w, "load_candles", lambda *a, **kw: df)
    later = now + dt.timedelta(days=1)
    assert advance_forward(path, tmp_path, now=later)["processed"] == 1
    assert advance_forward(path, tmp_path, now=later)["processed"] == 0
    assert forward_status(path)["summary"]["sessions"] == 1
    df.loc[100, "volume"] += 1
    with pytest.raises(ValueError, match="changed"):
        advance_forward(path, tmp_path, now=later)
    monkeypatch.setattr(w, "code_hash", lambda: "modified")
    with pytest.raises(ValueError, match="engine/calendar changed"):
        advance_forward(path, tmp_path, now=later)


def test_forward_missing_session_rolls_back_batch(tmp_path, monkeypatch):
    from forecasting.paper import workflow as w

    original_config = w.load_config

    def config():
        c = original_config()
        c.symbols = ["AAA"]
        return c

    monkeypatch.setattr(w, "load_config", config)
    path = tmp_path / "account.sqlite"
    now = dt.datetime(2026, 11, 10, 16, tzinfo=ZoneInfo("Asia/Kolkata"))
    start_forward(path, PaperConfig(), now=now)
    monkeypatch.setattr(w, "load_candles", lambda *a, **kw: rising("2026-11-11"))
    with pytest.raises(ValueError, match="no candles"):
        advance_forward(path, tmp_path, now=now + dt.timedelta(days=2))
    assert forward_status(path)["summary"]["sessions"] == 0


def test_hindsight_ceiling_is_an_upper_bound_not_a_forecast():
    cfg = PaperConfig()
    row, _ = replay_day(rising(), ("AAA",), "opening_breakout", 1000, cfg)
    ceiling = hindsight_ceiling(rising(), ("AAA",), cfg)
    assert ceiling["best_net_pnl"] >= row["net_pnl"]
    assert ceiling["target_possible"]
    assert not hindsight_ceiling(candles(), ("AAA",), cfg)["target_possible"]


def test_paper_http_routes_need_action_token(running):  # noqa: F811
    from forecasting.tests.test_ui import call, post

    app, port = running
    status, _, raw = call(port, "GET", "/api/paper")
    assert status == 200 and not json.loads(raw)["forward"]["available"]
    assert call(port, "POST", "/api/paper", {"action": "start"})[0] == 403
    assert post(app, port, "/api/paper", {"action": "unknown"})[0] == 409


def test_research_keeps_failed_sessions_visible(tmp_path, monkeypatch):
    from forecasting.paper import workflow as w

    original_config = w.load_config

    def config():
        c = original_config()
        c.symbols = ["AAA"]
        return c

    monkeypatch.setattr(w, "load_config", config)
    monkeypatch.setattr(w, "load_candles", lambda *a, **kw: rising())
    p = w.research(
        tmp_path,
        tmp_path / "out",
        PaperConfig(),
        start=dt.date(2026, 11, 11),
        end=dt.date(2026, 11, 12),
    )
    assert len(p["issues"]) == 3
    assert not p["strategies"]["opening_breakout"]["complete"]
    assert p["strategies"]["opening_breakout"]["sessions"] == 0
    assert p["feasibility"]["valid_sessions"] == 1
