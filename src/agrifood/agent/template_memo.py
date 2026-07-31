"""Deterministic, credential-free memo generator.

Fills a fixed skeleton from a precomputed Calculator data pack - the hard
"works with zero API keys" requirement from the project brief - and doubles
as the golden 100%-faithful fixture for testing faithfulness.py, since every
number it prints comes directly from the same data pack the checker verifies
against.
"""
from __future__ import annotations

from agrifood.config import Settings


def _fmt(value, decimals: int = 1) -> str:
    if value is None:
        return "n/a"
    return f"{value:,.{decimals}f}"


def generate_template_memo(settings: Settings, area_key: str, item_key: str, sources_block: str,
                            data_pack: dict) -> str:
    country = settings.country(area_key).name_en
    product = settings.product(item_key).name_en

    growth = data_pack.get("growth_stats") or {}
    anomalies = data_pack.get("anomalies") or {}
    trade = data_pack.get("trade_balance") or {}
    forecast = data_pack.get("forecast")
    scenario = data_pack.get("scenario")

    lines = [f"# {product} briefing - {country}\n"]

    lines.append("## Key Figures")
    if growth:
        lines.append(f"- Latest ({growth['latest_year']}): {_fmt(growth['latest_value'])} {growth['unit']} {growth['citation']}")
        if growth.get("latest_yoy_growth_pct") is not None:
            lines.append(f"- Year-over-year growth: {_fmt(growth['latest_yoy_growth_pct'])}% {growth['citation']}")
        if growth.get("cagr_pct") is not None:
            lines.append(f"- Compound annual growth rate (full period): {_fmt(growth['cagr_pct'])}% {growth['citation']}")
    else:
        lines.append("- No data available for this series.")

    lines.append("\n## Anomalies & Structural Breaks")
    if anomalies.get("anomalies"):
        for a in anomalies["anomalies"]:
            lines.append(f"- {a['year']}: flagged anomaly (z-score {_fmt(a['z_score'], 2)}) {anomalies['citation']}")
    else:
        lines.append("- No statistically significant anomalies detected in this series.")
    if anomalies.get("breaks"):
        for b in anomalies["breaks"]:
            lines.append(
                f"- Structural break around {b['break_year']}: mean shifted from {_fmt(b['before_mean'])} to "
                f"{_fmt(b['after_mean'])} ({_fmt(b['pct_change'])}%) {anomalies['citation']}"
            )

    lines.append("\n## Production vs Trade")
    if trade:
        lines.append(
            f"- {trade['year']}: production {_fmt(trade['production'])}, imports {_fmt(trade['imports'])}, "
            f"exports {_fmt(trade['exports'])} (net trade {_fmt(trade['net_trade'])}) {trade['citation']}"
        )
        if trade.get("self_sufficiency_ratio") is not None:
            lines.append(
                f"- Self-sufficiency ratio: {_fmt(trade['self_sufficiency_ratio'])}%; "
                f"import dependency ratio: {_fmt(trade['import_dependency_ratio'])}% {trade['citation']}"
            )
    else:
        lines.append("- No production/trade comparison available for this product.")

    lines.append("\n## Forecast")
    if forecast:
        pts = ", ".join(f"{y}: {_fmt(p)}" for y, p in zip(forecast["years"], forecast["point"]))
        lines.append(
            f"- Model: {forecast['model_name']} (backtested MAPE "
            f"{_fmt(forecast['backtest_mape'], 1) if forecast['backtest_mape'] is not None else 'n/a'}%, "
            f"MAE {_fmt(forecast['backtest_mae'], 1)}, n={forecast['n_obs']})"
        )
        lines.append(f"- Projection: {pts} {forecast['citation']}")
        lines.append(f"- {forecast['disclaimer_text']}")
    else:
        lines.append("- No forecast available (insufficient history for this series).")

    if scenario:
        lines.append("\n## Scenario")
        lines.append(
            f"- Hypothetical {scenario['shock_pct']:+.0f}% production shock in {scenario['year']}: "
            f"production {_fmt(scenario['baseline_production'])} -> {_fmt(scenario['shocked_production'])}, "
            f"self-sufficiency ratio {_fmt(scenario['baseline_ssr'])}% -> {_fmt(scenario['shocked_ssr'])}%"
        )
        lines.append(f"- {scenario['disclaimer']}")

    lines.append("\n## Sources")
    lines.append(sources_block)

    return "\n".join(lines)
