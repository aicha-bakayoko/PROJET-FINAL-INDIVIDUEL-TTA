"""Shared test fixtures.

All tests run fully offline against synthetic data shaped like real ETL
output - no network access, no dependency on data/processed artifacts. Where
a fixture needs a country/product label (via Calculator, which looks entities
up in config/*.yaml), it uses "nigeria"/"maize" - real config keys - so
Settings.country()/product() resolve correctly even though the *values* are
entirely fabricated.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def synthetic_panel() -> pd.DataFrame:
    """A small synthetic panel covering production/trade/prices for one real
    (country, product) pair, shaped exactly like the real ETL output."""
    years = list(range(2004, 2024))  # 20 years
    rng = np.random.default_rng(0)

    def _rows(domain, element_key, element_label, unit, base, trend):
        values = base + trend * np.arange(len(years)) + rng.normal(0, base * 0.02, len(years))
        return pd.DataFrame({
            "domain": domain, "area_key": "nigeria", "area_name": "Nigeria",
            "item_key": "maize", "item_name": "Maize (corn)",
            "element_key": element_key, "element_label_en": element_label, "element_label_fr": element_label,
            "year": years, "unit": unit, "unit_ok": True, "value": values,
            "flag": "A", "flag_description": "Official figure",
        })

    frames = [
        _rows("production", "production", "Production", "t", 100_000, 2_000),
        _rows("trade", "import_qty", "Import quantity", "t", 5_000, 100),
        _rows("trade", "export_qty", "Export quantity", "t", 8_000, 150),
        _rows("prices", "producer_price_usd", "Producer price (USD/t)", "USD", 300, 5),
    ]
    return pd.concat(frames, ignore_index=True)
