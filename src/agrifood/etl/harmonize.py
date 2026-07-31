"""Map raw Element strings to configured indicators and validate units.

This is where the "control units/definitions" guardrail is enforced: every
row's reported Unit is checked against the expected unit for its matched
element (config/indicators.yaml, verified live against real FAOSTAT data at
config-authoring time). Mismatches are kept but flagged (`unit_ok=False`),
never silently coerced or dropped - a human reviewing data_quality_report.json
should see them.
"""
from __future__ import annotations

import logging

import pandas as pd

from agrifood.config import DomainSpec

logger = logging.getLogger(__name__)


def harmonize_domain(raw_df: pd.DataFrame, domain_key: str, domain_spec: DomainSpec,
                      year_start: int, year_end: int) -> pd.DataFrame:
    """Filter to configured elements/years and attach element/unit metadata."""
    if raw_df.empty:
        return _empty_harmonized(domain_key)

    df = raw_df.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df = df[(df["year"] >= year_start) & (df["year"] <= year_end)]

    element_key = pd.Series(pd.NA, index=df.index, dtype="object")
    for ekey, espec in domain_spec.elements.items():
        mask = df["element"].astype(str).map(espec.matches)
        element_key.loc[mask] = ekey
    df["element_key"] = element_key

    unmatched = int(df["element_key"].isna().sum())
    if unmatched:
        logger.info("[%s] %d rows did not match any configured element (ignored)", domain_key, unmatched)
    df = df[df["element_key"].notna()].copy()

    df["element_label_en"] = df["element_key"].map(lambda k: domain_spec.elements[k].label_en)
    df["element_label_fr"] = df["element_key"].map(lambda k: domain_spec.elements[k].label_fr)

    def _unit_ok(row) -> bool:
        expected = domain_spec.elements[row["element_key"]].expected_unit
        if not expected:
            return True
        return str(row["unit"]).strip() in expected

    df["unit_ok"] = df.apply(_unit_ok, axis=1)
    n_bad_unit = int((~df["unit_ok"]).sum())
    if n_bad_unit:
        bad_examples = (
            df.loc[~df["unit_ok"], ["element_key", "unit"]]
            .drop_duplicates()
            .to_dict("records")
        )
        logger.warning("[%s] %d rows have an unexpected unit: %s", domain_key, n_bad_unit, bad_examples)

    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["domain"] = domain_key

    return df[[
        "domain", "area_key", "area_name", "item_key", "item_name",
        "element_key", "element_label_en", "element_label_fr",
        "year", "unit", "unit_ok", "value", "flag", "flag_description",
    ]].reset_index(drop=True)


def _empty_harmonized(domain_key: str) -> pd.DataFrame:
    cols = [
        "domain", "area_key", "area_name", "item_key", "item_name",
        "element_key", "element_label_en", "element_label_fr",
        "year", "unit", "unit_ok", "value", "flag", "flag_description",
    ]
    return pd.DataFrame(columns=cols)
