#!/bin/bash
# Start after logging in through NSE Forecasting.command each trading morning.
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "Python environment missing. Set up this project's .venv first."
  read -r
  exit 1
fi
echo "Live shadow test — records forecasts only; no trading orders."
echo "Log in to Kite through NSE Forecasting.command first (today's login)."
echo "Keep this Terminal open, the lid open, and the laptop connected to power and internet."
echo "Status and forecasts will be saved under data/shadow/<today's date>/."
/usr/bin/caffeinate -i .venv/bin/python -m forecasting.shadow "$@"
code=$?
echo "Runner stopped (exit $code). Press Return to close."
read -r
exit "$code"
