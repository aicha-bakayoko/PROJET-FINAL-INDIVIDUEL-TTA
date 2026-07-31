"""CLI: run per-series backtests + forecasts, persist the result tables.

Usage:
    python scripts/run_backtests.py
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from agrifood.analytics.forecasting.selector import run_forecasting  # noqa: E402
from agrifood.config import PROCESSED_DIR, get_settings  # noqa: E402


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = get_settings()
    panel_path = PROCESSED_DIR / "panel.parquet"
    if not panel_path.exists():
        raise SystemExit("panel.parquet not found - run scripts/build_dataset.py first")

    panel = pd.read_parquet(panel_path)
    fc = settings.forecast
    backtest_df, forecast_df = run_forecasting(
        panel, horizon=fc.get("horizon", 3), max_backtest_folds=fc.get("max_backtest_folds", 5),
        interval_level=fc.get("interval_level", 0.8), min_obs=fc.get("min_obs", 8),
    )
    backtest_df.to_parquet(PROCESSED_DIR / "backtest_report.parquet", index=False)
    forecast_df.to_parquet(PROCESSED_DIR / "forecast_report.parquet", index=False)

    n_series = (
        backtest_df[["domain", "area_key", "item_key", "element_key"]].drop_duplicates().shape[0]
        if not backtest_df.empty else 0
    )
    print(f"Backtested {n_series} series")
    print(f"backtest_report.parquet: {len(backtest_df)} rows")
    print(f"forecast_report.parquet: {len(forecast_df)} rows")
    if not backtest_df.empty:
        selected = backtest_df[backtest_df["is_selected"]]
        print("\nModel selection counts:")
        print(selected["model_name"].value_counts().to_string())
        finite_mape = selected["mape"].dropna()
        if len(finite_mape):
            print(f"\nSelected-model MAPE: median={finite_mape.median():.1f}%, mean={finite_mape.mean():.1f}%")


if __name__ == "__main__":
    main()
