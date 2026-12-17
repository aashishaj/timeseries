"""Read-only Kite shadow pilot: frozen inputs, prospective forecasts, delayed scores.

Run with ``python -m forecasting.shadow --date YYYY-MM-DD``. No order API is used.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sqlite3
import time
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.config import load_config
from forecasting.data.kite_backfill import backfill, instrument_tokens, make_client
from forecasting.data.loader import load_candles
from forecasting.data.resample import build_bars
from forecasting.features.returns import add_returns
from forecasting.models.classical import SeasonalEWMA
from forecasting.models.ml import LightGBMRV

TZ = "Asia/Kolkata"
FIELDS = ["open", "high", "low", "close", "volume"]


class PilotError(ValueError):
    """Safe, actionable local validation error (never contains API responses)."""


def now():
    return pd.Timestamp.now(tz=TZ)


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS minutes (
          symbol TEXT, ts TEXT, received TEXT, payload TEXT, PRIMARY KEY(symbol,ts));
        CREATE TABLE IF NOT EXISTS origins (cutoff TEXT PRIMARY KEY, status TEXT, recorded TEXT);
        CREATE TABLE IF NOT EXISTS forecasts (
          cutoff TEXT, symbol TEXT, model TEXT, generated TEXT, target_start TEXT,
          target_end TEXT, yhat REAL, y REAL, scored TEXT, qlike REAL,
          PRIMARY KEY(cutoff,symbol,model));
        CREATE TABLE IF NOT EXISTS events (recorded TEXT, kind TEXT, detail TEXT);
        """)

    def event(self, kind, detail, stamp=None):
        with self.db:
            self.db.execute(
                "INSERT INTO events VALUES (?,?,?)", (str(stamp or now()), kind, detail)
            )

    def freeze(self, key, value):
        encoded = json.dumps(value, sort_keys=True)
        old = self.db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        if old and old[0] != encoded:
            raise PilotError(f"Frozen {key} differs; use a new run directory")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO meta VALUES (?,?)", (key, encoded))

    def ingest(self, symbol, rows, received, day, opening, closing):
        revisions = invalid = 0
        with self.db:
            for row in rows:
                try:
                    stamp = pd.Timestamp(row["date"])
                    if stamp.tzinfo is None:
                        raise PilotError("naive timestamp")
                    stamp = stamp.tz_convert(TZ)
                    values = [float(row[f]) for f in FIELDS]
                    o, h, low, c, v = values
                    if (
                        not np.isfinite(values).all()
                        or min(o, h, low, c) <= 0
                        or low > min(o, c)
                        or h < max(o, c)
                        or v < 0
                        or stamp.second
                        or stamp.microsecond
                    ):
                        raise PilotError("invalid candle")
                except (KeyError, TypeError, ValueError):
                    invalid += 1
                    continue
                # Delay finalization; never ingest the current unfinished minute.
                if (
                    stamp.date() != day
                    or not opening <= stamp < closing
                    or stamp + pd.Timedelta(seconds=70) > received
                ):
                    continue
                payload = json.dumps(values)
                old = self.db.execute(
                    "SELECT payload FROM minutes WHERE symbol=? AND ts=?", (symbol, str(stamp))
                ).fetchone()
                if old and old[0] != payload:
                    revisions += 1  # first observation stays immutable
                self.db.execute(
                    "INSERT OR IGNORE INTO minutes VALUES (?,?,?,?)",
                    (symbol, str(stamp), str(received), payload),
                )
        if invalid or revisions:
            self.event(
                "data_quality",
                json.dumps({"symbol": symbol, "invalid": invalid, "revised_minutes": revisions}),
                received,
            )

    def candles(self):
        rows = self.db.execute(
            "SELECT symbol,ts,payload FROM minutes ORDER BY ts,symbol"
        ).fetchall()
        return pd.DataFrame(
            [
                dict(symbol=s, ts=pd.Timestamp(t), **dict(zip(FIELDS, json.loads(p), strict=True)))
                for s, t, p in rows
            ]
        )

    def record(self, cutoff, predictions, generated):
        start, end = cutoff + pd.Timedelta(minutes=5), cutoff + pd.Timedelta(minutes=35)
        valid = bool(predictions) and all(np.isfinite(v) and v > 0 for _, _, v in predictions)
        status = "forecast" if cutoff <= generated < start and valid else "missed"
        with self.db:
            cursor = self.db.execute(
                "INSERT OR IGNORE INTO origins VALUES (?,?,?)",
                (str(cutoff), status, str(generated)),
            )
            if cursor.rowcount and status == "forecast":
                self.db.executemany(
                    "INSERT INTO forecasts VALUES (?,?,?,?,?,?,?,NULL,NULL,NULL)",
                    [
                        (str(cutoff), s, m, str(generated), str(start), str(end), v)
                        for s, m, v in predictions
                    ],
                )
        return status

    def score(self, panel, stamp):
        pending = self.db.execute(
            "SELECT cutoff,symbol,model,target_start,target_end,yhat "
            "FROM forecasts WHERE scored IS NULL"
        ).fetchall()
        with self.db:
            for cutoff, symbol, model, start, end, yhat in pending:
                if pd.Timestamp(end) + pd.Timedelta(seconds=10) > stamp:
                    continue
                p = panel.loc[
                    (panel.symbol == symbol)
                    & (panel.ts >= pd.Timestamp(start))
                    & (panel.ts < pd.Timestamp(end))
                ]
                if len(p) != 6 or not np.isfinite(p.ret2).all():
                    continue
                y = float(p.ret2.sum())
                # Zero RV is retained as an outcome, but QLIKE is undefined at zero.
                qlike = y / yhat - np.log(y / yhat) - 1 if y > 0 else None
                self.db.execute(
                    "UPDATE forecasts SET y=?,scored=?,qlike=? "
                    "WHERE cutoff=? AND symbol=? AND model=?",
                    (y, str(stamp), qlike, cutoff, symbol, model),
                )

    def report(self, folder, state):
        forecasts = pd.read_sql_query(
            "SELECT * FROM forecasts ORDER BY cutoff,symbol,model", self.db
        )
        origins = dict(self.db.execute("SELECT status,count(*) FROM origins GROUP BY status"))
        lines = [
            "LIVE SHADOW PILOT — no orders",
            f"Updated: {now()}",
            f"State: {state}",
            f"Origins: {origins}",
            f"Forecast rows: {len(forecasts)}",
        ]
        if not forecasts.empty:
            lines.append(f"Unscored rows: {forecasts.scored.isna().sum()}")
            for model, g in forecasts.groupby("model"):
                lines.append(
                    f"{model}: scored={g.scored.notna().sum()}, "
                    f"positive-RV QLIKE n={g.qlike.notna().sum()}, "
                    f"mean={g.qlike.mean():.6g}"
                )
        text = "\n".join(lines) + "\n"
        tmp = folder / "status.txt.tmp"
        tmp.write_text(text)
        tmp.replace(folder / "status.txt")
        forecasts.to_csv(folder / "forecasts.csv", index=False)
        print(text, flush=True)


