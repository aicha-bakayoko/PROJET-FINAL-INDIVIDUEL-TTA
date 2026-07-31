"""Per-series model selection: backtest every candidate, refit the winner.

This is what makes "tailored, accurate" a checkable claim rather than a
slogan: `backtest_report.parquet` records every candidate's MAPE/MAE for
every series, and `is_selected` marks which one actually won - so the choice
is auditable, not asserted.

Each series' backtest is fully independent of every other series, so this
runs across a process pool rather than a single-threaded loop: auto-ARIMA's
stepwise search costs ~1-4s per fit on a real machine, and a real-sized scope
(15 countries x 8 products x several elements, ~5 backtest folds each) adds
up to thousands of fits - single-threaded that is a multi-hour run even
though the CPU has many idle cores the whole time.
"""
from __future__ import annotations

import logging
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from agrifood.analytics.forecasting.backtest import backtest_series
from agrifood.analytics.forecasting.models import ALL_CANDIDATES
from agrifood.features.growth import SERIES_KEYS

logger = logging.getLogger(__name__)

DISCLAIMER_TEXT = (
    "This is a statistical projection based on historical trends, not a certain outcome; "
    "actual results may differ due to weather, policy, market, or conflict shocks not captured in the model."
)

MODEL_BY_NAME = {m.name: m for m in ALL_CANDIDATES}


def _select_best(metrics: list[dict]) -> dict:
    with_mape = [m for m in metrics if m["mape"] is not None]
    pool = with_mape if with_mape else metrics
    return min(pool, key=lambda m: (m["mape"] if m["mape"] is not None else m["mae"], m["mae"]))


def _process_one_series(task: tuple[dict, np.ndarray, np.ndarray, int, int, float]) -> tuple[list[dict], list[dict]]:
    """Runs in a worker process: backtest all candidates for one series, refit the winner."""
    key_dict, years, values, horizon, max_backtest_folds, interval_level = task
    backtest_rows: list[dict] = []
    forecast_rows: list[dict] = []

    metrics = backtest_series(years, values, max_folds=max_backtest_folds, interval_level=interval_level)
    if not metrics:
        return backtest_rows, forecast_rows
    best = _select_best(metrics)
    for m in metrics:
        backtest_rows.append({
            **key_dict, "n_obs": len(values),
            "is_selected": m["model_name"] == best["model_name"], **m,
        })

    model = MODEL_BY_NAME[best["model_name"]]
    try:
        result = model.fit_forecast(years, values, horizon=horizon, interval_level=interval_level)
    except Exception:
        logger.warning("Refit-on-full-series failed for %s with winner %s", key_dict, best["model_name"])
        return backtest_rows, forecast_rows

    future_years = np.arange(years[-1] + 1, years[-1] + 1 + horizon)
    for fy, point, lower, upper in zip(future_years, result.point, result.lower, result.upper):
        forecast_rows.append({
            **key_dict,
            "model_name": best["model_name"],
            "year": int(fy),
            "point": float(point),
            "lower": float(lower),
            "upper": float(upper),
            "backtest_mape": best["mape"],
            "backtest_mae": best["mae"],
            "n_obs": len(values),
            "disclaimer_text": DISCLAIMER_TEXT,
        })
    return backtest_rows, forecast_rows


def run_forecasting(panel: pd.DataFrame, horizon: int, max_backtest_folds: int,
                     interval_level: float, min_obs: int, max_workers: int | None = None,
                     log_every: int = 25) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (backtest_report_df, forecast_report_df) for every eligible series."""
    tasks: list[tuple[dict, np.ndarray, np.ndarray, int, int, float]] = []
    for keys, g in panel.groupby(SERIES_KEYS):
        g = g.dropna(subset=["value"]).sort_values("year")
        if len(g) < min_obs:
            continue
        years = g["year"].to_numpy()
        values = g["value"].to_numpy(dtype=float)
        key_dict = dict(zip(SERIES_KEYS, keys))
        tasks.append((key_dict, years, values, horizon, max_backtest_folds, interval_level))

    logger.info("Backtesting %d eligible series across up to %s worker processes...",
                len(tasks), max_workers or os.cpu_count())

    backtest_rows: list[dict] = []
    forecast_rows: list[dict] = []
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        for i, (br, fr) in enumerate(executor.map(_process_one_series, tasks), start=1):
            backtest_rows.extend(br)
            forecast_rows.extend(fr)
            if i % log_every == 0 or i == len(tasks):
                logger.info("...%d/%d series done", i, len(tasks))

    backtest_df = pd.DataFrame(backtest_rows)
    forecast_df = pd.DataFrame(forecast_rows)
    return backtest_df, forecast_df
