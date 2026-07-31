"""Cached, validated download of FAOSTAT bulk normalized CSV zips.

This is the PRIMARY ingestion path (see project README): FAOSTAT's bulk
download host responded reliably during development while the REST API host
was intermittently down (Cloudflare 521s), so bulk zips - not the API - are
the default data source and need no credentials.
"""
from __future__ import annotations

import logging
import zipfile
from pathlib import Path

import requests
import tenacity

from agrifood.config import RAW_DIR
from agrifood.ingest.dataset_registry import bulk_url_for, resolve_bulk_filename

logger = logging.getLogger(__name__)


class DownloadError(RuntimeError):
    pass


@tenacity.retry(
    stop=tenacity.stop_after_attempt(4),
    wait=tenacity.wait_exponential(multiplier=1, min=2, max=20),
    reraise=True,
)
def _stream_download(url: str, dest: Path) -> None:
    with requests.get(url, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1 << 20):
                if chunk:
                    f.write(chunk)
        tmp.replace(dest)


def download_domain_zip(domain_key: str, domain_code: str, bulk_hint: str, force: bool = False) -> Path:
    """Download (or reuse a cached copy of) a domain's bulk zip.

    Returns the local path to a *validated* zip file. Raises DownloadError if
    the downloaded file is not actually a valid zip (guards against silently
    caching an HTML error page from a transient Cloudflare failure as if it
    were real data).
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    filename = resolve_bulk_filename(domain_code, bulk_hint)
    dest = RAW_DIR / filename

    if dest.exists() and not force:
        if zipfile.is_zipfile(dest):
            logger.info("[%s] using cached %s", domain_key, dest.name)
            return dest
        logger.warning("[%s] cached file %s is not a valid zip; re-downloading.", domain_key, dest.name)

    url = bulk_url_for(filename)
    logger.info("[%s] downloading %s ...", domain_key, url)
    _stream_download(url, dest)

    if not zipfile.is_zipfile(dest):
        dest.unlink(missing_ok=True)
        raise DownloadError(
            f"Downloaded file for domain {domain_code} ({url}) is not a valid zip "
            "(likely a Cloudflare/error page was saved instead of real data)."
        )
    return dest
