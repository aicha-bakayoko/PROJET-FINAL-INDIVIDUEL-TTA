"""Synthetic-injection validation harness for the anomaly/breakpoint detectors.

Generates clean synthetic annual series, injects a known shock at a known
year, and checks whether the detector flags a year within a +-1 tolerance
window. This gives a fully labeled, fully automatable precision/recall
estimate for "alert precision" (the brief's required metric) - the
alternative (asserting specific unverified historical drought/conflict
years) would itself risk violating the citation guardrail.

Usage:
    python scripts/validate_alerts.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from agrifood.analytics.anomalies import detect_anomalies  # noqa: E402
from agrifood.analytics.breakpoints import detect_breakpoints_series  # noqa: E402

RNG = np.random.default_rng(42)
N_TRIALS = 200
SERIES_LENGTH = 20
BASE_YEAR = 2000
TOLERANCE_YEARS = 1


def _make_series(shock_kind: str, shock_idx: int, magnitude: float, noise: np.ndarray) -> np.ndarray:
    idx = np.arange(SERIES_LENGTH)
    base = 1000 + 15 * idx + noise
    if shock_kind == "dip":
        base[shock_idx] *= (1 - magnitude)
    elif shock_kind == "step":
        base[shock_idx:] += base[shock_idx] * magnitude
    return base


def _series_df(values: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame({
        "domain": "synthetic", "area_key": "x", "item_key": "y", "element_key": "z",
        "year": BASE_YEAR + np.arange(SERIES_LENGTH), "value": values,
    })


def _flagged_years(df_result: pd.DataFrame) -> set[int]:
    return set(df_result.loc[df_result["is_anomaly"], "year"].tolist())


def validate_anomaly_detector() -> dict:
    tp = fp = fn = 0
    for _ in range(N_TRIALS):
        shock_kind = RNG.choice(["dip", "step"])
        shock_idx = int(RNG.integers(5, SERIES_LENGTH - 3))
        shock_year = BASE_YEAR + shock_idx
        magnitude = float(RNG.uniform(0.25, 0.6))
        noise = RNG.normal(0, 10, size=SERIES_LENGTH)

        shocked = _series_df(_make_series(shock_kind, shock_idx, magnitude, noise))
        flagged_years = _flagged_years(detect_anomalies(shocked, z_threshold=2.0, iqr_multiplier=1.5, rolling_window=5))
        if any(abs(y - shock_year) <= TOLERANCE_YEARS for y in flagged_years):
            tp += 1
        else:
            fn += 1

        clean = _series_df(_make_series(shock_kind, shock_idx, 0.0, noise))
        clean_flagged_years = _flagged_years(detect_anomalies(clean, z_threshold=2.0, iqr_multiplier=1.5, rolling_window=5))
        fp += len(clean_flagged_years)

    precision = tp / (tp + fp) if (tp + fp) else float("nan")
    recall = tp / (tp + fn) if (tp + fn) else float("nan")
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall}


def validate_breakpoint_detector() -> dict:
    tp = fn = 0
    for _ in range(N_TRIALS):
        shock_idx = int(RNG.integers(5, SERIES_LENGTH - 3))
        shock_year = BASE_YEAR + shock_idx
        magnitude = float(RNG.uniform(0.3, 0.6))
        noise = RNG.normal(0, 10, size=SERIES_LENGTH)
        values = _make_series("step", shock_idx, magnitude, noise)
        bp_indices = detect_breakpoints_series(values, penalty_scale=2.0, max_breakpoints=2)
        bp_years = {BASE_YEAR + i for i in bp_indices}
        if any(abs(y - shock_year) <= TOLERANCE_YEARS for y in bp_years):
            tp += 1
        else:
            fn += 1
    recall = tp / (tp + fn) if (tp + fn) else float("nan")
    return {"tp": tp, "fn": fn, "recall": recall}


def main() -> None:
    anomaly_stats = validate_anomaly_detector()
    breakpoint_stats = validate_breakpoint_detector()
    print("=== Anomaly detector (rolling z-score + full-series IQR) ===")
    print(
        f"precision={anomaly_stats['precision']:.3f} recall={anomaly_stats['recall']:.3f} "
        f"(tp={anomaly_stats['tp']} fp={anomaly_stats['fp']} fn={anomaly_stats['fn']}) over {N_TRIALS} trials"
    )
    print("=== Breakpoint detector (ruptures PELT) ===")
    print(f"recall={breakpoint_stats['recall']:.3f} (tp={breakpoint_stats['tp']} fn={breakpoint_stats['fn']}) over {N_TRIALS} trials")


if __name__ == "__main__":
    main()
