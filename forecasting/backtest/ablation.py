"""Compare feature variants with a fixed model on a common development sample.

Usage: python -m forecasting.backtest.ablation results/rv_features
Daily loss aggregation and five-session block bootstrap preserve within-day
dependence and some serial dependence. Intervals are exploratory, not confirmation.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.backtest.evaluate import FLOOR_REL
from forecasting.backtest.metrics import qlike

VARIANTS = ["lgbm_market", "lgbm_signed", "lgbm_market_signed"]


def write_ablation(directory: Path) -> Path:
    f = pd.read_parquet(directory / "forecasts.parquet")
    if set(f["horizon"]) != {"30min"}:
        raise ValueError("Expected the 30-minute feature experiment only")
    keys = ["origin_ts", "symbol", "session", "fold", "slot"]
    pred = f.pivot(index=keys, columns="model", values="yhat")
    target = f.pivot(index=keys, columns="model", values="y")
    if ((target.max(axis=1) - target.min(axis=1)).abs() > 1e-9).any():
        raise ValueError("Models disagree on targets")
    y = target["lgbm"]
    valid = np.isfinite(y) & (y > 0) & np.isfinite(pred).all(axis=1)
    excluded = int((~valid).sum())
    pred, y = pred.loc[valid], y.loc[valid]
    if pred.empty:
        raise ValueError("No common observations")
    floor = FLOOR_REL * float(y.median())
    losses = pd.DataFrame(
        {m: qlike(y.to_numpy(), pred[m].clip(lower=floor).to_numpy()) for m in pred},
        index=pred.index,
    )
    daily = losses.groupby(level="session").mean()
    if len(daily) < 10:
        raise ValueError("Need at least ten sessions for block comparison")
    # Circular moving-block bootstrap, same sampled days for all model pairs.
    rng = np.random.default_rng(20261212)
    n, block, repetitions = len(daily), 5, 2000
    starts = rng.integers(0, n, size=(repetitions, -(-n // block)))
    samples = ((starts[:, :, None] + np.arange(block)) % n).reshape(repetitions, -1)[:, :n]
    base = losses["lgbm"].mean()
    lines = [
        "# Thirty-minute volatility feature experiment",
        "",
        "Exploratory development results. The last 40 sessions are excluded. "
        "The historical lockbox was already examined in earlier research; "
        "fresh unseen sessions are required for confirmation. No default model is changed.",
        "",
        f"Scored {n} sessions ({daily.index.min()} to {daily.index.max()}), "
        f"{len(losses):,} common stock/origin observations; {excluded:,} excluded.",
        "",
        "All four LightGBM models use the same hyperparameters, training windows and seed. "
        "Market features are the equal-weight mean of stock variance relative to each "
        "stock's own anchor (6 and 36 bars), requiring 80% universe coverage. "
        "This measures common activity, not index-return variance. Signed features "
        "separate positive/negative return variance over the same windows, using log1p "
        "normalization to preserve zeros. Missing returns remain missing.",
        "",
        "| Model | QLIKE | Change vs original | Daily loss difference interval |",
        "|---|---:|---:|---:|",
        f"| lgbm | {base:.6f} | baseline | — |",
    ]
    # Bonferroni-adjusted marginal percentile intervals for three comparisons:
    # nominal 95% family coverage under bootstrap assumptions.
    alpha = 0.05 / len(VARIANTS)
    supported = []
    for m in VARIANTS:
        delta = (daily[m] - daily["lgbm"]).to_numpy()
        lo, hi = np.quantile(delta[samples].mean(axis=1), [alpha / 2, 1 - alpha / 2])
        value = losses[m].mean()
        if hi < 0:
            supported.append(m)
        lines.append(
            f"| {m} | {value:.6f} | {100 * (value / base - 1):+.3f}% | [{lo:+.6f}, {hi:+.6f}] |"
        )
    lines += [
        "",
        "Negative changes are better. Intervals use daily mean QLIKE differences "
        "(variant minus original), 2,000 circular five-session block resamples, "
        "and a Bonferroni adjustment for the three comparisons. They are approximate "
        "and do not account for earlier research/model selection. No parameter search was run.",
        "",
        (
            "Candidates for fresh forward validation: " + ", ".join(supported) + "."
            if supported
            else "Conclusion: none of the additions has a loss-difference interval wholly "
            "below zero. Keep the original LightGBM as the default; these results do not "
            "establish a forecasting improvement."
        ),
    ]
    for group, label in (("symbol", "By stock"), ("fold", "By chronological test block")):
        means = losses.groupby(level=group).mean()
        ratios = means[VARIANTS].div(means["lgbm"], axis=0) - 1
        (100 * ratios).to_csv(directory / f"ablation_{group}.csv")
        lines += [
            "",
            f"## {label}",
            "",
            "Percentage change in QLIKE versus original; negative is better.",
            "",
        ]
        lines += ["| Group | " + " | ".join(VARIANTS) + " |", "|---|---:|---:|---:|"]
        for name, row in ratios.iterrows():
            lines.append(f"| {name} | " + " | ".join(f"{100 * v:+.2f}%" for v in row) + " |")
    lines += [
        "",
        "Reproduce the backtest with the command in `provenance.json`, then run "
        "`python -m forecasting.backtest.ablation results/rv_features`. "
        "Source/data fingerprints are in `provenance.json`. Full metrics, "
        "predictions and split details are in the neighboring run artifacts.",
    ]
    path = directory / "ablation.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(write_ablation(parser.parse_args().directory))
