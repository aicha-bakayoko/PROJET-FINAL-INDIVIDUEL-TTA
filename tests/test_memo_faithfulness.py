"""The template memo must be ~100% faithful to its own data pack (golden
fixture), and the faithfulness checker must catch a fabricated number."""
from __future__ import annotations

from agrifood.agent.calculator import Calculator, CitationLedger
from agrifood.agent.faithfulness import check_faithfulness, collect_known_values
from agrifood.agent.template_memo import generate_template_memo
from agrifood.config import get_settings


def _data_pack(panel):
    ledger = CitationLedger()
    calc = Calculator(panel, ledger=ledger)
    pack = {
        "growth_stats": calc.get_growth_stats("production", "nigeria", "maize", "production"),
        "anomalies": calc.get_anomalies("production", "nigeria", "maize", "production"),
        "trade_balance": calc.get_trade_balance("nigeria", "maize"),
        "forecast": None,  # not exercising the precomputed forecast_report.parquet here
    }
    return ledger, pack


def test_template_memo_is_fully_faithful(synthetic_panel):
    ledger, pack = _data_pack(synthetic_panel)
    known = collect_known_values(pack)
    text = generate_template_memo(get_settings(), "nigeria", "maize", ledger.as_text_block(), pack)
    report = check_faithfulness(text, known)
    assert report.fidelity_score >= 0.99, report.untraceable


def test_faithfulness_catches_a_fabricated_number(synthetic_panel):
    _, pack = _data_pack(synthetic_panel)
    known = collect_known_values(pack)
    fabricated_text = "Production will surge to 9,999,999 tonnes next year."
    report = check_faithfulness(fabricated_text, known)
    assert report.fidelity_score < 1.0
    assert any("9,999,999" in u for u in report.untraceable)
