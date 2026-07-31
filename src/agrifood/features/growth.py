"""Year-over-year growth and CAGR features.

Every function groups by (domain, area_key, item_key, element_key) - the
four columns that together uniquely identify one annual time series in the
panel - and never divides by a non-positive prior value (relevant for the
Emissions domain, which can carry near-zero or negative net-removal values).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SERIES_KEYS = ["domain", "area_key", "item_key", "element_key"]


def add_yoy_growth(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(SERIES_KEYS + ["year"]).copy()
    prev = df.groupby(SERIES_KEYS)["value"].shift(1)
    valid_prior = prev.where(prev > 0)
    df["yoy_growth_pct"] = (df["value"] - prev) / valid_prior * 100
    return df


def _cagr(v_start: float, v_end: float, n_years: int) -> float | None:
    if v_start is None or v_end is None or v_start <= 0 or n_years <= 0:
        return None
    return (float(v_end) / float(v_start)) ** (1.0 / n_years) - 1.0


def compute_cagr_table(df: pd.DataFrame) -> pd.DataFrame:
    """One row per series: CAGR over its full observed (first-valid, last-valid) span."""
    rows = []
    for keys, g in df.groupby(SERIES_KEYS):
        g = g.dropna(subset=["value"]).sort_values("year")
        if len(g) < 2:
            continue
        first, last = g.iloc[0], g.iloc[-1]
        n_years = int(last["year"]) - int(first["year"])
        cagr = _cagr(first["value"], last["value"], n_years)
        rows.append({
            **dict(zip(SERIES_KEYS, keys)),
            "year_start": int(first["year"]), "value_start": float(first["value"]),
            "year_end": int(last["year"]), "value_end": float(last["value"]),
            "cagr_pct": None if cagr is None else cagr * 100,
        })
    return pd.DataFrame(rows)
