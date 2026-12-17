"""Historical research reports and a transactional, append-only forward paper ledger."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from forecasting.config import load_config
from forecasting.data.calendar import IST, NSECalendar
from forecasting.data.loader import load_candles
from forecasting.paper.engine import (
    STRATEGIES,
    PaperConfig,
    assumptions,
    hindsight_ceiling,
    replay_day,
)


def now_ist() -> dt.datetime:
    return dt.datetime.now(ZoneInfo(IST))


def code_hash() -> str:
    base = Path(__file__).resolve().parents[1]
    paths = [
        *sorted((base / "paper").glob("*.py")),
        base / "data" / "loader.py",
        base / "data" / "calendar.py",
        base / "configs" / "nse_calendar.yaml",
    ]
    h = hashlib.sha256()
    for p in paths:
        h.update(str(p.relative_to(base)).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def _report_path(path: Path) -> str:
    """The data folder relative to the project, so committed reports carry no home path."""
    resolved = path.resolve()
    try:
        return resolved.relative_to(Path(__file__).resolve().parents[2]).as_posix()
    except ValueError:
        return resolved.name


def data_hash(df: pd.DataFrame) -> str:
    x = df.sort_values(["ts", "symbol"])[["ts", "symbol", "open", "high", "low", "close", "volume"]]
    return hashlib.sha256(x.to_csv(index=False).encode()).hexdigest()


def metrics(days: list[dict], cfg: PaperConfig) -> dict:
    if not days:
        return {
            "sessions": 0,
            "final_equity": cfg.capital,
            "net_pnl": 0.0,
            "target_hits": 0,
            "target_hit_rate": 0.0,
            "status": "Awaiting sessions",
        }
    d = pd.DataFrame(days)
    equity = np.r_[cfg.capital, d.closing_equity.to_numpy()]
    drawdown = equity / np.maximum.accumulate(equity) - 1
    return {
        "sessions": len(d),
        "final_equity": float(equity[-1]),
        "net_pnl": float(equity[-1] - cfg.capital),
        "total_return": float(equity[-1] / cfg.capital - 1),
        "target_hits": int(d.target_hit.sum()),
        "target_hit_rate": float(d.target_hit.mean()),
        "profitable_days": int((d.net_pnl > 0).sum()),
        "losing_days": int((d.net_pnl < 0).sum()),
        "no_trade_days": int((d.orders == 0).sum()),
        "mean_daily_return": float(d["return"].mean()),
        "worst_day": float(d["return"].min()),
        "max_drawdown": float(drawdown.min()),
        "fees": float(d.fees.sum()),
        "slippage_cost": float(d.slippage_cost.sum()),
        "overhead": float(d.overhead.sum()),
        "tax_reserve": float(d.tax_reserve.sum()),
        "status": "Target not met every day"
        if not d.target_hit.all()
        else "Target met in observed sample only; no guarantee for future sessions",
    }


def _days(start, end, cal):
    if start > end:
        return []
    if set(range(start.year, end.year + 1)) - set(cal.covered_years):
        raise ValueError("calendar coverage missing: update and verify the calendar first")
    return cal.sessions(start, end)


def research(root: Path, out: Path, cfg: PaperConfig, *, start=None, end=None) -> dict:
    """Three predeclared rules, no parameter search or automatic winner promotion.

    Stop an account at its first unscorable day. Never silently omit a loss or
    restart a depleted account. No claim that this already examined data is unseen.
    """
    engine_hash = code_hash()
    exp = load_config()
    symbols = tuple(exp.symbols)
    candles = load_candles(root, symbols, start=start, end=end)
    if candles.empty:
        raise ValueError("no minute candles found")
    groups = {d: g for d, g in candles.groupby(candles.ts.dt.date)}
    lo, hi = min(groups), max(groups)
    dates = _days(start or lo, end or hi, exp.calendar)
    summaries, records, orders, issues = {}, [], [], []
    ceilings, ceiling_issues = [], []
    for day in dates:
        try:
            ceilings.append(hindsight_ceiling(groups.get(day, candles.iloc[:0]), symbols, cfg))
        except ValueError as exc:
            ceiling_issues.append({"session": str(day), "error": str(exc)})
    for strategy in STRATEGIES:
        cash, rows = cfg.capital, []
        for day in dates:
            try:
                row, trades = replay_day(
                    groups.get(day, candles.iloc[:0]), symbols, strategy, cash, cfg
                )
            except ValueError as exc:
                issues.append({"strategy": strategy, "session": str(day), "error": str(exc)})
                break
            cash = row["closing_equity"]
            rows.append(row)
            orders.extend({**t, "strategy": strategy} for t in trades)
        summaries[strategy] = {
            **metrics(rows, cfg),
            "expected_sessions": len(dates),
            "complete": len(rows) == len(dates),
        }
        records.extend(rows)
    payload = {
        "mode": "Historical exploratory replay — not unseen validation or live fills",
        "created_at": now_ist().isoformat(),
        "source": _report_path(root),
        "data_sha256": data_hash(candles),
        "code_sha256": engine_hash,
        "start": str(dates[0]) if dates else None,
        "end": str(dates[-1]) if dates else None,
        "symbols": symbols,
        "assumptions": assumptions(cfg),
        "strategies": summaries,
        "issues": issues,
        "recent_days": records[-20:],
        "recent_orders": orders[-20:],
        "feasibility": {
            "description": "Perfect-hindsight ceiling, NOT a strategy or achievable return. "
            "One long round trip, whole shares, fixed initial capital each day; "
            "ignores volume limits.",
            "valid_sessions": len(ceilings),
            "expected_sessions": len(dates),
            "target_possible_sessions": sum(r["target_possible"] for r in ceilings),
            "unscored": ceiling_issues,
        },
    }
    if code_hash() != engine_hash:
        raise ValueError("paper engine changed during the run; rerun before publishing results")
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(out / "days.csv", index=False)
    pd.DataFrame(orders).to_csv(out / "orders.csv", index=False)
    pd.DataFrame(ceilings).to_csv(out / "hindsight_diagnostic.csv", index=False)
    _atomic_json(out / "summary.json", payload)
    (out / "README.md").write_text(report(payload))
    return payload


def report(p: dict) -> str:
    lines = [
        "# The 2% daily paper experiment",
        "",
        p["mode"],
        "",
        "| Strategy | Sessions | End equity | Net P&L | Days reaching 2% | Max drawdown |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, m in p["strategies"].items():
        lines.append(
            f"| {name} | {m['sessions']} | {m['final_equity']:.2f} | "
            f"{m['net_pnl']:.2f} | {m['target_hits']} | "
            f"{100 * m.get('max_drawdown', 0):.2f}% |"
        )
    lines += [
        "",
        "All scheduled scored sessions count, including days without trades. "
        "Equity compounds; the target is 2% of each day's opening equity.",
        "",
        "An unscorable session stops the account path; incomplete runs cannot establish "
        "success. Target/stop triggers are observed at closes; next-open gaps can miss them.",
        "",
        "## Assumptions",
        "",
        "```json",
        json.dumps(p["assumptions"], indent=2),
        "```",
        "",
        "## Data or execution issues",
        "",
        json.dumps(p.get("issues", []), indent=2),
        "",
        "## Optimistic feasibility diagnostic (not a strategy)",
        "",
        json.dumps(p.get("feasibility", {}), indent=2),
        "",
        "No automated selection from these results. Future evidence requires rules fixed "
        "before its first session. No real orders are sent.",
    ]
    return "\n".join(lines) + "\n"


def _atomic_json(path: Path, payload):
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2, allow_nan=False))
    tmp.replace(path)


def start_forward(path: Path, cfg: PaperConfig, strategy="opening_breakout", *, now=None) -> dict:
    if strategy not in STRATEGIES:
        raise ValueError("unknown strategy")
    now = now or now_ist()
    if now.tzinfo is None:
        raise ValueError("timezone-aware activation time required")
    now = now.astimezone(ZoneInfo(IST))
    exp = load_config()
    meta = {
        "activated_at": now.isoformat(),
        "start_after": str(now.date()),
        "strategy": strategy,
        "symbols": exp.symbols,
        "config": asdict(cfg),
        "code_sha256": code_hash(),
        "assumptions": assumptions(cfg),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS meta (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT)"
        )
        if db.execute("SELECT count(*) FROM meta").fetchone()[0]:
            raise ValueError("forward account already exists; its rules cannot be overwritten")
        db.execute("CREATE TABLE sessions (day TEXT PRIMARY KEY, fingerprint TEXT, data TEXT)")
        db.execute(
            "CREATE TABLE orders (day TEXT, sequence INTEGER, data TEXT, "
            "PRIMARY KEY(day, sequence))"
        )
        db.execute("INSERT INTO meta VALUES (1, ?)", (json.dumps(meta),))
    return meta


def forward_status(path: Path) -> dict:
    if not path.exists():
        return {"available": False}
    with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as db:
        meta = json.loads(db.execute("SELECT data FROM meta WHERE id=1").fetchone()[0])
        days = [json.loads(r[0]) for r in db.execute("SELECT data FROM sessions ORDER BY day")]
        orders = [
            json.loads(r[0])
            for r in db.execute("SELECT data FROM orders ORDER BY day DESC, sequence DESC LIMIT 20")
        ]
    return {
        "available": True,
        "mode": "Forward paper replay, rules frozen before sessions",
        "meta": meta,
        "code_matches": meta["code_sha256"] == code_hash(),
        "summary": metrics(days, PaperConfig(**meta["config"])),
        "recent_days": days[-20:],
        "recent_orders": orders,
    }


def advance_forward(path: Path, root: Path, *, now=None) -> dict:
    """Commit complete sessions once. Revisions to committed source data are refused.

    Entire update is transactional. Missing input blocks progress; it cannot make
    a bad session disappear. Future dates and activation-day candles are excluded.
    """
    if not path.exists():
        raise ValueError("start the forward account first")
    now = now or now_ist()
    if now.tzinfo is None:
        raise ValueError("timezone-aware clock required")
    now = now.astimezone(ZoneInfo(IST))
    with sqlite3.connect(path, timeout=30) as db:
        db.execute("BEGIN IMMEDIATE")
        meta = json.loads(db.execute("SELECT data FROM meta WHERE id=1").fetchone()[0])
        if meta["code_sha256"] != code_hash():
            raise ValueError(
                "paper engine/calendar changed since activation; create a new experiment"
            )
        cfg = PaperConfig(**meta["config"])
        lo = dt.date.fromisoformat(meta["start_after"]) + dt.timedelta(days=1)
        # Finalized source sessions only; allow a buffer after regular session end.
        hi = now.date() if now.time() >= dt.time(16) else now.date() - dt.timedelta(days=1)
        dates = _days(lo, hi, NSECalendar.from_yaml())
        if not dates:
            return {"processed": 0, "message": "No completed session since activation."}
        candles = load_candles(root, meta["symbols"], start=lo, end=hi)
        groups = {d: g for d, g in candles.groupby(candles.ts.dt.date)}
        saved = {
            r[0]: (r[1], json.loads(r[2]))
            for r in db.execute("SELECT day, fingerprint, data FROM sessions ORDER BY day")
        }
        cash, count = cfg.capital, 0
        for day in dates:
            frame = groups.get(day, candles.iloc[:0])
            fingerprint = data_hash(frame)
            if str(day) in saved:
                old_hash, row = saved[str(day)]
                if old_hash != fingerprint:
                    raise ValueError(f"committed source candles changed on {day}")
            else:
                row, trades = replay_day(frame, tuple(meta["symbols"]), meta["strategy"], cash, cfg)
                db.execute(
                    "INSERT INTO sessions VALUES (?, ?, ?)",
                    (str(day), fingerprint, json.dumps(row)),
                )
                for seq, t in enumerate(trades):
                    db.execute(
                        "INSERT INTO orders VALUES (?, ?, ?)", (str(day), seq, json.dumps(t))
                    )
                count += 1
            cash = row["closing_equity"]
        if code_hash() != meta["code_sha256"]:
            raise ValueError("paper engine changed during replay; update rolled back")
    return {"processed": count, "message": f"Recorded {count} new completed paper sessions."}
