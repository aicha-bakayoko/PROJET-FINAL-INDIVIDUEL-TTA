"""CLI entry point: download FAOSTAT bulk data and build data/processed/panel.parquet.

Usage:
    python scripts/build_dataset.py [--force]
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agrifood.etl.build_panel import build_dataset  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Re-download bulk zips even if cached")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    panel, report = build_dataset(force_download=args.force)

    print("\n=== Build summary ===")
    print(f"Total rows: {report['total_rows']}")
    for domain, stats in report["domains"].items():
        if stats["status"] == "ok":
            print(
                f"  {domain}: {stats['matched_rows']} rows "
                f"({stats['unexpected_unit_rows']} unexpected-unit), "
                f"{len(stats['countries_covered'])} countries, "
                f"{len(stats['products_covered'])} products, "
                f"{stats['seconds']}s"
            )
        else:
            print(f"  {domain}: ERROR - {stats['error']}")
    if report["missing_countries_in_panel"]:
        print(f"WARNING - countries with zero rows in ALL domains: {report['missing_countries_in_panel']}")
    if report["missing_products_in_panel"]:
        print(f"WARNING - products with zero rows in ALL domains: {report['missing_products_in_panel']}")


if __name__ == "__main__":
    main()
