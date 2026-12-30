"""Which stocks to hold (results/picking/PLAN.md): three rules that pick 3 of the 10
stocks, after delivery charges and income tax, against holding all 10."""

from __future__ import annotations

import csv
import datetime as dt
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.picking.portfolio import run_portfolio
from forecasting.timing.account import AccountResult, run_account
from forecasting.timing.rules import daily_variance, har_forecast
from forecasting.timing.study import CAPITAL, MARKET, metrics, prepare
from forecasting.timing.tax import TaxRules

log = logging.getLogger(__name__)

N_PICKS = 3
# The same periods as the invest / stay-out study (results/timing/finalist.json).
PERIODS = {
    "dev": (pd.Timestamp("2007-02-13"), pd.Timestamp("2023-11-23")),
    "final": (pd.Timestamp("2023-11-24"), pd.Timestamp("2026-11-23")),
}
RULES = ["MOM-M", "MOM-Q", "LOWVOL-Q"]
BENCHMARKS = ["B10", "NIFTY"]
LABELS = {
    "MOM-M": "Momentum, monthly",
    "MOM-Q": "Momentum, quarterly",
    "LOWVOL-Q": "Lowest forecast volatility, quarterly",
    "B10": "Hold all 10 stocks",
    "NIFTY": "Hold NIFTYBEES",
}


