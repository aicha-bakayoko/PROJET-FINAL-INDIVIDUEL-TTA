"""Rolling mean/std features, the basis for the anomaly z-score detector.

Window defaults to 5 years (config/settings.yaml `anomalies.rolling_window`)
- deliberately short given each series has only ~20 annual points.
"""
from __future__ import annotations

import pandas as pd

from agrifood.features.growth import SERIES_KEYS


def add_rolling_stats(df: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    df = df.sort_values(SERIES_KEYS + ["year"]).copy()
    min_periods = max(2, window // 2)
    grp = df.groupby(SERIES_KEYS)["value"]
    df["rolling_mean"] = grp.transform(lambda s: s.rolling(window, min_periods=min_periods).mean())
    df["rolling_std"] = grp.transform(lambda s: s.rolling(window, min_periods=min_periods).std())
    return df
