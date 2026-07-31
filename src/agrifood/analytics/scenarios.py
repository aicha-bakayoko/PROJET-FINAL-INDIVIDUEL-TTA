"""Shock scenario engine (the brief's mandatory advanced extension).

Deliberately a pure, single-year, fully-auditable recompute - NOT a model
refit and NOT a multi-year propagation - so every number in the result is
directly traceable to a simple formula, never a re-estimated model. Every
result carries `SCENARIO_DISCLAIMER`, which the dashboard and memo both
surface as a persistent banner (defense-in-depth alongside the forecast
disclaimer in analytics/forecasting/selector.py).
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

SCENARIO_DISCLAIMER = "Hypothetical illustrative scenario, not a forecast or prediction of actual events."


@dataclass
class ShockResult:
    area_key: str
    item_key: str
    year: int
    shock_pct: float
    baseline_production: float | None
    shocked_production: float | None
    baseline_imports: float
    baseline_exports: float
    baseline_ssr: float | None
    shocked_ssr: float | None
    baseline_idr: float | None
    shocked_idr: float | None
    disclaimer: str = SCENARIO_DISCLAIMER


def _ratios(production: float | None, imports: float, apparent: float | None) -> tuple[float | None, float | None]:
    if production is None or apparent is None or apparent <= 0:
        return None, None
    return production / apparent * 100, imports / apparent * 100


def apply_shock(trade_balance_df: pd.DataFrame, area_key: str, item_key: str,
                 year: int, shock_pct: float) -> ShockResult:
    row = trade_balance_df[
        (trade_balance_df["area_key"] == area_key)
        & (trade_balance_df["item_key"] == item_key)
        & (trade_balance_df["year"] == year)
    ]
    if row.empty:
        raise ValueError(f"No trade-balance data for area={area_key!r} item={item_key!r} year={year!r}")
    row = row.iloc[0]

    baseline_production = None if pd.isna(row["production"]) else float(row["production"])
    imports, exports = float(row["imports"]), float(row["exports"])
    baseline_apparent = None if pd.isna(row["apparent_consumption"]) else float(row["apparent_consumption"])

    if baseline_production is None:
        shocked_production, shocked_apparent = None, None
    else:
        shocked_production = baseline_production * (1 + shock_pct / 100)
        shocked_apparent = shocked_production + imports - exports

    baseline_ssr, baseline_idr = _ratios(baseline_production, imports, baseline_apparent)
    shocked_ssr, shocked_idr = _ratios(shocked_production, imports, shocked_apparent)

    return ShockResult(
        area_key=area_key, item_key=item_key, year=year, shock_pct=shock_pct,
        baseline_production=baseline_production, shocked_production=shocked_production,
        baseline_imports=imports, baseline_exports=exports,
        baseline_ssr=baseline_ssr, shocked_ssr=shocked_ssr,
        baseline_idr=baseline_idr, shocked_idr=shocked_idr,
    )
