"""Shock scenario arithmetic and guardrail presence."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from agrifood.analytics.scenarios import SCENARIO_DISCLAIMER, apply_shock


def test_shock_arithmetic_matches_hand_calculation():
    tb = pd.DataFrame([{
        "area_key": "x", "item_key": "y", "year": 2020,
        "production": 100.0, "imports": 30.0, "exports": 10.0,
        "apparent_consumption": 120.0, "self_sufficiency_ratio": 83.333, "import_dependency_ratio": 25.0,
    }])
    result = apply_shock(tb, "x", "y", 2020, shock_pct=-20)
    # shocked production = 100 * 0.8 = 80; shocked apparent = 80+30-10 = 100; shocked SSR = 80/100*100 = 80
    assert np.isclose(result.shocked_production, 80.0)
    assert np.isclose(result.shocked_ssr, 80.0)
    assert result.disclaimer == SCENARIO_DISCLAIMER


def test_shock_missing_series_raises():
    tb = pd.DataFrame([{
        "area_key": "x", "item_key": "y", "year": 2020, "production": 1.0,
        "imports": 0.0, "exports": 0.0, "apparent_consumption": 1.0,
        "self_sufficiency_ratio": 100.0, "import_dependency_ratio": 0.0,
    }])
    with pytest.raises(ValueError):
        apply_shock(tb, "nowhere", "nothing", 1999, -10)
