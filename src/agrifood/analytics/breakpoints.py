"""PELT change-point ("rupture") detection via the `ruptures` package.

Uses the "l2" (change-in-mean, sum-of-squared-deviations) cost model, which
is the standard pairing for a BIC-like penalty scaled by the series'
variance (`penalty_scale * log(n) * variance`) - the "rbf" kernel cost was
tried first but operates on a similarity scale unrelated to raw signal
variance, so a variance-scaled penalty against it was orders of magnitude
too large and silently suppressed every detection (caught by
scripts/validate_alerts.py showing 0% recall). Detected breakpoints are
capped (default 2) since a ~20-point series over-segments easily with a low
penalty.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import ruptures as rpt

from agrifood.features.growth import SERIES_KEYS


def detect_breakpoints_series(values: np.ndarray, penalty_scale: float = 2.0,
                               max_breakpoints: int = 2) -> list[int]:
    """Returns 0-based indices into `values` marking the start of each new segment."""
    n = len(values)
    if n < 6:
        return []
    variance = float(np.var(values)) or 1.0
    penalty = penalty_scale * np.log(n) * variance
    algo = rpt.Pelt(model="l2", min_size=2).fit(values.reshape(-1, 1))
    breakpoints = algo.predict(pen=penalty)
    breakpoints = [b for b in breakpoints if 0 < b < n]  # ruptures always appends n as a trailing marker
    return breakpoints[:max_breakpoints]


def detect_breakpoints(df: pd.DataFrame, penalty_scale: float = 10.0, max_breakpoints: int = 2) -> pd.DataFrame:
    """One row per detected breakpoint, with before/after means and %-change."""
    rows = []
    for keys, g in df.groupby(SERIES_KEYS):
        g = g.dropna(subset=["value"]).sort_values("year")
        if len(g) < 6:
            continue
        years = g["year"].to_numpy()
        values = g["value"].to_numpy(dtype=float)
        key_dict = dict(zip(SERIES_KEYS, keys))
        for bp in detect_breakpoints_series(values, penalty_scale=penalty_scale, max_breakpoints=max_breakpoints):
            before, after = values[:bp], values[bp:]
            if len(before) == 0 or len(after) == 0:
                continue
            before_mean, after_mean = float(np.mean(before)), float(np.mean(after))
            pct_change = ((after_mean - before_mean) / before_mean * 100) if before_mean != 0 else None
            rows.append({
                **key_dict,
                "break_year": int(years[bp]),
                "before_mean": before_mean,
                "after_mean": after_mean,
                "pct_change": pct_change,
            })
    return pd.DataFrame(rows)