def live_panel(ledger, cfg, train, cutoff):
    candles = ledger.candles()
    if candles.empty or set(candles.symbol) != set(cfg.symbols):
        return None
    panel, _ = build_bars(candles, cfg.calendar, symbols=cfg.symbols, bar_minutes=5)
    if panel.attrs != train.attrs:
        raise PilotError("Live and training grids differ")
    # Partial 5-minute bars must never be treated as complete observations.
    panel.loc[panel.n_source != 5, FIELDS] = np.nan
    panel = panel.loc[panel.bar_end <= cutoff].copy()
    panel.attrs = train.attrs.copy()
    return add_returns(panel) if len(panel) else None


def prepare(cfg, client, day, folder, ledger):
    snapshot = folder / "train.parquet"
    source = hashlib.sha256()
    root = Path(__file__).parent
    for p in sorted(root.rglob("*.py")) + sorted((root / "configs").glob("*.yaml")):
        source.update(str(p.relative_to(root)).encode())
        source.update(p.read_bytes())
    ledger.freeze(
        "protocol",
        {
            "code": source.hexdigest(),
            "date": str(day),
            "gap": 1,
            "horizon": 6,
            "symbols": cfg.symbols,
        },
    )
    if not snapshot.exists():
        previous = cfg.calendar.sessions(day - dt.timedelta(days=15), day - dt.timedelta(days=1))[
            -1
        ]
        candles = load_candles(cfg.data_root, cfg.symbols, end=previous, schema=cfg.schema)
        if candles.empty:
            raise PilotError("No historical candles; backfill data/kite first")
        # Refresh a separate owned cache, leaving research/export inputs untouched.
        latest = candles.groupby("symbol").ts.max().min().date()
        if latest < previous:
            cache = folder.parent / "history"
            backfill(client, cfg.symbols, latest + dt.timedelta(days=1), previous, cache)
            extra = load_candles(cache, cfg.symbols, end=previous, schema=cfg.schema)
            candles = pd.concat([candles, extra]).drop_duplicates(["symbol", "ts"], keep="first")
        train, _ = build_bars(candles, cfg.calendar, symbols=cfg.symbols, bar_minutes=5)
        if set(train.attrs["symbols"]) != set(cfg.symbols):
            raise PilotError("Training universe incomplete")
        if train.session.max() != previous or train.session.nunique() < 60:
            raise PilotError("Need at least 60 sessions, ending at the previous trading session")
        last = train.loc[train.session == previous]
        if (last.n_source != 5).any():
            raise PilotError("Previous trading session has incomplete minute coverage")
        train.loc[train.n_source != 5, FIELDS] = np.nan
        train = add_returns(train)
        temp = folder / "train.parquet.tmp"
        train.to_parquet(temp, index=False)
        temp.replace(snapshot)
    ledger.freeze("training_sha256", hashlib.sha256(snapshot.read_bytes()).hexdigest())
    train = pd.read_parquet(snapshot)
    train.attrs["symbols"] = tuple(train.attrs["symbols"])
    if train.session.max() >= day:
        raise PilotError("Training snapshot includes live/future session")
    models = [LightGBMRV(gap_bars=1).fit(train), SeasonalEWMA(gap_bars=1).fit(train)]
    for model in models:
        warm = model.predict(train, 6)
        if not np.isfinite(warm.yhat).all() or (warm.yhat <= 0).any():
            raise PilotError(f"{model.name} could not produce valid forecasts")
    return train, models


