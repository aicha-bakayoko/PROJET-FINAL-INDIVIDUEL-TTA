"""ETL correctness: exact-match alias lookup (not substring), unit validation, year filtering."""
from __future__ import annotations

import pandas as pd
import pytest

from agrifood.config import DomainSpec, ElementSpec, Entity
from agrifood.etl.extract import AliasCollisionError, _build_alias_lookup
from agrifood.etl.harmonize import harmonize_domain


def test_alias_lookup_is_exact_not_substring():
    # Real-world regression: a substring match on "Mali" would also match "Somalia".
    countries = [
        Entity(key="mali", name_en="Mali", name_fr="Mali", aliases=("Mali",)),
        Entity(key="somalia", name_en="Somalia", name_fr="Somalie", aliases=("Somalia",)),
    ]
    lookup = _build_alias_lookup(countries)
    assert lookup["mali"] == "mali"
    assert lookup["somalia"] == "somalia"
    assert lookup["somalie"] == "somalia"  # name_fr is also a valid lookup key
    assert set(lookup.keys()) == {"mali", "somalia", "somalie"}  # no fuzzy/derived keys sneak in


def test_alias_collision_raises():
    countries = [
        Entity(key="a", name_en="Same Name", name_fr="Same Name", aliases=()),
        Entity(key="b", name_en="Same Name", name_fr="Autre", aliases=()),
    ]
    with pytest.raises(AliasCollisionError):
        _build_alias_lookup(countries)


def _domain_spec() -> DomainSpec:
    return DomainSpec(
        key="production", code="QCL", label_en="Production", label_fr="Production", bulk_hint="x.zip",
        elements={
            "production": ElementSpec(
                key="production", match_values=("Production",), expected_unit=("t",),
                label_en="Production", label_fr="Production",
            ),
        },
    )


def test_harmonize_filters_years_and_elements_and_flags_unit_mismatch():
    raw = pd.DataFrame({
        "area_key": ["x", "x", "x"], "area_name": ["X", "X", "X"],
        "item_key": ["y", "y", "y"], "item_name": ["Y", "Y", "Y"],
        "element": ["Production", "Production", "Area harvested"],
        "year": [2004, 1999, 2004], "unit": ["kg", "t", "ha"],
        "value": [100, 200, 5], "flag": ["A", "A", "A"], "flag_description": ["", "", ""],
    })
    out = harmonize_domain(raw, "production", _domain_spec(), year_start=2004, year_end=2023)

    # The 1999 row is out of the configured year range; the "Area harvested"
    # row has no configured ElementSpec in this minimal domain - both dropped.
    assert len(out) == 1
    assert bool(out.iloc[0]["unit_ok"]) is False  # unit is "kg", expected "t" - flagged, not silently coerced
