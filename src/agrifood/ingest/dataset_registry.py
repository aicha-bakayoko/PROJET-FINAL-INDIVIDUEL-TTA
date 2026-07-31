"""Resolve FAOSTAT domain codes to their current bulk-download zip filenames.

FAOSTAT periodically renames its bulk export files, so we don't hardcode
filenames: we fetch the dataset index once, cache it, and look up the
current filename for each domain code by inspecting the index. If the index
is unreachable (network issue) we fall back to the `bulk_hint` recorded in
config/indicators.yaml, which was correct at the time this project was built.
"""
from __future__ import annotations

import logging
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
import tenacity

from agrifood.config import RAW_DIR

logger = logging.getLogger(__name__)

DATASET_INDEX_URL = "https://bulks-faostat.fao.org/production/datasets_E.xml"
BULK_BASE_URL = "https://bulks-faostat.fao.org/production/"


@tenacity.retry(
    stop=tenacity.stop_after_attempt(3),
    wait=tenacity.wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
def _fetch_index_xml() -> str:
    resp = requests.get(DATASET_INDEX_URL, timeout=30)
    resp.raise_for_status()
    return resp.text


def _cached_index_path() -> Path:
    return RAW_DIR / "_datasets_index.xml"


def get_index_xml(force_refresh: bool = False) -> str | None:
    """Return the raw dataset index XML, using a local cache when possible."""
    cache_path = _cached_index_path()
    if not force_refresh and cache_path.exists():
        return cache_path.read_text(encoding="utf-8", errors="replace")
    try:
        xml_text = _fetch_index_xml()
    except Exception as exc:  # network flaky by design in this environment
        logger.warning("Could not fetch FAOSTAT dataset index (%s); will use bulk_hint fallback.", exc)
        return None
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(xml_text, encoding="utf-8")
    return xml_text


def resolve_bulk_filename(domain_code: str, bulk_hint: str) -> str:
    """Return the current bulk zip filename for a FAOSTAT domain code.

    Tries the live dataset index first (matching entries whose
    DatasetCode == domain_code), falls back to `bulk_hint` if the index is
    unavailable or doesn't contain the domain.
    """
    xml_text = get_index_xml()
    if xml_text:
        try:
            root = ET.fromstring(xml_text)
            for dataset in root.iter():
                code_el = dataset.find("DatasetCode") if hasattr(dataset, "find") else None
                if code_el is not None and code_el.text and code_el.text.strip().upper() == domain_code.upper():
                    file_el = dataset.find("FileLocation")
                    if file_el is not None and file_el.text:
                        filename = file_el.text.strip().rsplit("/", 1)[-1]
                        if filename:
                            return filename
        except ET.ParseError as exc:
            logger.warning("Dataset index XML did not parse (%s); using bulk_hint fallback.", exc)
    return bulk_hint


def bulk_url_for(filename: str) -> str:
    return BULK_BASE_URL + filename
