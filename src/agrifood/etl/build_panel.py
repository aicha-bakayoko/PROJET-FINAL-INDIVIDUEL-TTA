"""Orchestrate ingest -> extract -> harmonize into one tidy panel.parquet.

Also writes data/processed/data_quality_report.json: per-domain row counts,
unexpected-unit counts, and country/product coverage. That report is itself
citable evidence for the "control units/definitions" guardrail, and the
"every configured code actually appears in the panel" check catches config
typos (wrong country/product name) early instead of silently under-covering.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

import pandas as pd

from agrifood.config import PROCESSED_DIR, Settings, ensure_dirs, get_settings
from agrifood.etl.extract import extract_domain
from agrifood.etl.harmonize import harmonize_domain
from agrifood.etl.schema import validate_panel
from agrifood.ingest.bulk_download import download_domain_zip

logger = logging.getLogger(__name__)


def build_dataset(settings: Settings | None = None, force_download: bool = False) -> tuple[pd.DataFrame, dict]:
    settings = settings or get_settings()
    ensure_dirs()

    domain_frames: list[pd.DataFrame] = []
    domain_reports: dict[str, dict] = {}

    for domain_key, domain_spec in settings.domains.items():
        t0 = time.time()
        try:
            zip_path = download_domain_zip(domain_key, domain_spec.code, domain_spec.bulk_hint, force=force_download)
            extracted = extract_domain(zip_path, settings.countries, settings.products)
            harmonized = harmonize_domain(extracted.df, domain_key, domain_spec, settings.year_start, settings.year_end)
            domain_frames.append(harmonized)
            domain_reports[domain_key] = {
                "status": "ok",
                "raw_rows": extracted.raw_row_count,
                "matched_rows": int(len(harmonized)),
                "unexpected_unit_rows": int((~harmonized["unit_ok"]).sum()) if len(harmonized) else 0,
                "countries_covered": sorted(harmonized["area_key"].unique().tolist()) if len(harmonized) else [],
                "products_covered": sorted(harmonized["item_key"].unique().tolist()) if len(harmonized) else [],
                "seconds": round(time.time() - t0, 1),
            }
        except Exception as exc:
            logger.exception("[%s] failed", domain_key)
            domain_reports[domain_key] = {"status": "error", "error": str(exc), "seconds": round(time.time() - t0, 1)}

    panel = pd.concat(domain_frames, ignore_index=True) if domain_frames else pd.DataFrame()
    panel = validate_panel(panel)

    missing_countries = [
        c.key for c in settings.countries
        if panel.empty or c.key not in set(panel["area_key"])
    ]
    missing_products = [
        p.key for p in settings.products
        if panel.empty or p.key not in set(panel["item_key"])
    ]

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": settings.default_source,
        "year_start": settings.year_start,
        "year_end": settings.year_end,
        "total_rows": int(len(panel)),
        "domains": domain_reports,
        "missing_countries_in_panel": missing_countries,
        "missing_products_in_panel": missing_products,
    }

    panel.to_parquet(PROCESSED_DIR / "panel.parquet", index=False)
    with open(PROCESSED_DIR / "data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    if missing_countries:
        logger.warning("Countries with zero rows across all domains: %s", missing_countries)
    if missing_products:
        logger.warning("Products with zero rows across all domains: %s", missing_products)

    return panel, report
