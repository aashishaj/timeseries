"""The 40-stock test (results/wide/PLAN.md): the rule book's decision rules on the
NIFTY 50 stocks outside the project's 10, which no rule had seen."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.picking.harvest import run_harvest
from forecasting.picking.portfolio import run_portfolio
from forecasting.picking.study import extra_metrics, pick_schedule
from forecasting.timing.account import run_account
from forecasting.timing.rules import signals
from forecasting.timing.study import CAPITAL, LABELS, RULES, metrics, prepare
from forecasting.timing.tax import TaxRules

END = pd.Timestamp("2026-12-29")
B_START = pd.Timestamp("2007-02-13")
B_LISTED_BY = pd.Timestamp("2006-01-31")
EXCLUDED = {
    "BAJFINANCE": "alternating +100% / -50% records in 2005-2009",
    "ADANIENT": "unadjusted demerger on 2015-06-03 (-42%)",
}
MIN_YEARS_A = 3.0
PICK_SHARE = 0.30
CARD = {"T": "R12", "V": "R13", "TV": "R14", "T+take-profit": "R15", "T+stop-loss": "R16"}
PICK_CARD = {"MOM-M": "R19", "MOM-Q": "R20", "LOWVOL-Q": "R21"}
PICK_LABEL = {
    "MOM-M": "Momentum, monthly",
    "MOM-Q": "Momentum, quarterly",
    "LOWVOL-Q": "Lowest forecast volatility, quarterly",
    "HOLD": "Hold all, equal amounts",
}


def _cagr(v: pd.Series) -> float:
    years = (v.index[-1] - v.index[0]).days / 365.25
    return float((v.iloc[-1] / CAPITAL) ** (1 / years) - 1)


def _pct(x: float, plus: bool = False) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    return f"{100 * x:+.1f}%" if plus else f"{100 * x:.1f}%"


def test_a(data: dict[str, pd.DataFrame], rules: TaxRules) -> tuple[pd.DataFrame, list[str]]:
    rows, skipped = [], []
    for sym, df in sorted(data.items()):
        sig = signals(df)
        ready = sig[["T", "V", "TV"]].dropna().index
        if len(ready) == 0:
            skipped.append(f"{sym}: signals never ready")
            continue
        later = df.index[df.index > ready[0]]
        start = later[0] if len(later) else None
        if start is None or (END - start).days / 365.25 < MIN_YEARS_A:
            skipped.append(f"{sym}: under {MIN_YEARS_A:.0f} years after signals are ready")
            continue
        base = None
        for rule, (col, tp, sl) in RULES.items():
            res = run_account(df, sig[col], start, END, rules=rules, take_profit=tp, stop_loss=sl)
            m = metrics(res, rules)
            if rule == "B":
                base = m
            rows.append({"instrument": sym, "rule": rule, **m})
        for r in rows[-len(RULES) :]:
            r["gap"] = r["cagr"] - base["cagr"]
            r["dd_ratio"] = r["max_drawdown"] / base["max_drawdown"]
            r["passes"] = r["rule"] != "B" and (
                r["gap"] >= 0.02 or (r["gap"] >= -0.01 and r["dd_ratio"] <= 2 / 3)
            )
    return pd.DataFrame(rows), skipped


def test_b(stocks: dict[str, pd.DataFrame], rules: TaxRules):
    n = round(PICK_SHARE * len(stocks))
    first = min(df.index[0] for df in stocks.values())
    hold = pd.Series([tuple(stocks)], index=[first])
    accounts = {"HOLD": hold}
    for rule in PICK_CARD:
        accounts[rule] = pick_schedule(stocks, rule, n_picks=n)
    eras = {
        "2007-2026": (B_START, END),
        "2007-2020": (B_START, pd.Timestamp("2020-12-31")),
        "2021-2026": (pd.Timestamp("2021-01-01"), END),
    }
    rows = []
    for name, picks in accounts.items():
        for era, span in eras.items():
            res = run_portfolio(stocks, picks, *span, rules=rules)
            rows.append({"rule": name, "era": era, **metrics(res, rules), **extra_metrics(res)})
    t = pd.DataFrame(rows)
    base = t[t["rule"] == "HOLD"].set_index("era")
    t["gap"] = t["cagr"] - t["era"].map(base["cagr"])
    t["dd_ratio"] = t["max_drawdown"] / t["era"].map(base["max_drawdown"])
    t["passes"] = (t["rule"] != "HOLD") & (
        (t["gap"] >= 0.02) | ((t["gap"] >= -0.01) & (t["dd_ratio"] <= 2 / 3))
    )
    calendars = []
    for qname, months in {
        "Jan/Apr/Jul/Oct": (1, 4, 7, 10),
        "Feb/May/Aug/Nov": (2, 5, 8, 11),
    }.items():
        picks = pick_schedule(stocks, "MOM-Q", n_picks=n, quarter_months=months)
        res = run_portfolio(stocks, picks, B_START, END, rules=rules)
        calendars.append((qname, _cagr(res.value) - float(base.loc["2007-2026", "cagr"])))
    return t, n, calendars


def test_c(stocks: dict[str, pd.DataFrame], rules: TaxRules) -> list[dict]:
    out = []
    for span in ((B_START, END), (pd.Timestamp("2023-12-29"), END)):
        plain, _ = run_harvest(stocks, *span, harvest=False, rules=rules)
        r25, log = run_harvest(
            stocks, *span, rules=rules, no_harvest_from=span[1] - pd.DateOffset(months=12)
        )
        out.append(
            {
                "period": f"{span[0].date()} to {span[1].date()}",
                "plain": float(plain.value.iloc[-1]),
                "r25": float(r25.value.iloc[-1]),
                "harvests": len(log.rows),
                "realised": float(sum(r["gain_realised"] for r in log.rows)),
                "extra_charges": float(r25.charges - plain.charges),
                "end_short_term": log.end_gains[0],
            }
        )
    return out


def run_wide(daily_root: Path, out: Path) -> Path:
    from forecasting.data.kite_backfill import load_daily

    data = {s: df for s, df in prepare(load_daily(daily_root)).items() if s not in EXCLUDED}
    rules = TaxRules.from_yaml()
    out.mkdir(parents=True, exist_ok=True)

    a, skipped = test_a(data, rules)
    a.to_csv(out / "test_a_timing.csv", index=False)
    stocks = {s: df for s, df in data.items() if df.index[0] <= B_LISTED_BY}
    b, n_picks, calendars = test_b(stocks, rules)
    b.to_csv(out / "test_b_picking.csv", index=False)
    c = test_c(stocks, rules)

    n_a = a["instrument"].nunique()
    lines = [
        "# The 40-stock test: results",
        "",
        "Plan, data check and exclusions: [PLAN.md](PLAN.md). After Zerodha delivery",
        "charges, slippage and today's income tax rules; after-tax walk-away value; no",
        "dividends. These are today's NIFTY 50 members (survivorship, see the plan).",
        f"Left out by the data check: {', '.join(f'{k} ({v})' for k, v in EXCLUDED.items())}.",
        "",
        f"## Test A: timing rules, each of {n_a} stocks its own account",
        "",
        f"Left out of Test A: {'; '.join(skipped) or 'none'}.",
        "",
        "| card | rule | stocks passing | needed (60%) | median yearly return vs buy and hold "
        "| median largest fall vs buy and hold | trades a year | passes |",
        "|---|---|---|---|---|---|---|---|",
    ]
    need = int(np.ceil(0.6 * n_a))
    for rule in [r for r in RULES if r != "B"]:
        g = a[a["rule"] == rule]
        k = int(g["passes"].sum())
        lines.append(
            f"| {CARD[rule]} | {LABELS[rule]} | {k} of {n_a} | {need} | "
            f"{100 * g['gap'].median():+.1f} points | "
            f"{100 * g['dd_ratio'].median():.0f}% as deep | "
            f"{g['trades_per_year'].mean():.1f} | {'yes' if k >= need else 'no'} |"
        )
    bh = a[a["rule"] == "B"]
    lines += [
        "",
        f"Buy and hold across these stocks: median {_pct(bh['cagr'].median())} a year after "
        f"tax, median largest fall {_pct(bh['max_drawdown'].median())}.",
        "",
        f"## Test B: stock-picking rules on the {len(stocks)} stocks with prices from 2005",
        "",
        f"{n_picks} picks (30% of {len(stocks)}); benchmark: equal amounts in all {len(stocks)},"
        " held. The test is 2007-2026; the two shorter periods are for information.",
        "",
        "| card | rule | period | yearly return | as a monthly rate | vs holding all "
        "| largest fall | months +2% | months +5% | trades a year | passes |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in b.itertuples():
        card = PICK_CARD.get(r.rule, "")
        test = r.era == "2007-2026" and r.rule != "HOLD"
        verdict = ("yes" if r.passes else "no") if test else ("" if r.rule == "HOLD" else "(info)")
        vs = "" if r.rule == "HOLD" else f"{100 * r.gap:+.1f} pts"
        lines.append(
            f"| {card} | {PICK_LABEL[r.rule]} | {r.era} | {_pct(r.cagr)} | "
            f"{_pct((1 + r.cagr) ** (1 / 12) - 1)} | {vs} | {_pct(r.max_drawdown)} | "
            f"{_pct(r.months_2pct)} | {_pct(r.months_5pct)} | {r.trades_per_year:.1f} | {verdict} |"
        )
    lines += [
        "",
        "Momentum quarterly on the other quarter-end calendars, 2007-2026, against holding "
        "all (information): "
        + "; ".join(f"{q}: {100 * g:+.1f} points" for q, g in calendars)
        + ".",
        "",
        "## Test C: R25, the yearly exemption except in the last 12 months",
        "",
        "| period | plain hold: end value | with R25 | gain | harvests "
        "| gains realised tax-free | extra charges | short-term gains at the end | passes |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in c:
        lines.append(
            f"| {r['period']} | Rs {r['plain']:,.0f} | Rs {r['r25']:,.0f} | "
            f"Rs {r['r25'] - r['plain']:+,.0f} | {r['harvests']} | Rs {r['realised']:,.0f} | "
            f"Rs {r['extra_charges']:,.0f} | Rs {r['end_short_term']:,.0f} | "
            f"{'yes' if r['r25'] > r['plain'] else 'no'} |"
        )
    lines += [
        "",
        f"R25 passes the test: {'yes' if all(r['r25'] > r['plain'] for r in c) else 'no'} "
        "(it must gain in both periods).",
    ]
    path = out / "results.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    print(run_wide(Path("data/kite_daily_n50"), Path("results/wide")).read_text())
