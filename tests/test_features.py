"""Feature engineering correctness against hand-calculated values."""
from __future__ import annotations

import numpy as np
import pandas as pd

from agrifood.features.growth import add_yoy_growth, compute_cagr_table
from agrifood.features.trade_balance import compute_trade_balance


def _series_df(values: list[float], element_key: str = "production", domain: str = "production") -> pd.DataFrame:
    n = len(values)
    return pd.DataFrame({
        "domain": domain, "area_key": "x", "item_key": "y", "element_key": element_key,
        "year": list(range(2004, 2004 + n)), "value": values,
    })


def test_yoy_growth_hand_calculated():
    out = add_yoy_growth(_series_df([100, 110, 121]))
    assert pd.isna(out["yoy_growth_pct"].iloc[0])
    assert np.isclose(out["yoy_growth_pct"].iloc[1], 10.0)
    assert np.isclose(out["yoy_growth_pct"].iloc[2], 10.0)


def test_yoy_growth_guards_nonpositive_prior():
    out = add_yoy_growth(_series_df([-5, 10, 20]))
    assert pd.isna(out["yoy_growth_pct"].iloc[1])  # prior <= 0: undefined, not a garbage huge number


def test_cagr_hand_calculated():
    out = compute_cagr_table(_series_df([100, 100, 100, 133.1]))  # 3-year span, ~10% CAGR
    assert np.isclose(out["cagr_pct"].iloc[0], 10.0, atol=0.1)


def test_trade_balance_formulas():
    panel = pd.DataFrame([
        {"domain": "production", "area_key": "x", "item_key": "y", "element_key": "production", "year": 2020, "value": 100.0},
        {"domain": "trade", "area_key": "x", "item_key": "y", "element_key": "import_qty", "year": 2020, "value": 30.0},
        {"domain": "trade", "area_key": "x", "item_key": "y", "element_key": "export_qty", "year": 2020, "value": 10.0},
    ])
    row = compute_trade_balance(panel).iloc[0]
    # apparent consumption = 100 + 30 - 10 = 120
    assert np.isclose(row["apparent_consumption"], 120.0)
    assert np.isclose(row["self_sufficiency_ratio"], 100 / 120 * 100, atol=0.01)
    assert np.isclose(row["import_dependency_ratio"], 30 / 120 * 100, atol=0.01)
    assert row["net_trade"] == 20.0  # imports - exports


def test_trade_balance_ratio_undefined_when_apparent_consumption_not_positive():
    panel = pd.DataFrame([
        {"domain": "production", "area_key": "x", "item_key": "y", "element_key": "production", "year": 2020, "value": 0.0},
        {"domain": "trade", "area_key": "x", "item_key": "y", "element_key": "import_qty", "year": 2020, "value": 0.0},
        {"domain": "trade", "area_key": "x", "item_key": "y", "element_key": "export_qty", "year": 2020, "value": 0.0},
    ])
    row = compute_trade_balance(panel).iloc[0]
    assert pd.isna(row["self_sufficiency_ratio"])
    assert pd.isna(row["import_dependency_ratio"])
