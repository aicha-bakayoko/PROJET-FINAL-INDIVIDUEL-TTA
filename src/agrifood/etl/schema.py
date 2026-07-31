"""Pandera schema for the tidy FAOSTAT panel written to data/processed/panel.parquet.

Validating against this schema at the end of the ETL is what makes the
"numeric accuracy" guarantee checkable in CI/tests rather than just implied.
"""
from __future__ import annotations

import pandera as pa
from pandera import Check, Column, DataFrameSchema

PANEL_SCHEMA = DataFrameSchema(
    {
        "domain": Column(str, Check.isin(["production", "trade", "prices", "emissions"])),
        "area_key": Column(str),
        "area_name": Column(str),
        "item_key": Column(str),
        "item_name": Column(str),
        "element_key": Column(str),
        "element_label_en": Column(str),
        "element_label_fr": Column(str),
        "year": Column(int, Check.in_range(1900, 2100)),
        "unit": Column(str, nullable=True),
        "unit_ok": Column(bool),
        "value": Column(float, nullable=True),
        "flag": Column(str, nullable=True),
        "flag_description": Column(str, nullable=True),
    },
    strict=False,
    coerce=True,
)


def validate_panel(df: pa.typing.DataFrame) -> pa.typing.DataFrame:
    return PANEL_SCHEMA.validate(df, lazy=True)
