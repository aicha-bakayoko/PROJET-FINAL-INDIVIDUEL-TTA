"""Read-only query interface over the precomputed forecast/backtest tables.

The dashboard and the LLM calculator both read from here rather than
recomputing 4 candidate models per widget interaction - forecasts are
precomputed once via scripts/run_backtests.py and cached to parquet.
"""
from __future__ import annotations

import pandas as pd

from agrifood.analytics.forecasting.selector import DISCLAIMER_TEXT
from agrifood.config import PROCESSED_DIR

_forecast_cache: pd.DataFrame | None = None
_backtest_cache: pd.DataFrame | None = None


def load_forecast_report(force_reload: bool = False) -> pd.DataFrame:
    global _forecast_cache
    if _forecast_cache is None or force_reload:
        path = PROCESSED_DIR / "forecast_report.parquet"
        _forecast_cache = pd.read_parquet(path) if path.exists() else pd.DataFrame()
    return _forecast_cache


def load_backtest_report(force_reload: bool = False) -> pd.DataFrame:
    global _backtest_cache
    if _backtest_cache is None or force_reload:
        path = PROCESSED_DIR / "backtest_report.parquet"
        _backtest_cache = pd.read_parquet(path) if path.exists() else pd.DataFrame()
    return _backtest_cache


def get_forecast(domain: str, area_key: str, item_key: str, element_key: str) -> dict | None:
    df = load_forecast_report()
    if df.empty:
        return None
    sub = df[
        (df["domain"] == domain) & (df["area_key"] == area_key)
        & (df["item_key"] == item_key) & (df["element_key"] == element_key)
    ].sort_values("year")
    if sub.empty:
        return None
    return {
        "model_name": sub["model_name"].iloc[0],
        "years": sub["year"].tolist(),
        "point": sub["point"].tolist(),
        "lower": sub["lower"].tolist(),
        "upper": sub["upper"].tolist(),
        "backtest_mape": sub["backtest_mape"].iloc[0],
        "backtest_mae": sub["backtest_mae"].iloc[0],
        "n_obs": int(sub["n_obs"].iloc[0]),
        "disclaimer_text": DISCLAIMER_TEXT,
    }
