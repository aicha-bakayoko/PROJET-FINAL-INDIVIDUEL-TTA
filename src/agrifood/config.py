"""Configuration loading for the agri-food-intelligence agent.

Scope (countries, products, indicators) and analytics defaults live in
``config/*.yaml``. Secrets live in ``.env``. This module is the single entry
point every layer (ingest, ETL, analytics, agent, dashboard) uses to read
them, so scope changes never require touching code.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

try:  # optional; .env is convenient but not required
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is a soft dependency
    pass


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"


def ensure_dirs() -> None:
    """Create the data directories if they do not exist yet."""
    for d in (RAW_DIR, INTERIM_DIR, PROCESSED_DIR):
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Typed views over the raw YAML
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Entity:
    """A country or product entry, matched by name against real FAOSTAT data."""

    key: str
    name_en: str
    name_fr: str
    aliases: tuple[str, ...] = field(default_factory=tuple)

    def name(self, lang: str = "en") -> str:
        return self.name_fr if lang == "fr" else self.name_en

    def all_names(self) -> set[str]:
        names = {self.name_en, self.name_fr, *self.aliases}
        return {n.strip().casefold() for n in names if n}

    def matches(self, value: str) -> bool:
        return value.strip().casefold() in self.all_names()


@dataclass(frozen=True)
class ElementSpec:
    key: str
    match_values: tuple[str, ...]
    expected_unit: tuple[str, ...]
    label_en: str
    label_fr: str
    note: str = ""

    def label(self, lang: str = "en") -> str:
        return self.label_fr if lang == "fr" else self.label_en

    def matches(self, element_value: str) -> bool:
        target = element_value.strip().casefold()
        return any(target == mv.strip().casefold() for mv in self.match_values)


@dataclass(frozen=True)
class DomainSpec:
    key: str
    code: str
    label_en: str
    label_fr: str
    bulk_hint: str
    elements: dict[str, ElementSpec]

    def label(self, lang: str = "en") -> str:
        return self.label_fr if lang == "fr" else self.label_en


class Settings:
    """Parsed view of every config/*.yaml file with convenience accessors."""

    def __init__(self, raw_indicators: dict[str, Any], raw_countries: dict[str, Any],
                 raw_products: dict[str, Any], raw_settings: dict[str, Any]):
        self.year_start: int = int(raw_settings["years"]["start"])
        self.year_end: int = int(raw_settings["years"]["end"])
        self.default_source: str = raw_settings.get("default_source", "bulk")
        self.forecast: dict[str, Any] = raw_settings.get("forecast", {})
        self.anomalies: dict[str, Any] = raw_settings.get("anomalies", {})
        self.scenarios: dict[str, Any] = raw_settings.get("scenarios", {})
        self.llm: dict[str, Any] = raw_settings.get("llm", {})

        self.domains: dict[str, DomainSpec] = {}
        for dkey, d in raw_indicators["domains"].items():
            elements = {
                ekey: ElementSpec(
                    key=ekey,
                    match_values=tuple(e["match_values"]),
                    expected_unit=tuple(e.get("expected_unit", [])),
                    label_en=e.get("label_en", ekey),
                    label_fr=e.get("label_fr", ekey),
                    note=e.get("note", ""),
                )
                for ekey, e in d.get("elements", {}).items()
            }
            self.domains[dkey] = DomainSpec(
                key=dkey,
                code=d["code"],
                label_en=d.get("label_en", dkey),
                label_fr=d.get("label_fr", dkey),
                bulk_hint=d.get("bulk_hint", ""),
                elements=elements,
            )

        self.countries: list[Entity] = [self._entity(c) for c in raw_countries["countries"]]
        self.products: list[Entity] = [self._entity(p) for p in raw_products["products"]]

    @staticmethod
    def _entity(d: dict[str, Any]) -> Entity:
        return Entity(
            key=d["key"],
            name_en=d["name_en"],
            name_fr=d["name_fr"],
            aliases=tuple(d.get("aliases", [])),
        )

    @property
    def years(self) -> list[int]:
        return list(range(self.year_start, self.year_end + 1))

    def country(self, key: str) -> Entity:
        return next(c for c in self.countries if c.key == key)

    def product(self, key: str) -> Entity:
        return next(p for p in self.products if p.key == key)

    def country_keys(self) -> list[str]:
        return [c.key for c in self.countries]

    def product_keys(self) -> list[str]:
        return [p.key for p in self.products]


def _load_yaml(name: str) -> dict[str, Any]:
    with open(CONFIG_DIR / name, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        raw_indicators=_load_yaml("indicators.yaml"),
        raw_countries=_load_yaml("countries.yaml"),
        raw_products=_load_yaml("products.yaml"),
        raw_settings=_load_yaml("settings.yaml"),
    )


# ---------------------------------------------------------------------------
# Secrets / LLM environment
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LLMConfig:
    api_key: str | None
    base_url: str
    model_candidates: tuple[str, ...]
    temperature: float
    max_tokens: int
    faithfulness_policy: str

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)


def get_llm_config() -> LLMConfig:
    s = get_settings()
    return LLMConfig(
        api_key=os.getenv("OPENROUTER_API_KEY") or None,
        base_url=s.llm.get("base_url", "https://openrouter.ai/api/v1"),
        model_candidates=tuple(
            os.getenv("OPENROUTER_MODEL", "").split(",")
            if os.getenv("OPENROUTER_MODEL")
            else s.llm.get("model_candidates", [])
        ),
        temperature=float(s.llm.get("temperature", 0.2)),
        max_tokens=int(s.llm.get("max_tokens", 1400)),
        faithfulness_policy=s.llm.get("faithfulness_policy", "warn"),
    )
