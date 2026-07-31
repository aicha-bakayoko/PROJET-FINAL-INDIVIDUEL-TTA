"""Orchestrates memo generation.

If OPENROUTER_API_KEY is configured, tries the live LLM path and runs the
faithfulness check on its output; otherwise (or if the LLM call fails) falls
back to the deterministic template path. Both return the same MemoResult
shape, so the dashboard doesn't need to know or care which one ran - the
`source` field and the faithfulness banner communicate that to the user.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from agrifood.agent.calculator import Calculator, CitationLedger
from agrifood.agent.faithfulness import FaithfulnessReport, check_faithfulness, collect_known_values
from agrifood.agent.llm_client import LLMUnavailableError, NoAPIKeyConfigured, generate_memo_text
from agrifood.agent.template_memo import generate_template_memo
from agrifood.config import get_llm_config, get_settings


@dataclass
class MemoResult:
    text: str
    source: str  # "llm" or "template"
    faithfulness: FaithfulnessReport
    sources_block: str
    llm_error: str | None = None


def _build_data_pack(calc: Calculator, domain: str, area_key: str, item_key: str, element_key: str,
                      include_forecast: bool, shock) -> dict:
    pack: dict = {
        "growth_stats": calc.get_growth_stats(domain, area_key, item_key, element_key),
        "anomalies": calc.get_anomalies(domain, area_key, item_key, element_key),
        "trade_balance": calc.get_trade_balance(area_key, item_key),
    }
    if include_forecast:
        pack["forecast"] = calc.get_forecast(domain, area_key, item_key, element_key)
    if shock is not None:
        pack["scenario"] = {**shock.__dict__}
    return pack


def generate_memo(panel: pd.DataFrame, domain: str, area_key: str, item_key: str, element_key: str,
                   include_forecast: bool = True, shock_pct: float | None = None,
                   shock_year: int | None = None) -> MemoResult:
    settings = get_settings()
    ledger = CitationLedger()
    calc = Calculator(panel, ledger=ledger)

    shock = None
    if shock_pct is not None and shock_year is not None:
        shock = calc.run_shock_scenario(area_key, item_key, shock_year, shock_pct)

    data_pack = _build_data_pack(calc, domain, area_key, item_key, element_key, include_forecast, shock)
    known_values = collect_known_values(data_pack)
    sources_block = ledger.as_text_block()

    llm_cfg = get_llm_config()
    llm_error: str | None = None
    if llm_cfg.enabled:
        data_pack_text = f"DATA PACK (JSON):\n{data_pack}\n\nCITATION LEDGER (use these exact tags):\n{sources_block}"
        try:
            text = generate_memo_text(data_pack_text)
            report = check_faithfulness(text, known_values)
            return MemoResult(text=text, source="llm", faithfulness=report, sources_block=sources_block)
        except NoAPIKeyConfigured:
            pass  # fall through to the deterministic template path, no banner
        except LLMUnavailableError as exc:
            llm_error = str(exc)  # a key IS configured but the call still failed - surface it

    text = generate_template_memo(settings, area_key, item_key, sources_block, data_pack)
    report = check_faithfulness(text, known_values)
    return MemoResult(text=text, source="template", faithfulness=report, sources_block=sources_block, llm_error=llm_error)
