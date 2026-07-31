"""Agricultural intelligence & food security dashboard.

Run with: streamlit run src/agrifood/app/streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from agrifood.agent.memo_generator import generate_memo
from agrifood.analytics.anomalies import detect_anomalies
from agrifood.analytics.breakpoints import detect_breakpoints
from agrifood.analytics.scenarios import apply_shock
from agrifood.app.components.charts import (
    multi_country_trend_chart, ranked_comparison_chart, ratio_chart,
    scenario_bar_chart, time_series_forecast_chart, trade_components_chart,
)
from agrifood.app.state import load_forecast_report, load_panel, load_settings
from agrifood.features.growth import add_yoy_growth, compute_cagr_table
from agrifood.features.trade_balance import compute_trade_balance

st.set_page_config(page_title="Agri-food intelligence", page_icon=":material/agriculture:", layout="wide")

UI_STRINGS = {
    "en": {
        "brand": "AgriFood Intelligence",
        "brand_caption": "African markets, FAOSTAT-sourced",
        "title": "Agricultural intelligence & food security",
        "subtitle": "African production, trade, prices & emissions - forecasts shown with uncertainty, never presented as certain.",
        "badge": "FAOSTAT · {start}–{end}",
        "language": "Language",
        "scope": "Scope",
        "indicator": "Indicator",
        "product": "Product",
        "country": "Country",
        "compare_section": "Compare",
        "compare_countries": "Countries to compare (up to 8)",
        "tab_overview": ":material/monitoring: Overview",
        "tab_compare": ":material/public: Compare countries",
        "tab_trade": ":material/swap_horiz: Production vs trade",
        "tab_scenario": ":material/tune: Scenario simulator",
        "tab_briefing": ":material/description: Briefing",
        "latest_value": "Latest value",
        "yoy_help": "Change vs. the prior year",
        "cagr": "CAGR, full period",
        "cagr_help": "Compound annual growth rate across the full observed history",
        "self_sufficiency": "Self-sufficiency ratio",
        "ssr_help": "Production / (production + imports − exports) × 100",
        "import_dependency": "Import dependency ratio",
        "idr_help": "Imports / (production + imports − exports) × 100",
        "no_data": "No data available for this selection.",
        "forecast_disclaimer": "Statistical projection, not a certain outcome - actual results may differ due to "
                                "weather, policy, market, or conflict shocks not captured in the model.",
        "generate_memo": "Generate briefing",
        "faithfulness": "Memo fidelity",
        "shock_pct": "Production shock (%)",
        "shock_year": "Shock year",
        "definitions": "Definitions",
        "definitions_text": (
            "- **Self-sufficiency ratio** = production / (production + imports - exports) x 100\n"
            "- **Import dependency ratio** = imports / (production + imports - exports) x 100\n"
            "- **Net trade** = imports - exports (positive means net importer)\n"
            "- Producer prices are FAO's own USD conversion, not independently FX/inflation-adjusted.\n"
            "- Full unit/definition notes: `docs/data_dictionary.md`."
        ),
        "include_shock": "Include the scenario below in the briefing",
        "scenario_disclaimer_prefix": "Scenario",
        "footer": "Data: FAO. FAOSTAT. Licensed CC BY-4.0. For analysis and education - verify units and "
                  "definitions before any real decision.",
    },
    "fr": {
        "brand": "AgriFood Intelligence",
        "brand_caption": "Marches africains, donnees FAOSTAT",
        "title": "Intelligence agricole et securite alimentaire",
        "subtitle": "Production, commerce, prix et emissions en Afrique - previsions avec incertitude, jamais presentees comme certaines.",
        "badge": "FAOSTAT · {start}–{end}",
        "language": "Langue",
        "scope": "Perimetre",
        "indicator": "Indicateur",
        "product": "Produit",
        "country": "Pays",
        "compare_section": "Comparer",
        "compare_countries": "Pays a comparer (8 max)",
        "tab_overview": ":material/monitoring: Vue d'ensemble",
        "tab_compare": ":material/public: Comparaison des pays",
        "tab_trade": ":material/swap_horiz: Production vs commerce",
        "tab_scenario": ":material/tune: Simulateur de choc",
        "tab_briefing": ":material/description: Memo",
        "latest_value": "Derniere valeur",
        "yoy_help": "Variation par rapport a l'annee precedente",
        "cagr": "TCAC, periode complete",
        "cagr_help": "Taux de croissance annuel compose sur toute la periode observee",
        "self_sufficiency": "Taux d'autosuffisance",
        "ssr_help": "Production / (production + importations − exportations) × 100",
        "import_dependency": "Taux de dependance aux importations",
        "idr_help": "Importations / (production + importations − exportations) × 100",
        "no_data": "Aucune donnee disponible pour cette selection.",
        "forecast_disclaimer": "Projection statistique, pas un resultat certain - les resultats reels peuvent "
                                "differer en raison de la meteo, des politiques, du marche ou de conflits.",
        "generate_memo": "Generer le memo",
        "faithfulness": "Fidelite du memo",
        "shock_pct": "Choc de production (%)",
        "shock_year": "Annee du choc",
        "definitions": "Definitions",
        "definitions_text": (
            "- **Taux d'autosuffisance** = production / (production + importations - exportations) x 100\n"
            "- **Taux de dependance aux importations** = importations / (production + importations - exportations) x 100\n"
            "- **Solde commercial net** = importations - exportations (positif = importateur net)\n"
            "- Les prix producteurs sont la conversion USD propre a la FAO, non ajustee independamment du change/inflation.\n"
            "- Notes completes: `docs/data_dictionary.md`."
        ),
        "include_shock": "Inclure le scenario ci-dessous dans le memo",
        "scenario_disclaimer_prefix": "Scenario",
        "footer": "Donnees : FAO. FAOSTAT. Sous licence CC BY-4.0. A des fins d'analyse et d'education - verifiez "
                  "les unites et definitions avant toute decision reelle.",
    },
}

settings = load_settings()
panel = load_panel()

if panel.empty:
    st.error("No processed data found. Run `python scripts/build_dataset.py` first.", icon=":material/error:")
    st.stop()

with st.sidebar:
    st.markdown(f"##### :material/agriculture: {UI_STRINGS['en']['brand']}")
    lang_label = st.segmented_control(UI_STRINGS["en"]["language"], ["English", "Français"],
                                       default="English", label_visibility="collapsed")
    lang = "fr" if lang_label == "Français" else "en"
    T = UI_STRINGS[lang]
    st.caption(T["brand_caption"])

    st.markdown(f"**{T['scope']}**")
    indicator_options = [
        (dkey, ekey, f"{dspec.label(lang)} — {espec.label(lang)}")
        for dkey, dspec in settings.domains.items()
        for ekey, espec in dspec.elements.items()
    ]
    labels = [label for _, _, label in indicator_options]
    default_idx = next((i for i, (d, e, _) in enumerate(indicator_options) if d == "production" and e == "production"), 0)
    indicator_label = st.selectbox(T["indicator"], labels, index=default_idx)
    domain_key, element_key = next((d, e) for d, e, label in indicator_options if label == indicator_label)

    product_key = st.selectbox(T["product"], settings.product_keys(), format_func=lambda k: settings.product(k).name(lang))
    country_key = st.selectbox(T["country"], settings.country_keys(), format_func=lambda k: settings.country(k).name(lang))

    st.markdown(f"**{T['compare_section']}**")
    compare_keys = st.multiselect(
        T["compare_countries"], settings.country_keys(),
        default=settings.country_keys()[:5],
        format_func=lambda k: settings.country(k).name(lang),
        max_selections=8, label_visibility="collapsed",
    )

header_left, header_right = st.columns([4, 1.3], vertical_alignment="bottom")
with header_left:
    st.title(T["title"])
    st.caption(T["subtitle"])
with header_right:
    st.badge(T["badge"].format(start=settings.year_start, end=settings.year_end), icon=":material/database:", color="blue")

tab_overview, tab_compare, tab_trade, tab_scenario, tab_briefing = st.tabs(
    [T["tab_overview"], T["tab_compare"], T["tab_trade"], T["tab_scenario"], T["tab_briefing"]]
)


def _slice(domain: str, area: str, item: str, element: str) -> pd.DataFrame:
    p = panel
    return p[(p["domain"] == domain) & (p["area_key"] == area) & (p["item_key"] == item) & (p["element_key"] == element)]


with tab_overview:
    sub = _slice(domain_key, country_key, product_key, element_key).dropna(subset=["value"]).sort_values("year")
    if sub.empty:
        st.info(T["no_data"], icon=":material/search_off:")
    else:
        unit = sub["unit"].iloc[0]
        grown = add_yoy_growth(sub)
        cagr_table = compute_cagr_table(sub)
        latest = grown.iloc[-1]
        cagr_pct = cagr_table["cagr_pct"].iloc[0] if not cagr_table.empty else None

        tb_all = compute_trade_balance(panel)
        tb_row = tb_all[(tb_all["area_key"] == country_key) & (tb_all["item_key"] == product_key)].sort_values("year")
        ssr_hist = tb_row[["year", "self_sufficiency_ratio"]].dropna()
        idr_hist = tb_row[["year", "import_dependency_ratio"]].dropna()
        ssr_latest = float(ssr_hist["self_sufficiency_ratio"].iloc[-1]) if not ssr_hist.empty else None
        idr_latest = float(idr_hist["import_dependency_ratio"].iloc[-1]) if not idr_hist.empty else None

        recent = grown.tail(8)
        yoy = latest.get("yoy_growth_pct")

        with st.container(horizontal=True):
            st.metric(
                f":material/inventory_2: {T['latest_value']}", f"{latest['value']:,.0f} {unit}",
                delta=f"{yoy:+.1f}%" if pd.notna(yoy) else None, delta_description=T["yoy_help"],
                chart_data=recent["value"].tolist(), chart_type="area", border=True,
            )
            st.metric(
                f":material/trending_up: {T['cagr']}", f"{cagr_pct:,.1f}%" if cagr_pct is not None else "n/a",
                help=T["cagr_help"], border=True,
            )
            st.metric(
                f":material/shield: {T['self_sufficiency']}", f"{ssr_latest:,.1f}%" if ssr_latest is not None else "n/a",
                help=T["ssr_help"], chart_data=ssr_hist["self_sufficiency_ratio"].tail(8).tolist() if not ssr_hist.empty else None,
                chart_type="line", border=True,
            )
            st.metric(
                f":material/local_shipping: {T['import_dependency']}", f"{idr_latest:,.1f}%" if idr_latest is not None else "n/a",
                help=T["idr_help"], chart_data=idr_hist["import_dependency_ratio"].tail(8).tolist() if not idr_hist.empty else None,
                chart_type="line", border=True,
            )

        cfg = settings.anomalies
        flagged = detect_anomalies(sub, cfg.get("z_threshold", 2.0), cfg.get("iqr_multiplier", 1.5), cfg.get("rolling_window", 5))
        anomalies = flagged[flagged["is_anomaly"]]
        breaks = detect_breakpoints(sub, cfg.get("changepoint_penalty", 2), cfg.get("max_breakpoints", 2))

        forecast_reports = load_forecast_report()
        fc_sub = pd.DataFrame()
        if not forecast_reports.empty:
            fc_sub = forecast_reports[
                (forecast_reports["domain"] == domain_key) & (forecast_reports["area_key"] == country_key)
                & (forecast_reports["item_key"] == product_key) & (forecast_reports["element_key"] == element_key)
            ].sort_values("year")
        forecast = None
        if not fc_sub.empty:
            forecast = {
                "years": fc_sub["year"].tolist(), "point": fc_sub["point"].tolist(),
                "lower": fc_sub["lower"].tolist(), "upper": fc_sub["upper"].tolist(),
                "model_name": fc_sub["model_name"].iloc[0],
            }

        with st.container(border=True):
            fig = time_series_forecast_chart(
                sub["year"].tolist(), sub["value"].tolist(), unit,
                title=f"{settings.product(product_key).name(lang)} — {settings.country(country_key).name(lang)}",
                forecast=forecast,
                anomaly_years=anomalies["year"].tolist() if not anomalies.empty else None,
                anomaly_values=anomalies["value"].tolist() if not anomalies.empty else None,
                break_years=breaks["break_year"].tolist() if not breaks.empty else None,
            )
            st.plotly_chart(fig, width="stretch")
            if forecast:
                st.caption(f":material/info: {T['forecast_disclaimer']}")

        if not breaks.empty:
            with st.expander(f"{T['definitions']} — structural breaks", icon=":material/timeline:"):
                st.dataframe(breaks, hide_index=True)


with tab_compare:
    sub_all = panel[
        (panel["domain"] == domain_key) & (panel["item_key"] == product_key) & (panel["element_key"] == element_key)
        & (panel["area_key"].isin(compare_keys))
    ].dropna(subset=["value"])
    if sub_all.empty or not compare_keys:
        st.info(T["no_data"], icon=":material/search_off:")
    else:
        unit = sub_all["unit"].iloc[0]
        latest_year = int(sub_all["year"].max())
        latest_slice = sub_all[sub_all["year"] == latest_year]
        ranking = [
            {"area_key": r.area_key, "country": settings.country(r.area_key).name(lang), "value": float(r.value)}
            for r in latest_slice.itertuples()
        ]
        with st.container(border=True):
            fig = ranked_comparison_chart(ranking, unit, title=f"{settings.product(product_key).name(lang)} — {latest_year}")
            st.plotly_chart(fig, width="stretch")

        series_by_country = {}
        for k in compare_keys:
            s = sub_all[sub_all["area_key"] == k].sort_values("year")
            if not s.empty:
                series_by_country[settings.country(k).name(lang)] = {"years": s["year"].tolist(), "values": s["value"].tolist()}
        with st.container(border=True):
            fig2 = multi_country_trend_chart(series_by_country, unit, title=f"{settings.product(product_key).name(lang)} — trend")
            st.plotly_chart(fig2, width="stretch")


with tab_trade:
    tb_all = compute_trade_balance(panel)
    tb_row = tb_all[(tb_all["area_key"] == country_key) & (tb_all["item_key"] == product_key)].sort_values("year")
    if tb_row.empty:
        st.info(T["no_data"], icon=":material/search_off:")
    else:
        with st.container(border=True):
            fig = trade_components_chart(
                tb_row["year"].tolist(), tb_row["production"].tolist(), tb_row["imports"].tolist(), tb_row["exports"].tolist(),
                "t", title=f"{settings.product(product_key).name(lang)} — {settings.country(country_key).name(lang)}",
            )
            st.plotly_chart(fig, width="stretch")
        with st.container(border=True):
            fig2 = ratio_chart(
                tb_row["year"].tolist(), tb_row["self_sufficiency_ratio"].tolist(), tb_row["import_dependency_ratio"].tolist(),
                title="Self-sufficiency & import dependency",
            )
            st.plotly_chart(fig2, width="stretch")
        with st.expander(T["definitions"], icon=":material/info:"):
            st.markdown(T["definitions_text"])


with tab_scenario:
    tb_all = compute_trade_balance(panel)
    tb_row = tb_all[(tb_all["area_key"] == country_key) & (tb_all["item_key"] == product_key)].sort_values("year")
    shock_year = None
    shock_pct = None
    if tb_row.empty:
        st.info(T["no_data"], icon=":material/search_off:")
    else:
        years_available = tb_row["year"].tolist()
        with st.container(border=True):
            col1, col2 = st.columns(2)
            with col1:
                shock_year = st.select_slider(T["shock_year"], options=years_available, value=years_available[-1])
            with col2:
                shock_pct = st.slider(
                    T["shock_pct"], settings.scenarios.get("shock_pct_min", -50), settings.scenarios.get("shock_pct_max", 20), -20,
                )
        scenario_result = apply_shock(tb_all, country_key, product_key, shock_year, shock_pct)
        col_a, col_b = st.columns(2)
        with col_a:
            if scenario_result.baseline_production is not None:
                with st.container(border=True):
                    st.plotly_chart(
                        scenario_bar_chart(scenario_result.baseline_production, scenario_result.shocked_production, "t", "Production"),
                        width="stretch",
                    )
        with col_b:
            with st.container(border=True):
                if scenario_result.baseline_ssr is not None and scenario_result.shocked_ssr is not None:
                    st.plotly_chart(
                        scenario_bar_chart(scenario_result.baseline_ssr, scenario_result.shocked_ssr, "%", "Self-sufficiency ratio"),
                        width="stretch",
                    )
                elif scenario_result.baseline_ssr is not None:
                    st.caption(":material/info: Self-sufficiency ratio is undefined at this shock level "
                               "(apparent consumption would be zero or negative).")
        st.warning(f"{T['scenario_disclaimer_prefix']}: {scenario_result.disclaimer}", icon=":material/warning:")


with tab_briefing:
    include_shock = st.checkbox(T["include_shock"], value=False, disabled=shock_year is None)
    if st.button(T["generate_memo"], icon=":material/description:", type="primary"):
        with st.spinner("..."):
            use_shock = include_shock and shock_year is not None and shock_pct is not None
            kwargs = {"shock_pct": shock_pct, "shock_year": shock_year} if use_shock else {}
            memo_result = generate_memo(panel, domain_key, country_key, product_key, element_key, **kwargs)
        with st.container(border=True):
            st.markdown(memo_result.text)
        score = memo_result.faithfulness.fidelity_score
        if score >= 0.99:
            st.success(f"{T['faithfulness']}: {score * 100:.0f}% ({memo_result.source})", icon=":material/check_circle:")
        else:
            untraceable = ", ".join(memo_result.faithfulness.untraceable) or "none"
            st.warning(
                f"{T['faithfulness']}: {score * 100:.0f}% ({memo_result.source}) — untraceable figures: {untraceable}",
                icon=":material/warning:",
            )

st.caption(T["footer"])
