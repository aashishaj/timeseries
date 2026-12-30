"""Why did momentum lose for 17 years and win for the last 3? (rule book R19/R20)

Explanation on data already seen, not a test: nothing here can confirm or reject a
rule. The split at 2021 was chosen after looking at the year-by-year table.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.picking.portfolio import run_portfolio
from forecasting.picking.study import CAPITAL, MARKET, pick_schedule, run_rule
from forecasting.timing.study import prepare
from forecasting.timing.tax import TaxRules
from forecasting.trading.costs import DELIVERY_COSTS, CostModel

FULL = (pd.Timestamp("2007-02-13"), pd.Timestamp("2026-11-23"))
ERAS = {
    "2007-2020": (pd.Timestamp("2007-02-13"), pd.Timestamp("2020-12-31")),
    "2021-2026": (pd.Timestamp("2021-01-01"), pd.Timestamp("2026-11-23")),
}
QUARTERS = {"Mar/Jun/Sep/Dec": (3, 6, 9, 12), "Jan/Apr/Jul/Oct": (1, 4, 7, 10),
            "Feb/May/Aug/Nov": (2, 5, 8, 11)}  # fmt: skip
FREE = CostModel(
    brokerage_rate=0, brokerage_cap_inr=0, stt_sell_rate=0, exchange_rate=0, sebi_rate=0,
    stamp_buy_rate=0, gst_rate=0, slippage_bps=0,
)  # fmt: skip
NO_TAX = TaxRules(stcg_rate=0, ltcg_rate=0, cess_rate=0)


def _cagr(value: pd.Series) -> float:
    years = (value.index[-1] - value.index[0]).days / 365.25
    return float((value.iloc[-1] / CAPITAL) ** (1 / years) - 1)


def yearly(values: pd.DataFrame, start: pd.Timestamp) -> pd.DataFrame:
    first = pd.DataFrame({k: [CAPITAL] for k in values}, index=[start - pd.Timedelta(days=1)])
    y = pd.concat([first, values]).resample("YE").last().pct_change().dropna()
    y.index = y.index.year
    return y


def momentum_analysis(daily_root: Path, out: Path) -> Path:
    from forecasting.data.kite_backfill import load_daily

    data = prepare(load_daily(daily_root))
    stocks = {s: df for s, df in data.items() if s != MARKET}
    rules, costs = TaxRules.from_yaml(), CostModel.from_yaml(DELIVERY_COSTS)
    lines = [
        "# Momentum: why it lost for 17 years and won for the last 3",
        "",
        "Explanation on data already seen (2007-2026), not a test. Rule book cards R19",
        "(monthly) and R20 (quarterly). The 2021 split below was chosen after seeing the",
        "year-by-year table, so it describes what happened; it proves nothing.",
        "",
    ]

    # 1. year by year, one continuous account per rule
    values = pd.DataFrame(
        {k: run_rule(data, k, FULL, rules).value for k in ["MOM-M", "MOM-Q", "B10", "NIFTY"]}
    )
    y = yearly(values, FULL[0])
    lines += [
        "## 1. Year by year (after charges and tax, one account run straight through)",
        "",
        "| year | momentum monthly | momentum quarterly | hold all 10 | NIFTYBEES "
        "| quarterly minus hold all 10 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for yr, r in y.iterrows():
        lines.append(
            f"| {yr} | {100 * r['MOM-M']:+.1f}% | {100 * r['MOM-Q']:+.1f}% | "
            f"{100 * r['B10']:+.1f}% | {100 * r['NIFTY']:+.1f}% | "
            f"{100 * (r['MOM-Q'] - r['B10']):+.1f} pts |"
        )
    gap = y["MOM-Q"] - y["B10"]
    early, late = gap[gap.index <= 2020], gap[gap.index >= 2021]
    lines += [
        "",
        f"- Quarterly momentum beat holding all 10 in **{int((gap > 0).sum())} of "
        f"{len(gap)} years**: {int((early > 0).sum())} of {len(early)} up to 2020, "
        f"{int((late > 0).sum())} of {len(late)} from 2021.",
        f"- Link between the yearly gap and the market's own year: correlation "
        f"{np.corrcoef(gap, y['NIFTY'])[0, 1]:+.2f} (none). Momentum's wins and losses "
        "are not explained by up or down markets.",
        "",
    ]

    # 2. sensitivity: number of picks and which months the quarter ends on
    lines += [
        "## 2. Does the result survive small changes?",
        "",
        "Quarterly momentum, yearly return after charges and tax minus holding all 10, "
        "in points. The plan fixed 3 picks and Mar/Jun/Sep/Dec; the rest are checks of "
        "how fragile that choice is.",
        "",
        "| picks | quarter ends | 2007-2020 | 2021-2026 |",
        "|---:|---|---:|---:|",
    ]
    hold = {e: _cagr(run_rule(data, "B10", span, rules).value) for e, span in ERAS.items()}
    grid = []
    for n in (2, 3, 4, 5):
        for qname, months in QUARTERS.items():
            picks = pick_schedule(stocks, "MOM-Q", n_picks=n, quarter_months=months)
            row = {"picks": n, "quarters": qname}
            for era, span in ERAS.items():
                v = run_portfolio(stocks, picks, *span, costs=costs, rules=rules).value
                row[era] = _cagr(v) - hold[era]
            grid.append(row)
            lines.append(
                f"| {n} | {qname} | {100 * row['2007-2020']:+.1f} | {100 * row['2021-2026']:+.1f} |"
            )
    g = pd.DataFrame(grid)
    lines += [
        "",
        f"- 2007-2020: {int((g['2007-2020'] > 0).sum())} of {len(g)} versions beat holding "
        f"all 10. 2021-2026: {int((g['2021-2026'] > 0).sum())} of {len(g)}.",
        "",
    ]

    # 3. what charges and tax take
    lines += [
        "## 3. What charges and tax take (quarterly, 3 picks)",
        "",
        "| era | before charges and tax | after | hold all 10, before | hold all 10, after |",
        "|---|---:|---:|---:|---:|",
    ]
    picks = pick_schedule(stocks, "MOM-Q")
    all10 = pd.Series([tuple(stocks)], index=[min(df.index[0] for df in stocks.values())])
    for era, span in ERAS.items():
        gross = _cagr(run_portfolio(stocks, picks, *span, costs=FREE, rules=NO_TAX).value)
        net = _cagr(run_portfolio(stocks, picks, *span, costs=costs, rules=rules).value)
        hg = _cagr(run_portfolio(stocks, all10, *span, costs=FREE, rules=NO_TAX).value)
        lines.append(
            f"| {era} | {100 * gross:.1f}% | {100 * net:.1f}% | {100 * hg:.1f}% | "
            f"{100 * hold[era]:.1f}% |"
        )
    lines.append("")

    # 4. which stocks it held
    lines += [
        "## 4. Which stocks it held (share of quarters, 3 picks, Mar/Jun/Sep/Dec)",
        "",
        "| stock | 2007-2020 | 2021-2026 | stock's own yearly return 2007-2020 | 2021-2026 |",
        "|---|---:|---:|---:|---:|",
    ]
    held = {}
    for era, (a, b) in ERAS.items():
        p = picks[(picks.index >= a - pd.DateOffset(months=3)) & (picks.index <= b)]
        held[era] = {s: float(np.mean([s in x for x in p])) for s in stocks}
    for s in sorted(stocks, key=lambda s: -held["2021-2026"][s]):
        own = []
        for a, b in ERAS.values():
            c = stocks[s]["close"]
            c = c[(c.index >= a) & (c.index <= b)]
            own.append((c.iloc[-1] / c.iloc[0]) ** (365.25 / (c.index[-1] - c.index[0]).days) - 1)
        lines.append(
            f"| {s} | {100 * held['2007-2020'][s]:.0f}% | {100 * held['2021-2026'][s]:.0f}% | "
            f"{100 * own[0]:.1f}% | {100 * own[1]:.1f}% |"
        )
    lines.append("")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "momentum_analysis.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    print(momentum_analysis(Path("data/kite_daily"), Path("results/picking")).read_text())
