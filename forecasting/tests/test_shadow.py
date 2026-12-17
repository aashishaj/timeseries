import datetime as dt

import numpy as np
import pandas as pd
import pytest

from forecasting.config import load_config
from forecasting.models.classical import SeasonalEWMA
from forecasting.models.ml import LightGBMRV
from forecasting.shadow import Ledger, live_panel
from forecasting.tests.conftest import make_toy_panel


def ts(value):
    return pd.Timestamp("2026-12-15 " + value, tz="Asia/Kolkata")


@pytest.fixture
def ledger(tmp_path):
    obj = Ledger(tmp_path / "test.sqlite")
    yield obj
    obj.db.close()


def test_deadline_and_restart_are_immutable(tmp_path):
    path = tmp_path / "ledger.sqlite"
    ledger = Ledger(path)
    assert ledger.record(ts("09:20"), [("AAA", "lgbm", 2)], ts("09:21")) == "forecast"
    ledger.db.close()
    ledger = Ledger(path)
    ledger.record(ts("09:20"), [("AAA", "lgbm", 999)], ts("09:22"))
    assert ledger.db.execute("SELECT yhat FROM forecasts").fetchall() == [(2,)]
    assert ledger.record(ts("09:25"), [("AAA", "lgbm", 2)], ts("09:30")) == "missed"
    ledger.record(ts("09:25"), [("AAA", "lgbm", 2)], ts("09:29"))
    assert ledger.db.execute("SELECT count(*) FROM forecasts").fetchone()[0] == 1
    ledger.db.close()


def test_freeze_refuses_changes(ledger):
    ledger.freeze("protocol", {"gap": 1})
    ledger.freeze("protocol", {"gap": 1})
    with pytest.raises(ValueError, match="Frozen"):
        ledger.freeze("protocol", {"gap": 0})


def row(stamp, close=101):
    return dict(date=stamp, open=100, high=102, low=99, close=close, volume=100)


def test_completed_minutes_only_and_revisions_preserved(ledger):
    rows = [row(ts("09:15")), row(ts("09:16")), row(ts("09:17"))]
    ledger.ingest("AAA", rows, ts("09:17:05"), dt.date(2026, 12, 15), ts("09:15"), ts("15:15"))
    assert len(ledger.candles()) == 1
    ledger.ingest(
        "AAA", [row(ts("09:15"), 100)], ts("09:20"), dt.date(2026, 12, 15), ts("09:15"), ts("15:15")
    )
    assert ledger.candles().close.tolist() == [101]
    assert ledger.db.execute("SELECT kind FROM events").fetchone()[0] == "data_quality"


def test_scores_only_mature_complete_windows(ledger):
    ledger.record(ts("09:20"), [("AAA", "lgbm", 2)], ts("09:21"))
    panel = pd.DataFrame(
        dict(
            symbol=["AAA"] * 6,
            ts=pd.date_range(ts("09:25"), periods=6, freq="5min"),
            ret2=[0.5] * 6,
        )
    )
    ledger.score(panel, ts("09:54"))
    assert ledger.db.execute("SELECT y FROM forecasts").fetchone()[0] is None
    ledger.score(panel.iloc[:5], ts("10:00"))
    assert ledger.db.execute("SELECT y FROM forecasts").fetchone()[0] is None
    ledger.score(panel, ts("09:55:10"))
    assert ledger.db.execute("SELECT y FROM forecasts").fetchone()[0] == 3
    panel.ret2 = 999
    ledger.score(panel, ts("10:10"))
    assert ledger.db.execute("SELECT y FROM forecasts").fetchone()[0] == 3


def test_partial_bars_not_used(ledger):
    cfg = load_config()
    cfg.symbols = ["AAA"]
    train = pd.DataFrame()
    train.attrs = dict(symbols=("AAA",), bars_per_session=72, bar_minutes=5)
    ledger.ingest(
        "AAA",
        [row(ts(f"09:{m}")) for m in (15, 16, 18, 19)],
        ts("09:21"),
        dt.date(2026, 12, 15),
        ts("09:15"),
        ts("15:15"),
    )
    p = live_panel(ledger, cfg, train, ts("09:20"))
    assert p.ret2.isna().all()


