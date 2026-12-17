"""Minute-by-minute replay with next-minute fills and explicit account reconciliation.

This is a bar execution model, not a claim of executable live fills. Signals see
completed candles only. Entry quantity is fixed before the fill; an unaffordable
gap cancels it. Stops and targets are close-triggered, not guaranteed limit fills.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from forecasting.data.calendar import IST

VERSION = "paper-v1"
STRATEGIES = ("cash", "opening_breakout", "opening_reversion")
PRICE_COLUMNS = ["open", "high", "low", "close"]


@dataclass(frozen=True)
class PaperConfig:
    capital: float = 1000.0
    target: float = 0.02
    stop: float = 0.01
    tax_reserve_rate: float = 0.312
    daily_overhead: float = 0.0
    slippage_bps: float = 5.0
    participation: float = 0.01
    opening_minutes: int = 15
    entry_deadline: int = 285  # 14:00, measured from 09:15
    exit_minute: int = 345  # 15:00; before broker auto square-off

    def __post_init__(self):
        for key in (
            "capital",
            "target",
            "stop",
            "tax_reserve_rate",
            "daily_overhead",
            "slippage_bps",
            "participation",
        ):
            if not math.isfinite(getattr(self, key)):
                raise ValueError(f"{key} must be finite")
        if self.capital <= 0 or not 0 < self.target < 1 or not 0 < self.stop < 1:
            raise ValueError("positive capital and target/stop between 0 and 1 required")
        if not 0 <= self.tax_reserve_rate < 1 or self.daily_overhead < 0:
            raise ValueError("invalid tax reserve or overhead")
        if not 0 <= self.slippage_bps <= 100 or not 0 < self.participation <= 0.1:
            raise ValueError("invalid slippage or volume participation")
        if not all(
            isinstance(x, int)
            for x in (self.opening_minutes, self.entry_deadline, self.exit_minute)
        ):
            raise ValueError("minute settings must be integers")
        if not 2 <= self.opening_minutes < self.entry_deadline < self.exit_minute <= 345:
            raise ValueError("invalid entry/exit schedule")


def fees(notional: float, buy: bool) -> dict[str, float]:
    """NSE intraday scenario, verified 2026-12-06 at zerodha.com/charges.

    Each component rounded UP to paise (conservative simulation, not a contract
    note replica). Slippage lives in the execution price, never in this function.
    """
    if not math.isfinite(notional) or notional < 0:
        raise ValueError("invalid notional")

    def up(x):
        return math.ceil(round(x, 10) * 100) / 100

    brokerage = up(min(20.0, notional * 0.0003))
    exchange = up(notional * 0.0000307)
    sebi = up(notional * 0.000001)
    ipft = up(notional * 0.01 / 10_000_000)
    return {
        "brokerage": brokerage,
        "exchange": exchange,
        "sebi": sebi,
        "ipft": ipft,
        "gst": up(0.18 * (brokerage + exchange + sebi + ipft)),
        "stt": 0.0 if buy else up(notional * 0.00025),
        "stamp": up(notional * 0.00003) if buy else 0.0,
    }


def fill_price(price: float, buy: bool, cfg: PaperConfig) -> float:
    # No assumed tick size: tick sizes vary by instrument and historical date.
    return price * (1 + (1 if buy else -1) * cfg.slippage_bps / 10_000)


def affordable(cash: float, price: float, cap: int) -> int:
    """Whole shares including entry charges, found without a per-share loop."""
    lo, hi = 0, max(0, min(int(cash // price), cap))
    while lo < hi:
        q = (lo + hi + 1) // 2
        if q * price + sum(fees(q * price, True).values()) <= cash:
            lo = q
        else:
            hi = q - 1
    return lo


def validate_day(candles: pd.DataFrame, symbols: tuple[str, ...], cfg: PaperConfig):
    """Reject ambiguous/incomplete sessions wholesale; never cherry-pick a universe.

    Validation is data qualification only. Failed days stay visible as unscored,
    and invalidate the cumulative account path until repaired and rerun.
    """
    if not symbols or len(set(symbols)) != len(symbols):
        raise ValueError("unique nonempty symbol universe required")
    if candles.empty:
        raise ValueError("no candles")
    ts = candles["ts"]
    if ts.dt.tz is None or ts.dt.tz_convert(IST).dt.date.nunique() != 1:
        raise ValueError("one timezone-aware session required")
    day = ts.dt.tz_convert(IST).dt.date.iloc[0]
    grid = pd.date_range(f"{day} 09:15", periods=cfg.exit_minute + 1, freq="min", tz=IST)
    x = candles[candles["symbol"].isin(symbols) & candles["ts"].between(grid[0], grid[-1])]
    if x.duplicated(["ts", "symbol"]).any():
        raise ValueError("duplicate minute candles")
    index = pd.MultiIndex.from_product([grid, symbols], names=["ts", "symbol"])
    x = x.set_index(["ts", "symbol"]).reindex(index)
    values = x[[*PRICE_COLUMNS, "volume"]].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values[:, :4] <= 0).any():
        raise ValueError("missing or nonfinite/nonpositive minute prices")
    if (x["volume"] < 0).any():
        raise ValueError("negative volume")
    if (
        (x["high"] < x[PRICE_COLUMNS].max(axis=1)) | (x["low"] > x[PRICE_COLUMNS].min(axis=1))
    ).any():
        raise ValueError("inconsistent OHLC")
    return (
        day,
        grid,
        {c: x[c].to_numpy().reshape(len(grid), len(symbols)) for c in [*PRICE_COLUMNS, "volume"]},
    )


def replay_day(
    candles: pd.DataFrame, symbols: tuple[str, ...], strategy: str, cash: float, cfg: PaperConfig
) -> tuple[dict, list[dict]]:
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy}")
    if not math.isfinite(cash) or cash <= 0:
        raise ValueError("account depleted; new capital must be recorded as a new experiment")
    if cash < cfg.daily_overhead:
        raise ValueError("insufficient cash to pay allocated daily overhead; account stopped")
    day, grid, x = validate_day(candles, symbols, cfg)
    initial = cash
    trades = []
    holding = None
    pending = None
    done = strategy == "cash"
    canceled = 0
    opening_high = x["high"][: cfg.opening_minutes].max(axis=0)
    opening_low = x["low"][: cfg.opening_minutes].min(axis=0)
    for t in range(cfg.opening_minutes, cfg.exit_minute + 1):
        # Orders decided at the preceding close execute at this minute's open.
        if pending is not None:
            action, j, qty, signal_ts, reason = pending
            price = fill_price(x["open"][t, j], action == "buy", cfg)
            charges = fees(qty * price, action == "buy")
            # Fill capacity uses preceding candle only, never this candle's future volume.
            capacity = math.floor(cfg.participation * x["volume"][t - 1, j])
            has_prints = x["volume"][t, j] > 0
            if action == "buy":
                if not has_prints or qty > capacity or qty * price + sum(charges.values()) > cash:
                    canceled += 1
                    done = True
                else:
                    cash -= qty * price + sum(charges.values())
                    holding = (j, qty, price)
                    trades.append(
                        {
                            "session": str(day),
                            "side": action,
                            "symbol": symbols[j],
                            "quantity": qty,
                            "signal_ts": str(signal_ts),
                            "fill_ts": str(grid[t]),
                            "reference_price": x["open"][t, j],
                            "fill_price": price,
                            "reason": reason,
                            **charges,
                            "fees": sum(charges.values()),
                            "cash_after": cash,
                        }
                    )
            else:
                if not has_prints or qty > capacity:
                    raise ValueError("exit exceeds prior-minute liquidity; unresolved position")
                cash += qty * price - sum(charges.values())
                trades.append(
                    {
                        "session": str(day),
                        "side": action,
                        "symbol": symbols[j],
                        "quantity": qty,
                        "signal_ts": str(signal_ts),
                        "fill_ts": str(grid[t]),
                        "reference_price": x["open"][t, j],
                        "fill_price": price,
                        "reason": reason,
                        **charges,
                        "fees": sum(charges.values()),
                        "cash_after": cash,
                    }
                )
                holding, done = None, True
            pending = None
        if t == cfg.exit_minute:
            break
        close = x["close"][t]
        if holding is not None:
            j, qty, _ = holding
            px = fill_price(close[j], False, cfg)
            projected = cash + qty * px - sum(fees(qty * px, False).values())
            pnl = projected - initial - cfg.daily_overhead
            after_reserve = pnl - max(pnl, 0.0) * cfg.tax_reserve_rate
            reason = None
            if t == cfg.exit_minute - 1:
                reason = "scheduled close"
            elif after_reserve >= cfg.target * initial:
                reason = "net target observed at close"
            elif pnl <= -cfg.stop * initial:
                reason = "loss threshold observed at close"
            if reason:
                pending = ("sell", j, qty, grid[t] + pd.Timedelta(minutes=1), reason)
        elif not done and t < cfg.entry_deadline:
            if strategy == "opening_breakout":
                eligible = close > opening_high
                score = close / opening_high - 1
            else:
                # Reclaim of opening low after the previous close was below it.
                eligible = (x["close"][t - 1] < opening_low) & (close >= opening_low)
                score = close / opening_low - 1
            candidates = sorted(np.flatnonzero(eligible), key=lambda j: (-score[j], symbols[j]))
            for j in candidates:
                cap = math.floor(cfg.participation * x["volume"][t, j])
                qty = affordable(
                    max(0, cash - cfg.daily_overhead), fill_price(close[j], True, cfg), cap
                )
                if qty:
                    pending = ("buy", j, qty, grid[t] + pd.Timedelta(minutes=1), strategy)
                    break
    if holding is not None:
        raise ValueError("unresolved position at session end")
    trade_pnl = cash - initial
    before_tax = trade_pnl - cfg.daily_overhead
    reserve = max(before_tax, 0.0) * cfg.tax_reserve_rate
    end = initial + before_tax - reserve
    gross = (
        (trades[1]["reference_price"] - trades[0]["reference_price"]) * trades[0]["quantity"]
        if len(trades) == 2
        else 0.0
    )
    total_fees = sum(t["fees"] for t in trades)
    return {
        "session": str(day),
        "strategy": strategy,
        "opening_equity": initial,
        "closing_equity": end,
        "gross_pnl": gross,
        "slippage_cost": gross - trade_pnl - total_fees,
        "fees": total_fees,
        "overhead": cfg.daily_overhead,
        "pnl_before_tax_reserve": before_tax,
        "tax_reserve": reserve,
        "net_pnl": end - initial,
        "return": end / initial - 1,
        "target_rupees": cfg.target * initial,
        "target_hit": bool(end >= initial * (1 + cfg.target)),
        "orders": len(trades),
        "canceled_entries": canceled,
    }, trades


def assumptions(cfg: PaperConfig) -> dict:
    return {
        "engine_version": VERSION,
        "config": asdict(cfg),
        "fees_source": "https://zerodha.com/charges/",
        "fees_verified": "2026-12-06",
        "execution": "Long only, no borrowing, whole shares, one round trip per day. "
        "Signals at minute close; fills at next minute open plus adverse slippage. "
        "Price gaps can exceed the loss threshold. No live orders.",
        "tax": "Scenario reserve on positive daily P&L, not a tax return. "
        "No loss offsets or refunds. Intraday equity uses personal business-income rules, "
        "not the delivery capital-gains ledger.",
        "overhead": "Daily allocated data/API/AMC costs are configurable. Zero means excluded. "
        "Kite Connect lists INR 500/month; check your invoice and allocate shared costs.",
        "data": "Pre-existing historical data is exploratory. Adjusted prices may not equal "
        "the historical tradable share price. Future ledgers freeze rules before sessions. "
        "Replay fills do not establish live execution feasibility.",
    }


def hindsight_ceiling(candles: pd.DataFrame, symbols: tuple[str, ...], cfg: PaperConfig) -> dict:
    """Optimistic diagnostic ONLY: best single round trip with perfect future knowledge.

    Fixed starting capital each day. Ignores volume limits and stop rules, allows
    choosing any entry in the strategy's entry window, and takes the best later
    minute open. This must never be used to select or register a trading rule.
    """
    day, _, x = validate_day(candles, symbols, cfg)
    best = -cfg.daily_overhead
    for j in range(len(symbols)):
        prices = x["open"][:, j]
        future_best = np.maximum.accumulate(prices[::-1])[::-1]
        for t in range(cfg.opening_minutes + 1, cfg.entry_deadline + 1):
            buy = fill_price(prices[t], True, cfg)
            qty = affordable(max(0, cfg.capital - cfg.daily_overhead), buy, 10**9)
            if not qty:
                continue
            sell = fill_price(future_best[t + 1], False, cfg)
            pnl = (
                qty * (sell - buy)
                - sum(fees(qty * buy, True).values())
                - sum(fees(qty * sell, False).values())
                - cfg.daily_overhead
            )
            net = pnl - max(0.0, pnl) * cfg.tax_reserve_rate
            best = max(best, net)
    return {
        "session": str(day),
        "best_net_pnl": float(best),
        "target_possible": bool(best >= cfg.capital * cfg.target),
    }