def run(args):
    cfg = load_config(data_root=args.data_root)
    day = dt.date.fromisoformat(args.date) if args.date else now().date()
    if (
        day.year not in cfg.calendar.covered_years
        or day not in cfg.calendar.sessions(day, day)
        or day in cfg.calendar.special_sessions
    ):
        raise PilotError("Date is not a configured regular trading session")
    folder = Path(args.output) / str(day)
    folder.mkdir(parents=True, exist_ok=True)
    # One runner per session, automatically released even after a crash.
    import fcntl

    lock = (folder / "runner.lock").open("w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ledger = Ledger(folder / "ledger.sqlite")
    opening, closing = cfg.calendar.session_open(day), cfg.calendar.session_close(day)
    if now() >= closing + pd.Timedelta(minutes=15):
        raise PilotError("Session already ended; use --status to inspect it")
    stage = "waiting"
    try:
        ledger.report(folder, "waiting for preparation at 08:45 IST; morning Kite login required")
        while now() < opening - pd.Timedelta(minutes=30):
            time.sleep(20)
        stage = "Kite authentication/instrument lookup"
        client = make_client()
        client.timeout = 10
        tokens = instrument_tokens(client, cfg.symbols)
        stage = "historical refresh/training validation"
        train, models = prepare(cfg, client, day, folder, ledger)
        ledger.report(folder, "ready; waiting for completed bars")
        if args.prepare_only:
            ledger.report(folder, "prepared; start the runner again to collect live forecasts")
            return
        stage = "live collection"
        cutoffs = pd.date_range(
            opening + pd.Timedelta(minutes=5), closing - pd.Timedelta(minutes=35), freq="5min"
        )
        while now() < closing + pd.Timedelta(minutes=15):
            if now() >= opening:
                for symbol, token in tokens.items():
                    try:
                        rows = client.historical_data(
                            token,
                            opening.to_pydatetime(),
                            min(now(), closing).to_pydatetime(),
                            "minute",
                        )
                        ledger.ingest(symbol, rows, now(), day, opening, closing)
                    except Exception as exc:
                        ledger.event("download_error", f"{symbol}: {type(exc).__name__}")
                        if type(exc).__name__ == "TokenException":
                            raise PilotError("Kite login expired; log in and restart") from None
                    time.sleep(0.4)
                panel = live_panel(ledger, cfg, train, now() - pd.Timedelta(seconds=10))
                for cutoff in cutoffs:
                    stamp = now()
                    if stamp < cutoff + pd.Timedelta(seconds=10):
                        break
                    if ledger.db.execute(
                        "SELECT 1 FROM origins WHERE cutoff=?", (str(cutoff),)
                    ).fetchone():
                        continue
                    if stamp >= cutoff + pd.Timedelta(minutes=5):
                        ledger.record(cutoff, [], stamp)
                        continue
                    if panel is None:
                        continue
                    prefix = panel.loc[panel.bar_end <= cutoff]
                    expected = int((cutoff - opening).total_seconds() / 300) * len(cfg.symbols)
                    if len(prefix) != expected or not np.isfinite(prefix.ret2).all():
                        continue
                    history = pd.concat([train, prefix], ignore_index=True)
                    history.attrs = train.attrs.copy()
                    predictions = [
                        (r.symbol, m.name, float(r.yhat))
                        for m in models
                        for r in m.predict(history, 6).itertuples()
                    ]
                    ledger.record(cutoff, predictions, now())
                if panel is not None:
                    ledger.score(panel, now())
            ledger.report(folder, "running; next poll in 20 seconds")
            time.sleep(20)
        ledger.report(folder, "finished; any unscored rows have missing outcomes")
    except KeyboardInterrupt:
        ledger.report(folder, "stopped; restart to resume without duplicating forecasts")
    except Exception as exc:
        # API exception strings can contain credential-bearing URLs: store type only.
        detail = str(exc) if isinstance(exc, PilotError) else type(exc).__name__
        ledger.event("stopped", f"{stage}: {detail}")
        ledger.report(folder, f"stopped during {stage}: {detail}; check login and data readiness")
        raise SystemExit(1) from None
    finally:
        ledger.db.close()
        lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", help="Trading day YYYY-MM-DD; defaults to today IST")
    parser.add_argument("--data-root", default="data/kite")
    parser.add_argument("--output", default="data/shadow")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()
    if args.status:
        folder = Path(args.output) / (args.date or str(now().date()))
        print((folder / "status.txt").read_text())
    else:
        run(args)


if __name__ == "__main__":
    main()