def month_ends(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """The last trading day of each calendar month."""
    s = pd.Series(index, index=index)
    return pd.DatetimeIndex(s.groupby(index.to_period("M")).max().to_numpy())


def momentum(close: pd.Series, ends: pd.DatetimeIndex) -> pd.Series:
    """At each month end: return from the close 12 month ends ago to 1 month end ago."""
    me = close.reindex(ends)
    return me.shift(1) / me.shift(12) - 1


def pick_schedule(
    stocks: dict[str, pd.DataFrame],
    rule: str,
    n_picks: int = N_PICKS,
    quarter_months: tuple[int, ...] = (3, 6, 9, 12),
) -> pd.Series:
    """Signal date -> the rule's ``n_picks`` stocks (decided at that close).

    ``n_picks`` and ``quarter_months`` other than the defaults are for sensitivity
    analysis only (results/picking/PLAN.md fixes 3 picks and calendar quarter ends)."""
    dates = None
    for df in stocks.values():
        dates = df.index if dates is None else dates.intersection(df.index)
    every_month = month_ends(dates)
    # Quarterly rules decide only at quarter ends, but momentum is always measured in
    # months (12 month ends back to 1 month end back), so compute it on every month end.
    ends = (
        every_month[every_month.month.isin(quarter_months)] if rule.endswith("-Q") else every_month
    )
    if rule.startswith("MOM"):
        score = pd.DataFrame(
            {
                s: momentum(df["close"].reindex(dates), every_month).reindex(ends)
                for s, df in stocks.items()
            }
        )
        best = score.apply(lambda row: tuple(row.dropna().nlargest(n_picks).index), axis=1)
        ok = score.notna().sum(axis=1) >= n_picks
    elif rule == "LOWVOL-Q":
        fc = pd.DataFrame(
            {
                s: har_forecast(daily_variance(df.reindex(dates))).reindex(ends)
                for s, df in stocks.items()
            }
        )
        best = fc.apply(lambda row: tuple(row.dropna().nsmallest(n_picks).index), axis=1)
        ok = fc.notna().sum(axis=1) >= n_picks
    else:
        raise ValueError(f"unknown rule {rule!r}")
    return best[ok]


def run_rule(data: dict[str, pd.DataFrame], rule: str, span, rules: TaxRules) -> AccountResult:
    stocks = {s: df for s, df in data.items() if s != MARKET}
    if rule == "NIFTY":
        px = data[MARKET]
        return run_account(px, pd.Series(1.0, index=px.index), *span, rules=rules)
    if rule == "B10":
        first = min(df.index[0] for df in stocks.values())
        picks = pd.Series([tuple(stocks)], index=[first])
    else:
        picks = pick_schedule(stocks, rule)
    return run_portfolio(stocks, picks, *span, rules=rules)


def extra_metrics(res: AccountResult) -> dict:
    v = res.value
    with_start = pd.concat([pd.Series([CAPITAL], index=[v.index[0] - pd.Timedelta(days=1)]), v])
    monthly = with_start.resample("ME").last().pct_change().dropna()
    return {"months_5pct": float((monthly >= 0.05).mean()) if len(monthly) else np.nan}


def judge(table: pd.DataFrame) -> pd.DataFrame:
    """Pass mark of PLAN.md, against holding all 10 (B10)."""
    b10 = table.set_index("rule").loc["B10"]
    t = table.copy()
    t["gap"] = t["cagr"] - b10["cagr"]
    t["dd_ratio"] = t["max_drawdown"] / b10["max_drawdown"]
    t["pass_a"] = t["gap"] >= 0.02
    t["pass_b"] = (t["gap"] >= -0.01) & (t["dd_ratio"] <= 2 / 3)
    t["passes"] = (t["pass_a"] | t["pass_b"]) & t["rule"].isin(RULES)
    return t


def run_split(data: dict[str, pd.DataFrame], split: str, rules_to_run: list[str]) -> pd.DataFrame:
    data = prepare(data)
    span = PERIODS[split]
    tax_rules = TaxRules.from_yaml()
    rows = []
    for rule in [*rules_to_run, *BENCHMARKS]:
        res = run_rule(data, rule, span, tax_rules)
        rows.append({"rule": rule, **metrics(res, tax_rules), **extra_metrics(res)})
        log.info("%s: simulated (%s)", rule, split)
    return judge(pd.DataFrame(rows))


def run_study(daily_root: Path, out: Path, split: str) -> Path:
    from forecasting.data.kite_backfill import load_daily

    out.mkdir(parents=True, exist_ok=True)
    data = load_daily(daily_root)
    finalist_file = out / "finalist.json"
    if split == "final":
        if not finalist_file.exists():
            raise SystemExit("run the development split first: it picks the finalist")
        chosen = json.loads(finalist_file.read_text())
        to_run = [chosen["rule"]] if chosen["rule"] else RULES
        _log_opening(out.parent / "lockbox_log.csv", ", ".join(to_run))
        table = run_split(data, "final", to_run)
    else:
        table = run_split(data, "dev", RULES)
        passing = table[table["passes"]].sort_values("cagr", ascending=False)
        finalist_file.write_text(
            json.dumps(
                {
                    "rule": passing.iloc[0]["rule"] if len(passing) else None,
                    "picked": str(dt.date.today()),
                    "note": "null: no rule passed; all three run once, for information only",
                },
                indent=2,
            )
            + "\n"
        )
    table.to_csv(out / f"metrics_{split}.csv", index=False)
    path = out / ("final.md" if split == "final" else "development.md")
    path.write_text(report(table, split))
    return path


def _log_opening(path: Path, rules: str) -> None:
    previous = 0
    if path.exists():
        with open(path) as fh:
            previous = sum(1 for r in csv.DictReader(fh) if r["experiment"] == "picking")
    if previous:
        log.warning("the picking final period was opened %d time(s) before", previous)
    new = not path.exists()
    with open(path, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["data", "opened_at", "experiment", "models"])
        w.writerow(
            ["real:kite_daily", dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "picking", rules]
        )


def _pct(x: float, plus: bool = False) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    return f"{100 * x:+.1f}%" if plus else f"{100 * x:.1f}%"


def report(t: pd.DataFrame, split: str) -> str:
    start, end = PERIODS[split]
    name = "Final period" if split == "final" else "Development years"
    lines = [
        f"# Which stocks to hold: {name.lower()} ({start.date()} to {end.date()})",
        "",
        "One Rs 10 lakh account per rule. After Zerodha delivery charges, slippage and",
        "income tax (20% short-term, 12.5% long-term above Rs 1.25 lakh, 4% cess),",
        "valued as if everything were sold at the end. Dividends are not included.",
        "The 10 stocks are today's large companies (survivorship: see PLAN.md).",
        "",
        "| rule | yearly return | as a monthly rate | vs holding all 10 | largest fall "
        "| worst year | months +2% | months +5% | trades a year | charges a year "
        "| tax paid | passes |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in t.itertuples():
        monthly = (1 + r.cagr) ** (1 / 12) - 1
        vs = "" if r.rule == "B10" else f"{100 * r.gap:+.1f} pts"
        passes = "yes" if r.passes else ("no" if r.rule in RULES else "")
        lines.append(
            f"| {LABELS[r.rule]} | {_pct(r.cagr)} | {_pct(monthly)} | {vs} | "
            f"{_pct(r.max_drawdown)} | {_pct(r.worst_year)} | {_pct(r.months_2pct)} | "
            f"{_pct(r.months_5pct)} | {r.trades_per_year:.1f} | {_pct(r.charges_per_year)} | "
            f"Rs {r.tax_paid:,.0f} | {passes} |"
        )
    lines += [
        "",
        "A rule passes if its yearly return is at least 2 points above holding all 10, or",
        "no more than 1 point below it with a largest fall no more than 2/3 as deep.",
        "Charges a year are a share of the starting Rs 10 lakh.",
    ]
    return "\n".join(lines) + "\n"
