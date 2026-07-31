"""Cached data loaders shared across the dashboard.

Loaders are cached with `st.cache_data`/`st.cache_resource` so switching
filters in the UI never re-reads parquet files from disk or reparses YAML -
only cheap in-memory filtering happens on rerun.
"""
from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from agrifood.config import PROCESSED_DIR, Settings, get_settings


@st.cache_resource
def load_settings() -> Settings:
    return get_settings()


@st.cache_data(ttl="1h")
def load_panel() -> pd.DataFrame:
    path = PROCESSED_DIR / "panel.parquet"
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


@st.cache_data(ttl="1h")
def load_backtest_report() -> pd.DataFrame:
    path = PROCESSED_DIR / "backtest_report.parquet"
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


@st.cache_data(ttl="1h")
def load_forecast_report() -> pd.DataFrame:
    path = PROCESSED_DIR / "forecast_report.parquet"
    return pd.read_parquet(path) if path.exists() else pd.DataFrame()


@st.cache_data(ttl="1h")
def load_data_quality_report() -> dict:
    path = PROCESSED_DIR / "data_quality_report.json"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
