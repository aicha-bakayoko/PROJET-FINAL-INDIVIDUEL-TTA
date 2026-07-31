"""Anomaly/breakpoint detector correctness on clearly-labeled synthetic shocks."""
from __future__ import annotations

import numpy as np
import pandas as pd

from agrifood.analytics.anomalies import detect_anomalies
from agrifood.analytics.breakpoints import detect_breakpoints_series


def _series_df(values: np.ndarray, start_year: int = 2004) -> pd.DataFrame:
    return pd.DataFrame({
        "domain": "x", "area_key": "y", "item_key": "z", "element_key": "w",
        "year": np.arange(start_year, start_year + len(values)), "value": values,
    })


def test_anomaly_detector_flags_an_obvious_spike():
    values = np.full(20, 1000.0) + np.random.default_rng(2).normal(0, 5, 20)
    values[10] = 10_000.0
    out = detect_anomalies(_series_df(values), z_threshold=2.0, iqr_multiplier=1.5, rolling_window=5)
    assert bool(out.loc[out["year"] == 2014, "is_anomaly"].iloc[0])


def test_anomaly_detector_does_not_flag_a_clean_trending_series():
    n = 20
    values = 1000 + 20 * np.arange(n) + np.random.default_rng(3).normal(0, 5, n)
    out = detect_anomalies(_series_df(values), z_threshold=2.0, iqr_multiplier=1.5, rolling_window=5)
    assert not out["is_anomaly"].any()


def test_breakpoint_detector_finds_an_obvious_step_change():
    n = 20
    rng = np.random.default_rng(4)
    values = 1000 + 15 * np.arange(n) + rng.normal(0, 10, n)
    values[10:] += 500  # obvious level shift at index 10
    bps = detect_breakpoints_series(values, penalty_scale=2.0, max_breakpoints=2)
    assert any(abs(bp - 10) <= 1 for bp in bps)


def test_breakpoint_detector_quiet_on_a_flat_series():
    values = np.full(20, 1000.0) + np.random.default_rng(5).normal(0, 5, 20)
    bps = detect_breakpoints_series(values, penalty_scale=2.0, max_breakpoints=2)
    assert bps == []
