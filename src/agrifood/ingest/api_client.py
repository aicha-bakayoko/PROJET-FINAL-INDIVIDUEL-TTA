"""Optional secondary ingestion path: the targeted FAOSTAT REST API.

Not used by default (see config/settings.yaml `default_source: bulk`) because
the API host returned Cloudflare 521 errors during development and now
requires a token for most queries. Kept as an opt-in enrichment path for
targeted pulls when the API is healthy and FAOSTAT_TOKEN is configured.
"""
from __future__ import annotations

import logging
import os

import requests
import tenacity

logger = logging.getLogger(__name__)

API_BASE = "https://fenixservices.fao.org/faostat/api/v1/en"


class ApiUnavailableError(RuntimeError):
    pass


@tenacity.retry(
    stop=tenacity.stop_after_attempt(3),
    wait=tenacity.wait_exponential(multiplier=1, min=2, max=15),
    retry=tenacity.retry_if_exception_type((requests.ConnectionError, requests.Timeout)),
    reraise=True,
)
def fetch_domain_csv(domain_code: str, area_codes: list[str], item_codes: list[str],
                      element_codes: list[str], years: list[int]) -> str:
    """Fetch a CSV payload from the FAOSTAT API for a narrow slice of data.

    Raises ApiUnavailableError on non-2xx responses (including Cloudflare 5xx)
    so callers can fall back to the bulk path instead of crashing the pipeline.
    """
    token = os.getenv("FAOSTAT_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    params = {
        "area": ",".join(area_codes),
        "item": ",".join(item_codes),
        "element": ",".join(element_codes),
        "year": ",".join(str(y) for y in years),
        "show_codes": "true",
        "show_unit": "true",
        "show_flags": "true",
        "output_type": "csv",
    }
    url = f"{API_BASE}/data/{domain_code}"
    resp = requests.get(url, params=params, headers=headers, timeout=30)
    if resp.status_code >= 500:
        raise ApiUnavailableError(f"FAOSTAT API returned {resp.status_code} for domain {domain_code}")
    resp.raise_for_status()
    return resp.text
