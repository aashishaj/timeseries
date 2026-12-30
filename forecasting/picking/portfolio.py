"""Day-by-day simulation of one Rs-denominated delivery account holding several stocks.

The same accounting as :mod:`forecasting.timing.account`, for many stocks sharing one
cash balance and one tax ledger:

* A pick decided at the close of a signal day is executed at the next open, in whole
  shares. Stocks leaving the pick are sold in full; stocks staying are kept as they
  are; the cash is split equally between the stocks entering.
* Lots are matched first in, first out, per stock. STT is not deductible from gains;
  the other charges are.
* Tax for a financial year is paid on its first trading day after 31 March, selling
  shares of the largest holding if the cash is short.
* ``value`` is the after-tax walk-away value each evening: cash, plus every holding
  sold at the close net of charges, minus the tax this year would owe with those
  sales included.
"""

from __future__ import annotations

import datetime as dt
import math
from collections.abc import Mapping

import numpy as np
import pandas as pd

from forecasting.timing.account import AccountResult, Lot, Trade
from forecasting.timing.tax import TaxLedger, TaxRules, financial_year
from forecasting.trading.costs import CostModel


class Portfolio:
    def __init__(self, capital: float, costs: CostModel, rules: TaxRules) -> None:
        self.cash = float(capital)
        self.costs, self.rules = costs, rules
        self.lots: dict[str, list[Lot]] = {}
        self.opened: dict[str, tuple[dt.date, float]] = {}  # symbol -> (date, total cost)
        self.ledger = TaxLedger(rules)
        self.charges = 0.0
        self.trades: list[Trade] = []

    def qty(self, sym: str) -> int:
        return sum(lot.qty for lot in self.lots.get(sym, []))

    @property
    def held(self) -> list[str]:
        return [s for s in self.lots if self.qty(s) > 0]

    def _charges(self, notional: float, buy: bool) -> tuple[float, float]:
        """(all charges, STT part) for one order."""
        total = float(self.costs.side(np.array([notional]), buy=buy)[0])
        stt = notional * (self.costs.stt_buy_rate if buy else self.costs.stt_sell_rate)
        return total, stt

    def buy(self, sym: str, day: dt.date, price: float, budget: float) -> None:
        """Buy as many whole shares as ``budget`` (capped at the cash) pays for."""
        budget = min(budget, self.cash)
        qty = math.floor(budget / (price * 1.003))
        while qty > 0 and qty * price + self._charges(qty * price, True)[0] > budget:
            qty -= 1
        while (qty + 1) * price + self._charges((qty + 1) * price, True)[0] <= budget:
            qty += 1
        if qty <= 0:
            return
        notional = qty * price
        total, stt = self._charges(notional, True)
        self.cash -= notional + total
        self.charges += total
        self.lots.setdefault(sym, []).append(Lot(day, qty, notional + total - stt))
        first, cost = self.opened.get(sym, (day, 0.0))
        self.opened[sym] = (first, cost + notional + total)

    def sell(self, sym: str, day: dt.date, price: float, qty: int | None = None) -> float:
        """Sell ``qty`` shares of ``sym`` (all if None), oldest lots first."""
        held = self.qty(sym)
        qty = held if qty is None else min(qty, held)
        if qty <= 0:
            return 0.0
        notional = qty * price
        total, stt = self._charges(notional, False)
        deductible = total - stt
        lots, left = self.lots[sym], qty
        while left:
            lot = lots[0]
            take = min(left, lot.qty)
            basis = lot.basis * take / lot.qty
            gain = take * price - deductible * take / qty - basis
            self.ledger.record(gain, self.rules.is_long_term(lot.bought, day))
            lot.basis -= basis
            lot.qty -= take
            left -= take
            if lot.qty == 0:
                lots.pop(0)
        proceeds = notional - total
        self.cash += proceeds
        self.charges += total
        first, cost = self.opened[sym]
        if qty == held:
            self.trades.append(Trade(first, day, cost, proceeds, "signal"))
            del self.opened[sym], self.lots[sym]
        else:  # partial sale (to pay tax): the rest of the position keeps its share of cost
            self.opened[sym] = (first, cost * (held - qty) / held)
        return proceeds

    def _sale(self, sym: str, price: float, day: dt.date) -> tuple[float, float, float]:
        """(net proceeds, short-term gain, long-term gain) if ``sym`` were sold now."""
        qty = self.qty(sym)
        notional = qty * price
        total, stt = self._charges(notional, False)
        st = lt = 0.0
        for lot in self.lots[sym]:
            gain = lot.qty * price - (total - stt) * lot.qty / qty - lot.basis
            if self.rules.is_long_term(lot.bought, day):
                lt += gain
            else:
                st += gain
        return notional - total, st, lt

    def walk_away_value(self, fy: int, prices: Mapping[str, float], day: dt.date) -> float:
        value, extra_st, extra_lt = self.cash, 0.0, 0.0
        for sym in self.held:
            proceeds, st, lt = self._sale(sym, prices[sym], day)
            value += proceeds
            extra_st += st
            extra_lt += lt
        return value - self.ledger.tax_for(fy, extra_st, extra_lt)


