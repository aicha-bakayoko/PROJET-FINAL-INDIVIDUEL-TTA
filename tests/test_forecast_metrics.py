"""Forecasting correctness: model selection, backtest metrics, prediction-interval sanity."""
from __future__ import annotations

import numpy as np

from agrifood.analytics.forecasting.backtest import backtest_series, folds_for
from agrifood.analytics.forecasting.models import LinearTrendForecaster


def test_folds_for_shrinks_for_short_series_and_caps_at_max():
    assert folds_for(8, max_folds=5) == 2   # 8 // 4 = 2
    assert folds_for(40, max_folds=5) == 5  # capped
    assert folds_for(4, max_folds=5) == 2   # floor of 2 even for very short series


def test_best_model_is_near_perfect_on_a_clean_linear_series():
    # On a perfectly noiseless linear series, naive-drift's constant drift IS
    # the true slope, so it ties with linear-trend - the test only asserts
    # that *some* candidate achieves a near-zero error, not which one wins
    # (asserting a specific winner here would be testing floating-point noise).
    years = np.arange(2004, 2024)
    values = 1000 + 50 * (years - 2004)
    metrics = backtest_series(years, values, max_folds=5, interval_level=0.8)
    assert metrics, "expected at least one candidate to be evaluated"
    best = min(metrics, key=lambda m: (m["mape"] if m["mape"] is not None else m["mae"]))
    assert best["mape"] < 1.0


def test_model_selection_beats_naive_baseline_on_an_accelerating_trend():
    # A trend that steepens partway through gives ETS/ARIMA real headroom over
    # both naive-drift and a single global linear fit (whose one slope gets
    # pulled toward the stale, shallower early segment) - demonstrating that
    # per-series model selection actually changes the outcome, not a no-op.
    years = np.arange(2004, 2024)
    idx = years - 2004
    values = np.where(idx < 10, 1000 + 20.0 * idx, 1000 + 20.0 * 10 + 80.0 * (idx - 10)).astype(float)
    metrics = {m["model_name"]: m for m in backtest_series(years, values, max_folds=5, interval_level=0.8)}
    best_mae = min(m["mae"] for m in metrics.values())
    assert best_mae < metrics["naive_drift"]["mae"]
    assert best_mae < metrics["linear_trend"]["mae"]


def test_prediction_interval_is_sane_and_widens_with_horizon():
    years = np.arange(2004, 2024)
    values = 1000 + 20 * (years - 2004) + np.random.default_rng(1).normal(0, 10, 20)
    result = LinearTrendForecaster().fit_forecast(years, values, horizon=3, interval_level=0.8)
    assert all(lo <= pt <= up for lo, pt, up in zip(result.lower, result.point, result.upper))
    widths = result.upper - result.lower
    assert widths[-1] >= widths[0]
