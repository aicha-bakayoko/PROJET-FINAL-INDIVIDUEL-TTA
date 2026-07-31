"""Producer price features.

FAOSTAT's Producer Price (USD/tonne) series uses FAO's own USD conversion,
not an independently FX/inflation-adjusted series - `fx_caveat` is attached
to every row so charts, memos, and cross-country comparisons surface the
limitation instead of silently implying full comparability
(docs/data_dictionary.md has the full explanation).
"""
from __future__ import annotations

import pandas as pd

from agrifood.features.growth import SERIES_KEYS, add_yoy_growth
from agrifood.features.rolling import add_rolling_stats

FX_CAVEAT = "FAO's own USD conversion; not independently FX- or inflation-adjusted."


def add_price_features(panel: pd.DataFrame, rolling_window: int = 5) -> pd.DataFrame:
    prices = panel[(panel["domain"] == "prices") & (panel["element_key"] == "producer_price_usd")].copy()
    if prices.empty:
        return prices.assign(price_volatility=pd.Series(dtype=float), fx_caveat=pd.Series(dtype=str))

    prices = add_yoy_growth(prices)
    prices = add_rolling_stats(prices, window=rolling_window)
    vol = prices.groupby(SERIES_KEYS)["yoy_growth_pct"].transform(
        lambda s: s.rolling(rolling_window, min_periods=max(2, rolling_window // 2)).std()
    )
    prices["price_volatility"] = vol
    prices["fx_caveat"] = FX_CAVEAT
    return prices
