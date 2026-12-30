"""Using the yearly long-term exemption (R24)."""

import numpy as np
import pandas as pd
import pytest

from forecasting.picking.harvest import run_harvest
from forecasting.picking.portfolio import run_portfolio
from forecasting.timing.tax import TaxRules
from forecasting.trading.costs import CostModel

FREE = CostModel(
    brokerage_rate=0, brokerage_cap_inr=0, stt_sell_rate=0, exchange_rate=0, sebi_rate=0,
    stamp_buy_rate=0, gst_rate=0, slippage_bps=0,
)  # fmt: skip


def rising(rate, start="2019-01-01", end="2023-06-30"):
    idx = pd.bdate_range(start, end)
    close = 100 * (1 + rate) ** np.arange(len(idx))
    opens = np.r_[close[0], close[:-1]]
    return pd.DataFrame(
        {"open": opens, "high": close * 1.01, "low": opens * 0.99, "close": close, "volume": 1.0},
        index=idx,
    )


@pytest.fixture
def data():
    return {"A": rising(0.0012), "B": rising(0.0008)}


def test_without_harvesting_it_is_plain_hold(data):
    idx = data["A"].index
    plain, log = run_harvest(data, idx[0], idx[-1], harvest=False)
    picks = pd.Series([("A", "B")], index=[idx[0] - pd.Timedelta(days=1)])
    data2 = {
        s: pd.concat([df.iloc[:1].set_axis([idx[0] - pd.Timedelta(days=3)]), df])
        for s, df in data.items()
    }
    ref = run_portfolio(data2, picks, idx[0], idx[-1])
    np.testing.assert_allclose(plain.value.to_numpy(), ref.value.to_numpy(), rtol=1e-12)
    assert log.rows == []


def test_harvest_stays_within_the_exemption_and_buys_back_next_day(data):
    idx = data["A"].index
    rules = TaxRules()
    res, log = run_harvest(data, idx[0], idx[-1], rules=rules, costs=FREE)
    assert log.rows, "expected at least one harvest"
    for row in log.rows:
        d = pd.Timestamp(row["date"])
        assert d.month == 3 and idx[idx.get_loc(d) + 1].month == 4  # last trading day of March
        assert 0 < row["gain_realised"] <= rules.ltcg_exempt_inr
        assert "gap_inr" in row  # bought back at the next open
    # harvested gains fit in the exemption: no tax in those years
    assert all(tax == pytest.approx(0.0) for _, tax in res.taxes)


def test_harvesting_beats_plain_hold_when_prices_rise(data):
    idx = data["A"].index
    plain, _ = run_harvest(data, idx[0], idx[-1], harvest=False, costs=FREE)
    harv, log = run_harvest(data, idx[0], idx[-1], costs=FREE)
    assert len(log.rows) >= 2
    # free trading, no price risk worth noting: the saving is the tax on the harvested gains
    saved = harv.value.iloc[-1] - plain.value.iloc[-1]
    realised = sum(r["gain_realised"] for r in log.rows)
    gap = sum(r["gap_inr"] for r in log.rows)
    assert saved > 0
    assert saved == pytest.approx(realised * 0.125 * 1.04 - gap, rel=0.05)
