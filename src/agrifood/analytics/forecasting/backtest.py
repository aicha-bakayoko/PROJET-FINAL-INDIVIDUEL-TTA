"""Rolling-origin (expanding-window) backtest: MAPE/MAE per candidate per series.

Holdout size auto-shrinks for short series (`folds_for`) instead of using a
fixed 5-year holdout that could exceed the series length. MAPE is undefined
when the actual value is 0 - those folds are excluded from the MAPE average
(but still counted in MAE), so a handful of true-zero trade years doesn't
either crash the metric or silently produce infinity.
"""
from __future__ import annotations

import numpy as np

from agrifood.analytics.forecasting.models import ALL_CANDIDATES


def folds_for(n: int, max_folds: int) -> int:
    return max(2, min(max_folds, n // 4))


def backtest_series(years: np.ndarray, values: np.ndarray, max_folds: int = 5,
                     interval_level: float = 0.8) -> list[dict]:
    """Returns one dict per candidate model that could be evaluated at least once."""
    n = len(values)
    if n < 4:
        return []
    folds = folds_for(n, max_folds)
    train_start_size = n - folds

    rows = []
    for model in ALL_CANDIDATES:
        if train_start_size < model.min_obs:
            continue
        abs_errors: list[float] = []
        pct_errors: list[float] = []
        for i in range(train_start_size, n):
            train_years, train_values = years[:i], values[:i]
            actual = values[i]
            try:
                result = model.fit_forecast(train_years, train_values, horizon=1, interval_level=interval_level)
                pred = float(result.point[0])
            except Exception:
                continue
            abs_errors.append(abs(actual - pred))
            if actual != 0:
                pct_errors.append(abs((actual - pred) / actual) * 100)
        if not abs_errors:
            continue
        rows.append({
            "model_name": model.name,
            "mae": float(np.mean(abs_errors)),
            "mape": float(np.mean(pct_errors)) if pct_errors else None,
            "n_folds_evaluated": len(abs_errors),
        })
    return rows
