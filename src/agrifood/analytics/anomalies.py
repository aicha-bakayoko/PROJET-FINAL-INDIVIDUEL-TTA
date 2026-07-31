"""Rolling z-score + full-series IQR anomaly flags.

Two independent, complementary detectors given how short these series are
(~20 points): a rolling z-score (locally adaptive) and a full-series IQR
fence (globally stable, less sensitive to a short rolling window's own
noise). `is_anomaly` is the OR of both; `severity` ranks alerts in the
dashboard. Precision/recall of this combined detector is measured against
synthetic labeled shocks in scripts/validate_alerts.py, not asserted.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from agrifood.features.growth import SERIES_KEYS
from agrifood.features.rolling import add_rolling_stats


def _iqr_flags(s: pd.Series, multiplier: float) -> pd.Series:
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - multiplier * iqr, q3 + multiplier * iqr
    return (s < lower) | (s > upper)


def detect_anomalies(df: pd.DataFrame, z_threshold: float = 2.0, iqr_multiplier: float = 1.5,
                      rolling_window: int = 5) -> pd.DataFrame:
    df = add_rolling_stats(df, window=rolling_window)

    z = (df["value"] - df["rolling_mean"]) / df["rolling_std"].replace(0, np.nan)
    df["z_score"] = z
    df["z_anomaly"] = z.abs() > z_threshold
    df["iqr_anomaly"] = df.groupby(SERIES_KEYS)["value"].transform(lambda s: _iqr_flags(s, iqr_multiplier))

    df["is_anomaly"] = df["z_anomaly"].fillna(False) | df["iqr_anomaly"].fillna(False)
    df["severity"] = df["z_score"].abs().fillna(0.0)
    return df
