# The ₹1,000 / 2% daily experiment

The goal is to **test** whether a paper account can earn 2% of its opening equity
each trading day after costs. ₹1,000 must become ₹1,020, then ₹1,040.40. Losses,
flat days and days without trades count. A positive average does not meet an
every-day target. No component sends real orders.

The user selected ₹1,000, whole shares, no borrowing, same-day exits, and a 31.2%
income-tax reserve scenario. This implementation is **after-session paper replay**:
rules are registered before future sessions, then completed minute candles simulate
those sessions. It is not a live tick execution system or a broker paper exchange.

## Use the app

Run `uv run forecasting ui` or the existing `NSE Forecasting.command` launcher.
If the app was already running before this code change, stop its Terminal process
and restart it to load the new routes. A preview on another port can show results,
but Kite login requires the registered callback port (8766).

The new paper-account card has four actions:

1. **Run historical research** uses `data/kite` and writes `results/paper/research`.
2. **Start forward account** freezes the default breakout rule and all assumptions
   in `data/paper_account.sqlite`. This is an unproven experimental rule, not a
   recommendation. The account cannot be overwritten. The first eligible session
   is strictly after activation day.
3. **Download completed sessions**, after 16:00 IST, uses an existing valid Kite
   login/subscription and writes only to `data/paper`. It does not buy a subscription.
4. **Record paper sessions** simulates those completed sessions once. Repeating it
   is safe: existing sessions are checked but not duplicated.

Nothing runs automatically while the app is closed. Missing data, a changed engine,
or a calendar without coverage blocks the ledger. Update the data or create a new
explicit experiment; do not edit an existing account to erase losses.

## CLI

```sh
uv run forecasting paper research
uv run forecasting paper research --start 2026-04-23 --out results/paper/recent
uv run forecasting paper research --start 2026-04-23 --slippage-bps 20 --out results/paper/stress
uv run forecasting paper research --start 2026-04-23 --daily-overhead 23.81 --out results/paper/overhead
uv run forecasting paper start --capital 1000 --tax-reserve 0.312
uv run forecasting paper status
uv run forecasting paper advance
```

Set `--daily-overhead` **when starting** the account to include allocated recurring
expenses. Defaults are scenario inputs, not exact personal costs. To create another
experiment, use a different `--ledger data/<name>.sqlite`; the app shows the default
ledger. Strategy/config options apply to `research` and `start`. `advance` always
uses the ledger's frozen settings; it does not take new trading parameters.

## Fixed rules and execution

- Universe: the existing ten NSE stocks, in the registered configuration. Many
  shares cost more than this account can afford. No fractional shares or shorting.
- Cash baseline; opening-range breakout; opening-range reversion. No hyperparameter
  search, automatic winner selection, or claim of a discovered profitable model.
- Opening range: first 15 minutes. Breakout enters after a completed minute closes
  above that range's high. Reversion enters when a close reclaims its opening low
  after the preceding close was below it. Rank simultaneous candidates by relative
  breakout/reclaim strength; break ties by symbol; choose the first affordable one.
- Entry decisions from 09:30 through 13:59. Quantity is fixed using the signal close,
  including estimated costs and reserved overhead. An unaffordable next-open gap
  cancels the entry; it does not borrow money or retrospectively choose another stock.
- One round trip maximum each day. Orders fill at the next minute open with adverse
  slippage. Default 5 bps on each side; stress scenario 20 bps. This is an assumption,
  not measured spread or guaranteed execution. No universal tick size is assumed.
- Quantity is capped at 1% of the preceding minute's volume. An execution candle
  with no prints cannot fill. An unfillable exit invalidates the session and stops
  the account path; it is never reported as a successful flat day.
- Observe estimated liquidation equity at minute closes. Exit next minute if net
  profit after fees, overhead and reserve reaches 2%, or loss before the reserve
  reaches 1%. Otherwise exit at the 15:00 open. These are triggers, **not guaranteed
  exit prices**; gaps can exceed the loss threshold or miss the profit target.
- Duplicate candles, missing minutes, nonfinite prices and inconsistent OHLC are
  rejected. Zero-volume candles are allowed as observations but cannot fill orders.
- Actual sell notional determines sell charges. Slippage is in fill prices and is
  not charged twice. Each day's opening/closing cash, gross price P&L, slippage,
  fees, overhead and reserve reconcile in `days.csv`; both sides are in `orders.csv`.
- Personal income tax is represented by withholding 31.2% of positive daily net
  profit, with no loss offsets/refunds. It is deliberately a conservative reserve
  scenario, **not** an exact annual liability or the delivery capital-gains ledger.

## Cost provenance and limitations

Fee schedule checked 6 December 2026: [Zerodha charges](https://zerodha.com/charges/).
Intraday brokerage: min(0.03%, ₹20) per order; sell STT 0.025%; NSE exchange 0.00307%;
SEBI ₹10/crore; buy stamp 0.003%; GST 18% on brokerage/exchange/SEBI/IPFT; equity IPFT
₹0.01/crore. Components round **up** to paise in the model. Contract-note aggregation
and statutory rounding can differ. These current rates are applied to all replay
dates as a prospective cost scenario, not a reproduction of historical invoices.

[Kite Connect](https://zerodha.com/products/api/) lists historical and streaming
data at ₹500/month. The overhead scenario allocates ₹500/21 = ₹23.81 per trading
day; invoice taxes, AMC, shared usage, hardware and other expenses require the
user's actual allocation. Default overhead is zero and therefore **excluded**;
default net results must not be described as including all personal expenses.

[Intraday equity tax classification](https://zerodha.com/varsity/chapter/classifying-your-market-activity/)
uses business-income rules and the person's applicable tax position. The simulator's
reserve is only a sensitivity assumption; it does not file taxes or estimate a slab.

Saved historical holdouts were already examined in this project. All this research
is exploratory, even when dates are later than older development periods. Historical
adjustments for splits can also change whole-share affordability relative to prices
actually quoted at that time. The forward ledger improves evidence separation but
bar-based fills still need validation against observed quotes/executions.

The source has a missing minute on 22 April 2026. The full account replay stops
there. The explicitly separate `recent` scenario starts on 23 April with a fresh
₹1,000, for data completeness only. Do not splice these paths or call the second
one a holdout. The cash benchmark also receives the allocated overhead when that
scenario is enabled; the zero-overhead cash benchmark is the outside alternative.

The perfect-hindsight diagnostic scans the best single long round trip per valid
day at fixed ₹1,000, including fees/slippage/reserve, ignoring liquidity constraints.
It uses future prices and **must never be traded or counted as a model result**.
It only tests how often this restricted single-trade setup could possibly reach
the target in recorded data. It says nothing about unrestricted multi-trade,
short-selling, derivatives, or larger-capital strategies.

## Verification

Tests cover fee arithmetic, cash conservation, whole-share affordability, canceled
gaps, loss-threshold gaps, next-minute timing, future-data poisoning, incomplete
sessions, first-day drawdowns, overhead, ledger idempotence/revisions, transactional
rollback and HTTP action-token enforcement. Tests use synthetic candles and fake
Kite clients. Research outputs carry source-data and engine hashes.
