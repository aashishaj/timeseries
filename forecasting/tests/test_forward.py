"""The momentum forward ledger (R22/R23)."""

import datetime as dt

import numpy as np
import pandas as pd
import pytest

from forecasting.data.calendar import NSECalendar
from forecasting.picking.forward import (
    FORWARD_START,
    IST,
    calendar_of,
    entry,
    read_ledger,
    record,
)


class Cal:
    """Weekdays only; sessions 09:15-15:30 IST."""

    def sessions(self, start, end):
        return [d.date() for d in pd.bdate_range(start, end)]

    def session_open(self, day):
        return pd.Timestamp(dt.datetime.combine(day, dt.time(9, 15)), tz=IST)

    def session_close(self, day):
        return pd.Timestamp(dt.datetime.combine(day, dt.time(15, 30)), tz=IST)


def stocks(end="2027-03-31", n=5, seed=0):
    idx = pd.bdate_range("2024-06-03", end)
    rng = np.random.default_rng(seed)
    out = {}
    for i in range(n):
        close = 100 * np.exp(np.cumsum(rng.normal(0.0004 * i, 0.015, len(idx))))
        out[f"S{i}"] = pd.DataFrame(
            {"open": close, "high": close, "low": close, "close": close}, index=idx
        )
    return out


def at(day: str, hh=18, mm=0):
    return dt.datetime.fromisoformat(day).replace(hour=hh, minute=mm, tzinfo=IST)


def test_each_month_end_belongs_to_one_calendar():
    names = [calendar_of(m) for m in range(1, 13)]
    assert names.count("Mar/Jun/Sep/Dec") == 4 and len(set(names)) == 3


def test_records_completed_month_ends_from_the_start_only(tmp_path):
    ledger = tmp_path / "l.csv"
    new = record(stocks(), ledger, Cal(), now=at("2027-04-01", 8))
    assert [r["month_end"] for r in new] == ["2026-12-31", "2027-01-29", "2027-02-26", "2027-03-31"]
    assert all(r["on_time"] for r in new[-1:])  # 31 March recorded before the 1 April open
    assert not new[0]["on_time"]  # December recorded late: flagged, not hidden
    assert [r["calendar"] for r in new] == [
        "Mar/Jun/Sep/Dec", "Jan/Apr/Jul/Oct", "Feb/May/Aug/Nov", "Mar/Jun/Sep/Dec",
    ]  # fmt: skip
    assert all(len(r["picks"].split()) == 3 for r in new)
    assert min(r["month_end"] for r in new) >= str(FORWARD_START)


def test_never_rewrites_and_never_records_an_unfinished_month(tmp_path):
    ledger = tmp_path / "l.csv"
    data = stocks(end="2027-01-29")
    assert record(data, ledger, Cal(), now=at("2027-01-29", 15, 0)) == [
        r for r in record(data, tmp_path / "x.csv", Cal(), now=at("2027-01-29", 15, 0))
    ]
    first = record(data, ledger, Cal(), now=at("2027-01-29", 15, 0))
    assert [r["month_end"] for r in read_ledger(ledger)] == ["2026-12-31"]  # Jan still trading
    assert first == []  # already recorded above
    record(data, ledger, Cal(), now=at("2027-01-29", 16, 0))
    before = (ledger).read_text()
    assert record(data, ledger, Cal(), now=at("2027-02-02", 9)) == []
    assert ledger.read_text() == before


def test_entry_uses_only_closes_up_to_the_month_end():
    data = stocks()
    end = pd.Timestamp("2027-01-29")
    clean = entry(data, end)
    poisoned = {s: df.copy() for s, df in data.items()}
    for df in poisoned.values():
        df.loc[df.index > end, "close"] *= 5.0
    dirty = entry(poisoned, end)
    assert {k: v for k, v in clean.items() if k != "code_sha256"} == {
        k: v for k, v in dirty.items() if k != "code_sha256"
    }


def test_missing_month_end_close_is_an_error():
    data = {s: df.drop(pd.Timestamp("2027-01-29")) for s, df in stocks().items()}
    with pytest.raises(ValueError):
        entry(data, pd.Timestamp("2027-01-29"))


def test_real_calendar_knows_the_first_month_ends():
    from forecasting.config import load_config

    cal: NSECalendar = load_config().calendar
    days = cal.sessions(dt.date(2026, 12, 1), dt.date(2027, 2, 28))
    assert dt.date(2026, 12, 31) in days and dt.date(2027, 1, 1) in days
    assert max(d for d in days if d.month == 1) == dt.date(2027, 1, 29)
