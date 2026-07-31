"""Deterministic calculator functions the LLM briefing agent may draw on.

Every method returns a plain dict payload that carries an explicit citation
(domain, element, unit, country, item, year range) and also appends that
citation to a per-session `CitationLedger`. The LLM (agent/llm_client.py) is
never allowed to state a number that didn't come from here; the ledger is
the ground truth `agent/faithfulness.py` checks generated memo text against.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from agrifood.analytics.anomalies import detect_anomalies
from agrifood.analytics.breakpoints import detect_breakpoints
from agrifood.analytics.forecasting.forecast_service import get_forecast as _get_forecast_report
from agrifood.analytics.scenarios import ShockResult, apply_shock
from agrifood.config import get_settings
from agrifood.features.growth import add_yoy_growth, compute_cagr_table
from agrifood.features.trade_balance import compute_trade_balance


@dataclass
class Citation:
    domain: str
    element_label: str
    unit: str
    country: str
    item: str
    year_range: str

    def tag(self) -> str:
        unit_part = f", {self.unit}" if self.unit else ""
        return f"[source: FAOSTAT {self.domain}, {self.element_label}{unit_part}, {self.country}, {self.item}, {self.year_range}]"


@dataclass
class CitationLedger:
    citations: list[Citation] = field(default_factory=list)

    def add(self, citation: Citation) -> Citation:
        self.citations.append(citation)
        return citation

    def as_text_block(self) -> str:
        seen: set[str] = set()
        lines = []
        for c in self.citations:
            tag = c.tag()
            if tag not in seen:
                seen.add(tag)
                lines.append(f"- {tag}")
        return "\n".join(lines) if lines else "(no data was queried in this session)"


class Calculator:
    """Bound to one loaded panel; every public method is a citable data source."""

    def __init__(self, panel: pd.DataFrame, ledger: CitationLedger | None = None):
        self.panel = panel
        self.settings = get_settings()
        self.ledger = ledger or CitationLedger()
        self._trade_balance_cache: pd.DataFrame | None = None

    def _country_label(self, area_key: str) -> str:
        return self.settings.country(area_key).name_en

    def _product_label(self, item_key: str) -> str:
        return self.settings.product(item_key).name_en

    def _slice(self, domain: str, area_key: str, item_key: str, element_key: str) -> pd.DataFrame:
        """A clean, sorted series for one (domain, area, item, element) - dropna+sort
        here (not per-caller) so every Calculator method and the dashboard's own
        Overview tab compute growth/anomalies/forecasts off the identical rows;
        otherwise a series with an internal missing-year gap could silently
        produce different YoY/anomaly figures in the memo vs. what's shown on screen."""
        p = self.panel
        sub = p[(p["domain"] == domain) & (p["area_key"] == area_key)
                & (p["item_key"] == item_key) & (p["element_key"] == element_key)]
        return sub.dropna(subset=["value"]).sort_values("year")

    def _trade_balance(self) -> pd.DataFrame:
        if self._trade_balance_cache is None:
            self._trade_balance_cache = compute_trade_balance(self.panel)
        return self._trade_balance_cache

    # -- data sources ---------------------------------------------------
    def get_indicator_series(self, domain: str, area_key: str, item_key: str, element_key: str) -> dict:
        sub = self._slice(domain, area_key, item_key, element_key)
        if sub.empty:
            return {"years": [], "values": [], "unit": None, "citation": None}
        unit = sub["unit"].iloc[0]
        year_range = f"{int(sub['year'].min())}-{int(sub['year'].max())}"
        citation = self.ledger.add(Citation(
            domain, sub["element_label_en"].iloc[0], unit,
            self._country_label(area_key), self._product_label(item_key), year_range,
        ))
        return {"years": sub["year"].tolist(), "values": sub["value"].tolist(), "unit": unit, "citation": citation.tag()}

    def get_growth_stats(self, domain: str, area_key: str, item_key: str, element_key: str) -> dict:
        sub = self._slice(domain, area_key, item_key, element_key)
        if sub.empty:
            return {}
        sub = add_yoy_growth(sub)
        if sub.empty:
            return {}
        latest = sub.iloc[-1]
        cagr_table = compute_cagr_table(sub)
        cagr_pct = float(cagr_table["cagr_pct"].iloc[0]) if not cagr_table.empty and cagr_table["cagr_pct"].iloc[0] is not None else None
        unit = sub["unit"].iloc[0]
        year_range = f"{int(sub['year'].min())}-{int(sub['year'].max())}"
        citation = self.ledger.add(Citation(
            domain, sub["element_label_en"].iloc[0], unit,
            self._country_label(area_key), self._product_label(item_key), year_range,
        ))
        return {
            "latest_year": int(latest["year"]), "latest_value": float(latest["value"]),
            "latest_yoy_growth_pct": None if pd.isna(latest["yoy_growth_pct"]) else float(latest["yoy_growth_pct"]),
            "cagr_pct": cagr_pct, "unit": unit, "citation": citation.tag(),
        }

    def get_forecast(self, domain: str, area_key: str, item_key: str, element_key: str) -> dict | None:
        result = _get_forecast_report(domain, area_key, item_key, element_key)
        if result is None:
            return None
        year_range = f"{result['years'][0]}-{result['years'][-1]}"
        citation = self.ledger.add(Citation(
            domain, f"{element_key} forecast ({result['model_name']})", "",
            self._country_label(area_key), self._product_label(item_key), year_range,
        ))
        return {**result, "citation": citation.tag()}

    def get_anomalies(self, domain: str, area_key: str, item_key: str, element_key: str) -> dict:
        cfg = self.settings.anomalies
        sub = self._slice(domain, area_key, item_key, element_key)
        if sub.empty:
            return {"anomalies": [], "breaks": [], "citation": None}
        flagged = detect_anomalies(
            sub, cfg.get("z_threshold", 2.0), cfg.get("iqr_multiplier", 1.5), cfg.get("rolling_window", 5),
        )
        anomalies = flagged[flagged["is_anomaly"]]
        breaks = detect_breakpoints(sub, cfg.get("changepoint_penalty", 2), cfg.get("max_breakpoints", 2))
        year_range = f"{int(sub['year'].min())}-{int(sub['year'].max())}" if not sub.empty else ""
        citation = self.ledger.add(Citation(
            domain, "Anomaly & structural-break detection", "",
            self._country_label(area_key), self._product_label(item_key), year_range,
        ))
        return {
            "anomalies": [
                {"year": int(r.year), "value": float(r.value), "z_score": None if pd.isna(r.z_score) else float(r.z_score)}
                for r in anomalies.itertuples()
            ],
            "breaks": breaks.to_dict("records"),
            "citation": citation.tag(),
        }

    def get_trade_balance(self, area_key: str, item_key: str, year: int | None = None) -> dict:
        df = self._trade_balance()
        sub = df[(df["area_key"] == area_key) & (df["item_key"] == item_key)]
        if year is not None:
            sub = sub[sub["year"] == year]
        sub = sub.sort_values("year")
        if sub.empty:
            return {}
        latest = sub.iloc[-1]
        year_range = f"{int(sub['year'].min())}-{int(sub['year'].max())}"
        citation = self.ledger.add(Citation(
            "production+trade", "Self-sufficiency & import-dependency ratios", "%",
            self._country_label(area_key), self._product_label(item_key), year_range,
        ))
        return {
            "year": int(latest["year"]),
            "production": None if pd.isna(latest["production"]) else float(latest["production"]),
            "imports": float(latest["imports"]), "exports": float(latest["exports"]),
            "net_trade": float(latest["net_trade"]),
            "self_sufficiency_ratio": None if pd.isna(latest["self_sufficiency_ratio"]) else float(latest["self_sufficiency_ratio"]),
            "import_dependency_ratio": None if pd.isna(latest["import_dependency_ratio"]) else float(latest["import_dependency_ratio"]),
            "citation": citation.tag(),
        }

    def run_shock_scenario(self, area_key: str, item_key: str, year: int, shock_pct: float) -> ShockResult:
        result = apply_shock(self._trade_balance(), area_key, item_key, year, shock_pct)
        self.ledger.add(Citation(
            "scenario", "Hypothetical shock recompute", "%",
            self._country_label(area_key), self._product_label(item_key), str(year),
        ))
        return result

    def compare_countries(self, domain: str, item_key: str, element_key: str,
                           area_keys: list[str], year: int | None = None) -> dict:
        p = self.panel
        sub = p[(p["domain"] == domain) & (p["item_key"] == item_key)
                & (p["element_key"] == element_key) & (p["area_key"].isin(area_keys))].dropna(subset=["value"])
        if sub.empty:
            return {}
        target_year = year if year is not None else int(sub["year"].max())
        sub = sub[sub["year"] == target_year].sort_values("value", ascending=False)
        if sub.empty:
            return {}
        unit = sub["unit"].iloc[0]
        countries_label = ", ".join(self._country_label(a) for a in area_keys)
        citation = self.ledger.add(Citation(
            domain, sub["element_label_en"].iloc[0], unit,
            countries_label, self._product_label(item_key), str(target_year),
        ))
        return {
            "year": target_year,
            "ranking": [
                {"area_key": r.area_key, "country": self._country_label(r.area_key), "value": float(r.value)}
                for r in sub.itertuples()
            ],
            "unit": unit, "citation": citation.tag(),
        }
