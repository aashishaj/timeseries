# Live forecast pilot

This is a forward operational test of **30-minute realized variance**, comparing
LightGBM and seasonal EWMA. It does not predict price direction or send orders.
The historical defaults remain unchanged. Both live models use a one-bar lead:
for example, information through 09:20 is used to forecast variance from
09:25–09:55, with the prediction recorded before 09:25. This is a new experiment;
its numbers are not directly comparable to the existing zero-lead backtest.

## Tomorrow: Tuesday, December 15, 2026

1. Around **08:30–08:45 IST**, open `NSE Forecasting.command` and complete its
   Kite login. The saved token failed authentication during setup; a fresh daily
   login is required. Do not paste credentials into chat.
2. Double-click `Live Forecasts.command` after logging in. It refreshes missing
   historical data into its own cache, freezes training through the previous
   trading session, fits the two models, and prints **ready**. Allow time for
   downloads: existing local history ends November 12.
3. Leave its Terminal window open, keep the laptop plugged in with the lid open,
   and maintain internet access. The launcher prevents idle system sleep while
   running. It does not overcome a closed lid, power failure, or lost network.
4. Check `data/shadow/2026-12-15/status.txt` after approximately **09:25 IST**.
   There should be forecast rows; initial scores should appear after **09:55**.
   The configured continuous-session window ends at 15:15; the process continues
   collecting outcomes until 15:30 and then exits.

If it stops, read the Terminal and status file, log in again if needed, and
restart the launcher. Restarting reuses the ledger and training snapshot;
missed forecast windows cannot be filled retrospectively. A second simultaneous
runner for the same date is rejected. Code/config changes during an existing run
are rejected by its frozen protocol hash; keep the code unchanged during the day.

## Files and commands

Each session writes under `data/shadow/YYYY-MM-DD/` (ignored by Git):

- `ledger.sqlite`: immutable first-observed completed minute candles, receipt
  timestamps, scheduled origins, forecasts, delayed outcomes, and error events.
- `train.parquet`: the frozen historical training panel with a recorded SHA-256.
- `status.txt`: latest heartbeat, running/stopped state, coverage and scores.
- `forecasts.csv`: export of forecasts and outcomes, refreshed every polling cycle.

From the repository directory:

```sh
.venv/bin/python -m forecasting.shadow --date 2026-12-15 --prepare-only
.venv/bin/python -m forecasting.shadow --date 2026-12-15
.venv/bin/python -m forecasting.shadow --date 2026-12-15 --status
```

Preparation waits until 08:45 on the chosen day. The default date is today's IST
date: double-click the launcher tomorrow morning, not tonight. No background
scheduler has been installed. Status reads the last saved heartbeat; a stale
update time means the process may no longer be running.

## What makes this a prospective test

- All fitting and seasonal normalization use the frozen prior-session history.
  Training requires at least 60 sessions and complete minute coverage for every
  symbol on the previous session. Incomplete older bars become missing values.
- Requests are sequential with at least 0.4 seconds between them. Polls repeat
  after 20 seconds. Network errors are logged by exception type without tokens.
- Only completed minute candles observed at least ten seconds after their end
  are accepted. Their first values are retained; subsequent revisions are counted
  in events. This is a polling feed, not a guaranteed real-time exchange feed.
- Every live five-minute bar requires all five minute candles. Forecast inputs
  must cover the entire session prefix for all ten stocks. Persistent missing
  minutes therefore suppress subsequent forecasts rather than silently filling.
- A prediction finishing after its target starts is marked missed. Restarts never
  recreate predictions for expired deadlines. Both models must produce finite,
  positive forecasts for the full fixed universe, keeping comparisons paired.
- Outcomes require all six target returns and are scored only after the target
  closes. Missing outcomes remain visibly unscored. Zero variance is retained but
  excluded from QLIKE, whose sample count is reported separately.
- The ledger preserves observations, but is not a cryptographically tamper-proof
  external timestamp service. Historical API revisions can affect later research.

Tomorrow's success criterion is reliable timely recording and explicit missing
coverage, not winning on one day's scores. Review errors, delays, revisions,
missed origins and unscored outcomes first. After operational stability, freeze
an evaluation period and compare models on the same completed windows across
many sessions; overlapping 30-minute windows are not independent observations.