@pytest.mark.parametrize("cls", [LightGBMRV, SeasonalEWMA])
@pytest.mark.parametrize("gap", [-1, True, 1.5])
def test_bad_gap_rejected(cls, gap):
    with pytest.raises(ValueError):
        cls(gap_bars=gap)


def test_gap_training_labels_and_window(monkeypatch):
    import forecasting.models.ml as module

    panel = make_toy_panel(n_sessions=40)
    model = LightGBMRV(gap_bars=1, min_child_samples=5, min_train_rows=20, n_estimators=2)
    model.fit(panel)
    calls = []
    original = module.realized_variance

    def capture(matrix, positions, horizon):
        calls.append((positions.copy(), horizon))
        return original(matrix, positions, horizon)

    monkeypatch.setattr(module, "realized_variance", capture)
    predicted = model.predict(panel, 2)
    assert np.isfinite(predicted.yhat).all()
    positions, horizon = calls[0]
    assert set(positions % 6) == {1, 3}  # origin slots 0,2 shifted one bar
    assert ((positions % 6) + horizon <= 6).all()
    with pytest.raises(ValueError, match="exceeds"):
        model.predict(panel, 6)


def test_ewma_gap_changes_only_target_profile():
    panel = make_toy_panel(n_sessions=40)
    model = SeasonalEWMA(gap_bars=1).fit(panel)
    base = SeasonalEWMA().fit(panel)
    expected = base._level(panel) * base.profile_[1:3].sum(axis=0)
    np.testing.assert_allclose(model.predict(panel, 2).yhat, expected)


def test_prepare_snapshot_live_forecast_and_outcome(tmp_path, monkeypatch):
    """Exercise real model fitting, Parquet attrs round-trip and live panel alignment."""
    import forecasting.shadow as shadow
    from forecasting.data.synthetic import generate_candles

    cfg = load_config()
    cfg.symbols = ["AAA", "BBB"]
    day = dt.date(2026, 12, 15)
    candles = generate_candles(
        cfg.symbols,
        cfg.calendar,
        "2026-08-01",
        "2026-12-14",
        dirty=False,
        missing_minute_prob=0,
        gap_blocks_per_symbol=0,
        outage_days_per_symbol=0,
    )
    candles = candles.rename(columns={"timestamp": "ts"})
    candles["ts"] = pd.to_datetime(candles.ts).dt.tz_localize("Asia/Kolkata")
    monkeypatch.setattr(shadow, "load_candles", lambda *a, **kw: candles)
    ledger = Ledger(tmp_path / "ledger.sqlite")
    train, models = shadow.prepare(cfg, None, day, tmp_path, ledger)
    before = (tmp_path / "train.parquet").read_bytes()
    # A restart must load its frozen snapshot, not changed source data.
    monkeypatch.setattr(shadow, "load_candles", lambda *a, **kw: pytest.fail("snapshot ignored"))
    again, _ = shadow.prepare(cfg, None, day, tmp_path, ledger)
    assert (tmp_path / "train.parquet").read_bytes() == before
    pd.testing.assert_frame_equal(train, again)
    for symbol in cfg.symbols:
        rows = [
            row(t, close=100 + i / 100)
            for i, t in enumerate(pd.date_range(ts("09:15"), periods=5, freq="min"))
        ]
        ledger.ingest(symbol, rows, ts("09:21"), day, ts("09:15"), ts("15:15"))
    panel = live_panel(ledger, cfg, train, ts("09:20"))
    prefix = panel.loc[panel.bar_end <= ts("09:20")]
    history = pd.concat([train, prefix], ignore_index=True)
    history.attrs = train.attrs.copy()
    predictions = [
        (r.symbol, m.name, float(r.yhat))
        for m in models
        for r in m.predict(history, 6).itertuples()
    ]
    ledger.record(ts("09:20"), predictions, ts("09:21"))
    for symbol in cfg.symbols:
        rows = [
            row(t, close=100 + i / 100)
            for i, t in enumerate(pd.date_range(ts("09:15"), periods=40, freq="min"))
        ]
        ledger.ingest(symbol, rows, ts("09:56"), day, ts("09:15"), ts("15:15"))
    panel = live_panel(ledger, cfg, train, ts("09:55"))
    ledger.score(panel, ts("09:56"))
    assert (
        ledger.db.execute("SELECT count(*) FROM forecasts WHERE scored IS NOT NULL").fetchone()[0]
        == 4
    )
    ledger.db.close()
