"""Hold all 10, but use the yearly long-term exemption (rule book R24,
results/harvest/PLAN.md): on the last trading day of March, sell long-held shares
whose gains fit in what is left of the exemption, and buy them back at the next open.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.picking.portfolio import Portfolio
from forecasting.timing.account import AccountResult, Trade
from forecasting.timing.tax import TaxRules, financial_year
from forecasting.trading.costs import DELIVERY_COSTS, CostModel

SAFETY = 0.995  # stop just short of the exemption: charges are estimated before the sale


@dataclass
class HarvestLog:
    rows: list[dict] = field(default_factory=list)  # one per harvest: date, gain, sold, gap
    end_gains: tuple[float, float] = (0.0, 0.0)  # (short-term, long-term) if sold at the end


def _plan_sales(pf: Portfolio, day, prices: pd.Series, room: float) -> dict[str, int]:
    """Shares to sell per stock: long-term lots with a gain, oldest first, within ``room``."""
    lots = sorted(
        (lot.bought, sym, k, lot)
        for sym in pf.held
        for k, lot in enumerate(pf.lots[sym])
        if pf.rules.is_long_term(lot.bought, day)
    )
    plan: dict[str, int] = {}
    stopped: set[str] = set()  # a partly sold lot: later lots of that stock are not FIFO-next
    for _, sym, _, lot in lots:
        if sym in stopped or room <= 0:
            continue
        price = prices[sym]
        per_share_charges = pf._charges(lot.qty * price, False)[0] / lot.qty
        gain = price - lot.basis / lot.qty - per_share_charges
        if gain <= 0:
            stopped.add(sym)  # FIFO would sell this losing lot first
            continue
        n = min(lot.qty, math.floor(room / gain))
        if n <= 0:
            stopped.add(sym)
            continue
        plan[sym] = plan.get(sym, 0) + n
        room -= n * gain
        if n < lot.qty:
            stopped.add(sym)
    return plan


def run_harvest(
    data: dict[str, pd.DataFrame],
    start: pd.Timestamp,
    end: pd.Timestamp,
    *,
    harvest: bool = True,
    no_harvest_from: pd.Timestamp | None = None,  # e.g. within 12 months of a planned sale
    capital: float = 1_000_000.0,
    costs: CostModel | None = None,
    rules: TaxRules | None = None,
) -> tuple[AccountResult, HarvestLog]:
    costs = costs or CostModel.from_yaml(DELIVERY_COSTS)
    rules = rules or TaxRules()
    dates = None
    for df in data.values():
        dates = df.index if dates is None else dates.intersection(df.index)
    opens = pd.DataFrame({s: df["open"] for s, df in data.items()}).reindex(dates)
    closes = pd.DataFrame({s: df["close"] for s, df in data.items()}).reindex(dates)
    positions = np.flatnonzero((dates >= start) & (dates <= end))
    if len(positions) == 0:
        raise ValueError("no trading days in the period")
    march_last = {
        d for d, nxt in zip(dates[:-1], dates[1:], strict=True) if d.month == 3 and nxt.month != 3
    }
    pf, log = Portfolio(capital, costs, rules), HarvestLog()
    values, invested, taxes = [], [], []
    fy = financial_year(dates[positions[0]].date())
    rebuy: dict[str, int] = {}
    for n_day, i in enumerate(positions):
        day, o = dates[i].date(), opens.iloc[i]
        if financial_year(day) != fy:
            tax = pf.ledger.close_year(fy)
            taxes.append((fy, tax))
            fy = financial_year(day)
            if tax > pf.cash and pf.held:
                big = max(pf.held, key=lambda s: pf.qty(s) * o[s])
                pf.sell(big, day, o[big], math.ceil((tax - pf.cash) / (o[big] * 0.997)) + 1)
            pf.cash -= tax
        if n_day == 0:
            budget = pf.cash / len(data)
            for sym in data:
                pf.buy(sym, day, o[sym], budget)
        if rebuy:
            gap = 0.0
            for sym, qty in rebuy.items():
                cost = qty * o[sym] + pf._charges(qty * o[sym], True)[0]
                pf.buy(sym, day, o[sym], cost)
                gap += qty * (o[sym] - log.rows[-1]["sell_open"][sym])
            log.rows[-1]["gap_inr"] = gap
            rebuy = {}
        allowed = no_harvest_from is None or dates[i] < no_harvest_from
        if harvest and allowed and dates[i] in march_last and i + 1 < len(dates) and dates[i] < end:
            room = (rules.ltcg_exempt_inr - max(pf.ledger.lt, 0.0)) * SAFETY
            plan = _plan_sales(pf, day, o, room)
            if plan:
                before = pf.ledger.lt
                for sym, qty in plan.items():
                    pf.sell(sym, day, o[sym], qty)
                log.rows.append(
                    {
                        "date": str(day),
                        "gain_realised": pf.ledger.lt - before,
                        "notional_sold": float(sum(q * o[s] for s, q in plan.items())),
                        "sell_open": {s: float(o[s]) for s in plan},
                    }
                )
                rebuy = plan
        values.append(pf.walk_away_value(fy, closes.iloc[i], day))
        invested.append(bool(pf.held))
    last = dates[positions[-1]]
    st = lt = 0.0
    for sym in pf.held:
        _, s_gain, l_gain = pf._sale(sym, closes.loc[last, sym], last.date())
        st, lt = st + s_gain, lt + l_gain
    log.end_gains = (st, lt)
    for sym in pf.held:
        first, cost = pf.opened[sym]
        notional = pf.qty(sym) * closes.loc[last, sym]
        pf.trades.append(
            Trade(first, last.date(), cost, notional - pf._charges(notional, False)[0], "end")
        )
    index = dates[positions]
    res = AccountResult(
        value=pd.Series(values, index=index),
        invested=pd.Series(invested, index=index),
        trades=pf.trades,
        taxes=taxes,
        charges=pf.charges,
    )
    return res, log


def _cagr(v: pd.Series, capital: float = 1_000_000.0) -> float:
    years = (v.index[-1] - v.index[0]).days / 365.25
    return float((v.iloc[-1] / capital) ** (1 / years) - 1)


def harvest_study(daily_root: Path, out: Path) -> Path:
    from forecasting.data.kite_backfill import load_daily
    from forecasting.picking.study import MARKET, PERIODS
    from forecasting.timing.study import prepare

    data = prepare(load_daily(daily_root))
    stocks = {s: df for s, df in data.items() if s != MARKET}
    rules = TaxRules.from_yaml()
    lines = [
        "# Using the yearly long-term exemption: results (rule book R24)",
        "",
        "Plan: [PLAN.md](PLAN.md). Rs 10 lakh in the 10 stocks, held, with and without the",
        "March sell-and-buy-back. After delivery charges, slippage and today's tax rules;",
        "after-tax walk-away value. Dividends not included.",
        "",
        "| period | plain hold: end value | with harvesting | gain | yearly return, plain "
        "| with harvesting | harvests | gains realised tax-free | extra charges "
        "| one-day buy-back gap | passes |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for name, span in PERIODS.items():
        plain, _ = run_harvest(stocks, *span, harvest=False, rules=rules)
        harv, log = run_harvest(stocks, *span, harvest=True, rules=rules)
        gain = harv.value.iloc[-1] - plain.value.iloc[-1]
        realised = sum(r["gain_realised"] for r in log.rows)
        gap = sum(r.get("gap_inr", 0.0) for r in log.rows)
        lines.append(
            f"| {name} ({span[0].date()} to {span[1].date()}) | Rs {plain.value.iloc[-1]:,.0f} | "
            f"Rs {harv.value.iloc[-1]:,.0f} | Rs {gain:+,.0f} | {100 * _cagr(plain.value):.2f}% | "
            f"{100 * _cagr(harv.value):.2f}% | {len(log.rows)} | Rs {realised:,.0f} | "
            f"Rs {harv.charges - plain.charges:,.0f} | Rs {gap:+,.0f} | "
            f"{'yes' if gain > 0 else 'no'} |"
        )
    lines += [
        "",
        "The one-day gap is what the buy-back cost or saved because the price moved",
        "overnight (positive = paid more to buy back than the sale fetched).",
        "",
        "## After the result: why the 3-year period lost (explanation, not a test)",
        "",
        "Gains left in each account if everything were sold on the last day, and the same",
        "rule with no harvest in the 12 months before that sale (rule book R25, written",
        "after seeing the table above; it needs a test on other data).",
        "",
        "| period | plain hold: short-term / long-term gains at the end | with harvesting "
        "| R25: no harvest in the last 12 months | R25 gain over plain hold |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, span in PERIODS.items():
        plain, plog = run_harvest(stocks, *span, harvest=False, rules=rules)
        _, hlog = run_harvest(stocks, *span, harvest=True, rules=rules)
        cut = span[1] - pd.DateOffset(months=12)
        r25, rlog = run_harvest(stocks, *span, rules=rules, no_harvest_from=cut)
        fmt = "Rs {:,.0f} / Rs {:,.0f}".format
        lines.append(
            f"| {name} | {fmt(*plog.end_gains)} | {fmt(*hlog.end_gains)} | {fmt(*rlog.end_gains)} "
            f"| Rs {r25.value.iloc[-1] - plain.value.iloc[-1]:+,.0f} |"
        )
    lines += [
        "",
        "Shares bought back in April are short-term for 12 months. Selling everything",
        "within that time taxes their gains at 20% with no exemption, where plain holding",
        "would have had long-term gains and one more Rs 1.25 lakh exemption at the sale.",
    ]
    out.mkdir(parents=True, exist_ok=True)
    path = out / "results.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    print(harvest_study(Path("data/kite_daily"), Path("results/harvest")).read_text())
