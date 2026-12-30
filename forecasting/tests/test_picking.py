"""Stock-picking rules and the several-stock after-tax account."""

import numpy as np
import pandas as pd
import pytest

from forecasting.picking.portfolio import run_portfolio
from forecasting.picking.study import judge, momentum, month_ends, pick_schedule
from forecasting.timing.account import run_account
from forecasting.timing.tax import TaxRules
from forecasting.trading.costs import DELIVERY_COSTS, CostModel

FREE = CostModel(
    brokerage_rate=0, brokerage_cap_inr=0, stt_sell_rate=0, exchange_rate=0, sebi_rate=0,
    stamp_buy_rate=0, gst_rate=0, slippage_bps=0,
)  # fmt: skip
NO_TAX = TaxRules(stcg_rate=0, ltcg_rate=0, cess_rate=0)


def bars(close, start="2019-01-01"):
    close = np.asarray(close, dtype=float)
    idx = pd.bdate_range(start, periods=len(close))
    opens = np.r_[close[0], close[:-1]]
    return pd.DataFrame(
        {"open": opens, "high": np.maximum(opens, close) * 1.01,
         "low": np.minimum(opens, close) * 0.99, "close": close, "volume": 1.0},
        index=idx,
    )  # fmt: skip


def walk(seed, n=900, drift=0.0003, vol=0.015, start=100.0):
    rng = np.random.default_rng(seed)
    return start * np.exp(np.cumsum(rng.normal(drift, vol, n)))


def test_one_stock_portfolio_matches_the_single_stock_account():
    """Same accounting: real charges, real tax, a year end, partial years."""
    px = bars(walk(1))
    start, end = px.index[30], px.index[-1]
    costs, rules = CostModel.from_yaml(DELIVERY_COSTS), TaxRules()
    single = run_account(px, pd.Series(1.0, index=px.index), start, end, costs=costs, rules=rules)
    picks = pd.Series([("A",)], index=[px.index[0]])
    multi = run_portfolio({"A": px}, picks, start, end, costs=costs, rules=rules)
    np.testing.assert_allclose(multi.value.to_numpy(), single.value.to_numpy(), rtol=1e-12)
    assert [fy for fy, _ in multi.taxes] == [fy for fy, _ in single.taxes]
    np.testing.assert_allclose([x for _, x in multi.taxes], [x for _, x in single.taxes])
    assert multi.charges == pytest.approx(single.charges)