def run_portfolio(
    data: Mapping[str, pd.DataFrame],
    picks: pd.Series,
    start: pd.Timestamp,
    end: pd.Timestamp,
    *,
    capital: float = 1_000_000.0,
    costs: CostModel | None = None,
    rules: TaxRules | None = None,
) -> AccountResult:
    """Simulate ``picks`` (signal date -> tuple of symbols, decided at that close)."""
    from forecasting.trading.costs import DELIVERY_COSTS

    costs = costs or CostModel.from_yaml(DELIVERY_COSTS)
    rules = rules or TaxRules()
    dates = None
    for df in data.values():
        dates = df.index if dates is None else dates.intersection(df.index)
    opens = pd.DataFrame({s: df["open"] for s, df in data.items()}).reindex(dates)
    closes = pd.DataFrame({s: df["close"] for s, df in data.items()}).reindex(dates)
    positions = np.flatnonzero((dates >= start) & (dates <= end))
    if len(positions) == 0 or positions[0] == 0:
        raise ValueError("the period needs at least one day of history before it")
    picks = picks.sort_index()
    before = picks[picks.index < dates[positions[0]]]
    if before.empty:
        raise ValueError("no pick is available before the period starts")
    pf = Portfolio(capital, costs, rules)
    values, invested, taxes = [], [], []
    fy = financial_year(dates[positions[0]].date())
    target: tuple[str, ...] | None = tuple(before.iloc[-1])  # bought at the first open
    for i in positions:
        day = dates[i].date()
        o = opens.iloc[i]
        if financial_year(day) != fy:
            tax = pf.ledger.close_year(fy)
            taxes.append((fy, tax))
            fy = financial_year(day)
            if tax > pf.cash and pf.held:
                big = max(pf.held, key=lambda s: pf.qty(s) * o[s])
                need = tax - pf.cash
                pf.sell(big, day, o[big], math.ceil(need / (o[big] * 0.997)) + 1)
            pf.cash -= tax
        if i != positions[0] and dates[i - 1] in picks.index:
            target = tuple(picks[dates[i - 1]])
        if target is not None:
            for sym in pf.held:
                if sym not in target:
                    pf.sell(sym, day, o[sym])
            entering = [s for s in target if pf.qty(s) == 0]
            if entering and pf.cash > 0:
                budget = pf.cash / len(entering)
                for sym in entering:
                    pf.buy(sym, day, o[sym], budget)
            target = None
        c = closes.iloc[i]
        values.append(pf.walk_away_value(fy, c, day))
        invested.append(bool(pf.held))
    last = dates[positions[-1]]
    for sym in pf.held:  # count open positions as trades closed at the last close
        first, cost = pf.opened[sym]
        notional = pf.qty(sym) * closes.loc[last, sym]
        proceeds = notional - pf._charges(notional, False)[0]
        pf.trades.append(Trade(first, last.date(), cost, proceeds, "end"))
    index = dates[positions]
    return AccountResult(
        value=pd.Series(values, index=index),
        invested=pd.Series(invested, index=index),
        trades=pf.trades,
        taxes=taxes,
        charges=pf.charges,
    )
