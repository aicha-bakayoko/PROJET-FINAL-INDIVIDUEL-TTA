"""Stream-extract FAOSTAT bulk CSVs, filtered to configured countries/products.

The normalized CSVs can be very large (the Trade domain is ~275MB zipped);
this module reads each one in chunks straight out of the zip archive and
filters before accumulating, so it is never fully extracted to disk and peak
memory stays proportional to the filtered result, not the full file.
"""
from __future__ import annotations

import logging
import zipfile
from pathlib import Path

import pandas as pd

from agrifood.config import Entity

logger = logging.getLogger(__name__)

CHUNK_SIZE = 200_000
_SIDECAR_SUFFIXES = ("_AreaCodes.csv", "_Elements.csv", "_Flags.csv", "_ItemCodes.csv", "_Sources.csv", "_Symbols.csv")
_DATA_COLUMNS = ["Area", "Item", "Element", "Year", "Unit", "Value", "Flag"]


class AliasCollisionError(ValueError):
    """Raised when the same name/alias is configured for two different entities."""


def _build_alias_lookup(entities: list[Entity]) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for entity in entities:
        for name in entity.all_names():
            if name in lookup and lookup[name] != entity.key:
                raise AliasCollisionError(
                    f"Alias {name!r} is configured for both {lookup[name]!r} and {entity.key!r}"
                )
            lookup[name] = entity.key
    return lookup


def _find_main_csv(names: list[str]) -> str:
    candidates = [
        n for n in names
        if n.endswith(".csv") and not any(n.endswith(suf) for suf in _SIDECAR_SUFFIXES)
    ]
    if len(candidates) != 1:
        raise ValueError(f"Expected exactly one main data CSV in the zip, found: {candidates}")
    return candidates[0]


def _load_flag_descriptions(zf: zipfile.ZipFile, names: list[str]) -> dict[str, str]:
    flag_files = [n for n in names if n.endswith("_Flags.csv")]
    if not flag_files:
        return {}
    with zf.open(flag_files[0]) as f:
        df = pd.read_csv(f, encoding="utf-8")
    df.columns = [c.strip() for c in df.columns]
    desc_col = next(c for c in df.columns if c.strip().lower() == "description")
    return dict(zip(df["Flag"].astype(str).str.strip(), df[desc_col].astype(str).str.strip()))


class ExtractResult:
    def __init__(self, df: pd.DataFrame, raw_row_count: int):
        self.df = df
        self.raw_row_count = raw_row_count


def extract_domain(zip_path: Path, countries: list[Entity], products: list[Entity]) -> ExtractResult:
    """Return rows from a domain's bulk CSV matching the configured countries/products.

    Output columns: area_key, area_name, item_key, item_name, element,
    year, unit, value, flag, flag_description.
    """
    country_key_by_alias = _build_alias_lookup(countries)
    product_key_by_alias = _build_alias_lookup(products)

    frames: list[pd.DataFrame] = []
    raw_row_count = 0

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        main_csv = _find_main_csv(names)
        flag_desc = _load_flag_descriptions(zf, names)

        with zf.open(main_csv) as f:
            reader = pd.read_csv(f, encoding="utf-8", chunksize=CHUNK_SIZE, usecols=_DATA_COLUMNS)
            for chunk in reader:
                raw_row_count += len(chunk)
                area_norm = chunk["Area"].astype(str).str.strip().str.casefold()
                item_norm = chunk["Item"].astype(str).str.strip().str.casefold()
                mask = area_norm.isin(country_key_by_alias) & item_norm.isin(product_key_by_alias)
                if not mask.any():
                    continue
                sub = chunk.loc[mask].copy()
                sub["area_key"] = area_norm.loc[mask].map(country_key_by_alias)
                sub["item_key"] = item_norm.loc[mask].map(product_key_by_alias)
                frames.append(sub)

    if frames:
        result = pd.concat(frames, ignore_index=True)
    else:
        result = pd.DataFrame(columns=_DATA_COLUMNS + ["area_key", "item_key"])

    result = result.rename(columns={
        "Area": "area_name", "Item": "item_name", "Element": "element",
        "Year": "year", "Unit": "unit", "Value": "value", "Flag": "flag",
    })
    result["flag_description"] = result["flag"].astype(str).str.strip().map(flag_desc)
    logger.info("extracted %d/%d rows", len(result), raw_row_count)
    return ExtractResult(df=result, raw_row_count=raw_row_count)