def test_hold_all_splits_cash_equally_and_tracks_prices():
    data = {s: bars(walk(i)) for i, s in enumerate("ABCD")}
    idx = data["A"].index
    picks = pd.Series([tuple("ABCD")], index=[idx[0]])
    res = run_portfolio(data, picks, idx[5], idx[-1], costs=FREE, rules=NO_TAX)
    day = idx[5]
    qty = {s: int(250_000 // data[s].loc[day, "open"]) for s in data}
    cash = 1_000_000 - sum(qty[s] * data[s].loc[day, "open"] for s in data)
    expected = cash + sum(qty[s] * data[s]["close"] for s in data)
    np.testing.assert_allclose(res.value.to_numpy(), expected.loc[idx[5] :].to_numpy())
    assert len(res.trades) == 4 and {t.exit for t in res.trades} == {"end"}


def test_rebalance_sells_leavers_keeps_stayers_and_trades_at_the_next_open():
    data = {s: bars(walk(i)) for i, s in enumerate("ABC")}
    idx = data["A"].index
    signal = idx[20]
    picks = pd.Series([("A", "B"), ("B", "C")], index=[idx[0], signal])
    res = run_portfolio(data, picks, idx[5], idx[40], costs=FREE, rules=NO_TAX)
    closed = [t for t in res.trades if t.exit == "signal"]
    assert len(closed) == 1 and closed[0].sold == idx[21].date()  # A sold at the next open
    b_qty = int(500_000 // data["B"].loc[idx[5], "open"])
    a_qty = int(500_000 // data["A"].loc[idx[5], "open"])
    cash5 = (
        1_000_000 - b_qty * data["B"].loc[idx[5], "open"] - a_qty * data["A"].loc[idx[5], "open"]
    )
    cash21 = cash5 + a_qty * data["A"].loc[idx[21], "open"]
    c_qty = int(cash21 // data["C"].loc[idx[21], "open"])  # all the cash goes to the entrant
    left = cash21 - c_qty * data["C"].loc[idx[21], "open"]
    want = left + b_qty * data["B"]["close"] + c_qty * data["C"]["close"]
    assert res.value.loc[idx[30]] == pytest.approx(want.loc[idx[30]])


def test_short_term_gain_is_taxed_after_31_march():
    up = np.r_[np.full(40, 100.0), np.full(260, 150.0)]
    data = {"A": bars(up, start="2021-01-01"), "B": bars(np.full(300, 50.0), start="2021-01-01")}
    idx = data["A"].index
    sell_day = idx[60]
    picks = pd.Series([("A",), ("B",)], index=[idx[0], sell_day])
    rules = TaxRules()
    res = run_portfolio(data, picks, idx[5], idx[-1], costs=FREE, rules=rules)
    qty = int(1_000_000 // 100.0)
    gain = qty * 50.0
    fy, tax = res.taxes[0]
    assert fy == 2020 and tax == pytest.approx(gain * 0.20 * 1.04)


def test_picks_use_only_past_closes():
    data = {s: bars(walk(i, n=1000), start="2018-01-01") for i, s in enumerate("ABCDE")}
    poisoned = {s: df.copy() for s, df in data.items()}
    cut = data["A"].index[800]
    for df in poisoned.values():
        df.loc[df.index > cut, ["open", "high", "low", "close"]] *= 3.0 * np.random.default_rng(
            0
        ).random((int((df.index > cut).sum()), 1))
    for rule in ("MOM-M", "MOM-Q", "LOWVOL-Q"):
        a, b = pick_schedule(data, rule), pick_schedule(poisoned, rule)
        past = a.index[a.index <= cut]
        assert len(past) > 3
        assert a.loc[past].tolist() == b.loc[past].tolist(), rule
        assert all(len(p) == 3 for p in a)


def test_quarterly_momentum_is_monthly_momentum_on_quarter_ends():
    data = {s: bars(walk(i, n=1000), start="2018-01-01") for i, s in enumerate("ABCDE")}
    monthly, quarterly = pick_schedule(data, "MOM-M"), pick_schedule(data, "MOM-Q")
    assert len(quarterly) >= 8 and set(quarterly.index.month) <= {3, 6, 9, 12}
    assert quarterly.tolist() == monthly.reindex(quarterly.index).tolist()
    assert quarterly.index[0] == monthly.index[monthly.index.month.isin([3, 6, 9, 12])][0]


def test_momentum_skips_the_last_month():
    idx = pd.bdate_range("2020-01-01", "2021-12-31")
    close = pd.Series(np.arange(len(idx), dtype=float) + 100.0, index=idx)
    ends = month_ends(idx)
    m = momentum(close, ends)
    t = ends[14]
    assert m.loc[t] == pytest.approx(close.loc[ends[13]] / close.loc[ends[2]] - 1)
    assert m.iloc[:12].isna().all()


def test_judge_applies_both_pass_conditions():
    t = pd.DataFrame(
        {
            "rule": ["MOM-M", "MOM-Q", "LOWVOL-Q", "B10", "NIFTY"],
            "cagr": [0.15, 0.125, 0.11, 0.12, 0.20],
            "max_drawdown": [-0.6, -0.5, -0.3, -0.5, -0.2],
        }
    )
    j = judge(t).set_index("rule")["passes"]
    assert j.to_dict() == {
        "MOM-M": True, "MOM-Q": False, "LOWVOL-Q": True, "B10": False, "NIFTY": False,
    }  # fmt: skip
