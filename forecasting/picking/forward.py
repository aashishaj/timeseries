"""Momentum, recorded forward (rule book R22 and R23): an append-only ledger of the
picks each month end would trigger, written after that close and before the next
open whenever possible, and never rewritten.

Each month end belongs to exactly one of the three quarter-end calendars
(Mar/Jun/Sep/Dec, Jan/Apr/Jul/Oct, Feb/May/Aug/Nov), so every month records one
rebalance: the 3 strongest of the 10 stocks by 12-1 month momentum (R22), and how
stable the ranking is against 6 month ends earlier (R23). Nothing is traded. In
January 2030 the three calendars' accounts are simulated from this ledger, after
charges and tax, against holding all 10 (results/forward/README.md).
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from forecasting.picking.study import N_PICKS, momentum, month_ends

FORWARD_START = dt.date(2026, 12, 31)  # first month end recorded (R22)
STABILITY_LAG = 6  # month ends back, for R23's rank correlation
STABILITY_CUT = 0.5  # R23's threshold, fixed before any forward data
CALENDARS = {
    "Mar/Jun/Sep/Dec": (3, 6, 9, 12),
    "Jan/Apr/Jul/Oct": (1, 4, 7, 10),
    "Feb/May/Aug/Nov": (2, 5, 8, 11),
}
FIELDS = [
    "month_end",
    "calendar",
    "picks",
    "momentum",
    "stability",
    "stable",
    "data_through",
    "recorded_at",
    "next_open",
    "on_time",
    "data_sha256",
    "code_sha256",
]
IST = ZoneInfo("Asia/Kolkata")


def code_hash() -> str:
    h = hashlib.sha256()
    here = Path(__file__).resolve().parent
    for name in ("forward.py", "study.py"):
        h.update(name.encode())
        h.update((here / name).read_bytes())
    return h.hexdigest()


def calendar_of(month: int) -> str:
    return next(name for name, months in CALENDARS.items() if month in months)


def _closes(stocks: dict[str, pd.DataFrame]) -> pd.DataFrame:
    dates = None
    for df in stocks.values():
        dates = df.index if dates is None else dates.intersection(df.index)
    return pd.DataFrame({s: df["close"].reindex(dates) for s, df in stocks.items()})


def entry(stocks: dict[str, pd.DataFrame], month_end: pd.Timestamp) -> dict:
    """The ledger row for ``month_end``, from closes up to and including that day only."""
    closes = _closes(stocks)
    closes = closes[closes.index <= month_end]
    if closes.index[-1] != month_end:
        raise ValueError(f"no close for {month_end.date()} in the data")
    ends = month_ends(closes.index)
    score = pd.DataFrame({s: momentum(closes[s], ends) for s in closes})
    now, past = score.loc[month_end], score.iloc[-1 - STABILITY_LAG]
    if now.notna().sum() < N_PICKS:
        raise ValueError("not enough history for 12-1 month momentum")
    ok = now.notna() & past.notna()
    stability = float(now[ok].rank().corr(past[ok].rank())) if ok.sum() >= 3 else np.nan
    picks = tuple(now.dropna().nlargest(N_PICKS).index)
    blob = closes.to_csv(float_format="%.4f").encode()
    return {
        "month_end": str(month_end.date()),
        "calendar": calendar_of(month_end.month),
        "picks": " ".join(picks),
        "momentum": json.dumps({s: round(float(v), 6) for s, v in now.dropna().items()}),
        "stability": round(stability, 6),
        "stable": bool(stability >= STABILITY_CUT) if np.isfinite(stability) else "",
        "data_through": str(closes.index[-1].date()),
        "data_sha256": hashlib.sha256(blob).hexdigest(),
        "code_sha256": code_hash(),
    }


def read_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def record(
    stocks: dict[str, pd.DataFrame],
    ledger: Path,
    calendar,
    now: dt.datetime | None = None,
) -> list[dict]:
    """Append every completed month end since FORWARD_START that is not in the ledger.

    A month end counts only when its close is in the data and the session is over
    (15 minutes after the close). Existing rows are never changed. Returns new rows."""
    now = now or dt.datetime.now(IST)
    closes = _closes(stocks)
    done = {r["month_end"] for r in read_ledger(ledger)}
    new = []
    for end in month_ends(closes.index):
        day = end.date()
        if day < FORWARD_START or str(day) in done:
            continue
        sessions = calendar.sessions(day.replace(day=1), day + dt.timedelta(days=31))
        month_sessions = [d for d in sessions if d.month == day.month]
        if not month_sessions or month_sessions[-1] != day:
            continue  # the month is not over: its last session is still to come
        if now < calendar.session_close(day).to_pydatetime() + dt.timedelta(minutes=15):
            continue  # today's daily candle may still be moving
        later = [d for d in sessions if d > day]
        next_open = calendar.session_open(later[0]).to_pydatetime() if later else None
        row = entry(stocks, end)
        row["recorded_at"] = now.isoformat(timespec="seconds")
        row["next_open"] = next_open.isoformat(timespec="minutes") if next_open else ""
        row["on_time"] = bool(next_open and now < next_open)
        new.append(row)
    if new:
        ledger.parent.mkdir(parents=True, exist_ok=True)
        fresh = not ledger.exists()
        with open(ledger, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if fresh:
                w.writeheader()
            for row in new:
                w.writerow({k: row[k] for k in FIELDS})
    return new


def record_from_disk(daily_root: Path, ledger: Path) -> list[dict]:
    from forecasting.config import load_config
    from forecasting.data.kite_backfill import load_daily
    from forecasting.timing.study import prepare

    cfg = load_config()
    stocks = prepare(load_daily(daily_root, list(cfg.symbols)))
    return record(stocks, ledger, cfg.calendar)
