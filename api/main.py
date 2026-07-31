"""FastAPI layer over the agrifood package - the same ETL/analytics/agent code
the Streamlit dashboard uses, exposed as JSON for a custom React frontend.

Run with: uvicorn api.main:app --reload --port 8000
(from the project root, with the venv active - api/ and src/ are siblings.)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agrifood.agent.memo_generator import generate_memo
from agrifood.analytics.anomalies import detect_anomalies
from agrifood.analytics.breakpoints import detect_breakpoints
from agrifood.analytics.forecasting.forecast_service import get_forecast as get_forecast_report
from agrifood.analytics.scenarios import apply_shock
from agrifood.config import PROCESSED_DIR, get_settings
from agrifood.features.growth import add_yoy_growth, compute_cagr_table
from agrifood.features.trade_balance import compute_trade_balance

app = FastAPI(title="Agri-food intelligence API")
# Local dev origins are always allowed; production frontend origin(s) come from
# an env var (comma-separated) so deploying to a new domain never needs a code
# change - just an env var update on the host.
_extra_origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", *_extra_origins],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Loaded once at process startup - a plain module-level cache (this is a
# long-lived uvicorn worker, unlike Streamlit's per-session reruns), so this
# module deliberately does NOT depend on agrifood.app.state's st.cache_data
# wrappers, keeping the API layer free of a Streamlit import entirely.
SETTINGS = get_settings()
_panel_path = PROCESSED_DIR / "panel.parquet"
PANEL = pd.read_parquet(_panel_path) if _panel_path.exists() else pd.DataFrame()
TRADE_BALANCE = compute_trade_balance(PANEL) if not PANEL.empty else PANEL


def _slice(domain: str, area: str, item: str, element: str):
    p = PANEL
    return p[(p["domain"] == domain) & (p["area_key"] == area) & (p["item_key"] == item) & (p["element_key"] == element)]


@app.get("/api/meta")
def get_meta():
    return {
        # Derived from the actual panel, not the config's clipping bound -
        # settings.yaml's years.end is an upper limit the ETL clips to per
        # domain (some domains lag behind others, e.g. emissions), so the
        # header should show what the data actually covers, not the cap.
        "year_start": int(PANEL["year"].min()) if not PANEL.empty else SETTINGS.year_start,
        "year_end": int(PANEL["year"].max()) if not PANEL.empty else SETTINGS.year_end,
        "shock_pct_min": SETTINGS.scenarios.get("shock_pct_min", -50),
        "shock_pct_max": SETTINGS.scenarios.get("shock_pct_max", 20),
        "countries": [
            {"key": c.key, "name_en": c.name_en, "name_fr": c.name_fr} for c in SETTINGS.countries
        ],
        "products": [
            {"key": p.key, "name_en": p.name_en, "name_fr": p.name_fr} for p in SETTINGS.products
        ],
        "indicators": [
            {
                "domain_key": dkey, "element_key": ekey,
                "domain_label_en": dspec.label_en, "domain_label_fr": dspec.label_fr,
                "element_label_en": espec.label_en, "element_label_fr": espec.label_fr,
            }
            for dkey, dspec in SETTINGS.domains.items()
            for ekey, espec in dspec.elements.items()
        ],
    }


@app.get("/api/series")
def get_series(domain: str, area: str, item: str, element: str):
    sub = _slice(domain, area, item, element).dropna(subset=["value"]).sort_values("year")
    if sub.empty:
        return {"empty": True}

    unit = sub["unit"].iloc[0]
    grown = add_yoy_growth(sub)
    cagr_table = compute_cagr_table(sub)
    latest = grown.iloc[-1]
    cagr_pct = float(cagr_table["cagr_pct"].iloc[0]) if not cagr_table.empty and cagr_table["cagr_pct"].iloc[0] is not None else None

    cfg = SETTINGS.anomalies
    flagged = detect_anomalies(sub, cfg.get("z_threshold", 2.0), cfg.get("iqr_multiplier", 1.5), cfg.get("rolling_window", 5))
    anomalies = flagged[flagged["is_anomaly"]]
    breaks = detect_breakpoints(sub, cfg.get("changepoint_penalty", 2), cfg.get("max_breakpoints", 2))

    forecast = get_forecast_report(domain, area, item, element)

    # Surfaced regardless of which indicator is currently selected, so the
    # Overview tab's KPI row can give a holistic picture of the chosen
    # product - not just whichever single domain/element is on screen.
    price_sub = _slice("prices", area, item, "producer_price_usd").dropna(subset=["value"]).sort_values("year")
    producer_price = (
        {"value": float(price_sub["value"].iloc[-1]), "year": int(price_sub["year"].iloc[-1])}
        if not price_sub.empty else None
    )

    return {
        "empty": False,
        "unit": unit,
        "years": sub["year"].tolist(),
        "values": sub["value"].tolist(),
        "latest_year": int(latest["year"]),
        "latest_value": float(latest["value"]),
        "yoy_growth_pct": None if grown["yoy_growth_pct"].isna().iloc[-1] else float(latest["yoy_growth_pct"]),
        "cagr_pct": cagr_pct,
        "anomalies": [
            {"year": int(r.year), "value": float(r.value), "z_score": None if r.z_score != r.z_score else float(r.z_score)}
            for r in anomalies.itertuples()
        ],
        "breaks": breaks.to_dict("records"),
        "forecast": forecast,
        "producer_price": producer_price,
    }


@app.get("/api/trade-balance")
def get_trade_balance(area: str, item: str):
    if TRADE_BALANCE.empty:
        return {"empty": True}
    sub = TRADE_BALANCE[(TRADE_BALANCE["area_key"] == area) & (TRADE_BALANCE["item_key"] == item)].sort_values("year")
    if sub.empty:
        return {"empty": True}
    records = sub.replace({float("nan"): None}).to_dict("records")
    return {"empty": False, "records": records}


@app.get("/api/compare")
def get_compare(domain: str, item: str, element: str, areas: str, year: int | None = None):
    area_keys = areas.split(",")
    sub_all = PANEL[
        (PANEL["domain"] == domain) & (PANEL["item_key"] == item) & (PANEL["element_key"] == element)
        & (PANEL["area_key"].isin(area_keys))
    ].dropna(subset=["value"])
    if sub_all.empty:
        return {"empty": True}

    unit = sub_all["unit"].iloc[0]
    target_year = year if year is not None else int(sub_all["year"].max())
    latest_slice = sub_all[sub_all["year"] == target_year]
    if latest_slice.empty:
        return {"empty": True}

    grown = add_yoy_growth(sub_all)
    grown_slice = grown[grown["year"] == target_year].set_index("area_key")
    ranking = [
        {
            "area_key": r.area_key, "value": float(r.value),
            "yoy_pct": (
                None if r.area_key not in grown_slice.index or pd.isna(grown_slice.loc[r.area_key, "yoy_growth_pct"])
                else float(grown_slice.loc[r.area_key, "yoy_growth_pct"])
            ),
        }
        for r in latest_slice.itertuples()
    ]
    series_by_area = {}
    for k in area_keys:
        s = sub_all[sub_all["area_key"] == k].sort_values("year")
        if not s.empty:
            series_by_area[k] = {"years": s["year"].tolist(), "values": s["value"].tolist()}

    return {"empty": False, "unit": unit, "latest_year": target_year, "ranking": ranking, "series_by_area": series_by_area}


@app.get("/api/dashboard")
def get_dashboard(domain: str, element: str, countries: str, products: str, year_start: int, year_end: int):
    """Aggregate view for the BI-style dashboard: sums across every selected
    (country, product) combo. KPIs and the product/country breakdowns use the
    latest year with data inside [year_start, year_end] (a snapshot), while
    by_year sums the full range (a trend) - mirroring how a real BI tool
    shows "latest period" cards alongside a full-range trend chart, since
    summing a stock-like measure (e.g. tonnes of production) across YEARS
    would not be a meaningful "total".
    """
    country_keys = countries.split(",") if countries else []
    product_keys = products.split(",") if products else []
    sub = PANEL[
        (PANEL["domain"] == domain) & (PANEL["element_key"] == element)
        & (PANEL["area_key"].isin(country_keys)) & (PANEL["item_key"].isin(product_keys))
        & (PANEL["year"] >= year_start) & (PANEL["year"] <= year_end)
    ].dropna(subset=["value"])
    if sub.empty:
        return {"empty": True}

    unit = sub["unit"].iloc[0]
    latest_year = int(sub["year"].max())
    latest = sub[sub["year"] == latest_year]
    prior = sub[sub["year"] == latest_year - 1]

    total_value = float(latest["value"].sum())
    prior_total = float(prior["value"].sum()) if not prior.empty else None
    yoy_pct = ((total_value - prior_total) / prior_total * 100) if prior_total else None

    by_product = (
        latest.groupby("item_key")["value"].sum().sort_values(ascending=False)
        .reset_index().rename(columns={"item_key": "key", "value": "value"})
    )
    by_country = (
        latest.groupby("area_key")["value"].sum().sort_values(ascending=False)
        .reset_index().rename(columns={"area_key": "key", "value": "value"})
    )
    by_year_product = sub.groupby(["year", "item_key"])["value"].sum().reset_index()
    by_year = []
    for year, g in by_year_product.groupby("year"):
        by_year.append({
            "year": int(year),
            "total": float(g["value"].sum()),
            "by_product": dict(zip(g["item_key"], g["value"].astype(float))),
        })
    by_year.sort(key=lambda r: r["year"])

    return {
        "empty": False,
        "unit": unit,
        "latest_year": latest_year,
        "total_value": total_value,
        "yoy_pct": yoy_pct,
        "n_countries": int(latest["area_key"].nunique()),
        "n_products": int(latest["item_key"].nunique()),
        "by_product": [{"key": r.key, "value": float(r.value)} for r in by_product.itertuples()],
        "by_country": [{"key": r.key, "value": float(r.value)} for r in by_country.itertuples()],
        "by_year": by_year,
    }


class ScenarioRequest(BaseModel):
    area: str
    item: str
    year: int
    shock_pct: float


@app.post("/api/scenario")
def post_scenario(req: ScenarioRequest):
    if TRADE_BALANCE.empty:
        raise HTTPException(404, "No trade-balance data loaded")
    try:
        result = apply_shock(TRADE_BALANCE, req.area, req.item, req.year, req.shock_pct)
    except ValueError as exc:
        raise HTTPException(404, str(exc))
    return result.__dict__


@app.get("/api/scenario/sweep")
def get_scenario_sweep(area: str, item: str, year: int):
    """The full shock-response curve for one (area, item, year): how production
    and self-sufficiency would respond across the entire allowed shock range,
    not just the single currently-selected point - reuses `apply_shock` as-is
    (a pure, cheap, single-year recompute), just called in a loop.
    """
    if TRADE_BALANCE.empty:
        raise HTTPException(404, "No trade-balance data loaded")

    lo = int(SETTINGS.scenarios.get("shock_pct_min", -50))
    hi = int(SETTINGS.scenarios.get("shock_pct_max", 20))
    step = 5
    shock_pcts = list(range(lo, hi + 1, step))
    if shock_pcts[-1] != hi:
        shock_pcts.append(hi)

    results = []
    for pct in shock_pcts:
        try:
            results.append(apply_shock(TRADE_BALANCE, area, item, year, pct))
        except ValueError:
            continue
    if not results:
        raise HTTPException(404, f"No trade-balance data for area={area!r} item={item!r} year={year!r}")

    return {
        "empty": False,
        "shock_pcts": [r.shock_pct for r in results],
        "production": [r.shocked_production for r in results],
        "ssr": [r.shocked_ssr for r in results],
        "idr": [r.shocked_idr for r in results],
        "baseline_production": results[0].baseline_production,
        "baseline_ssr": results[0].baseline_ssr,
        "baseline_idr": results[0].baseline_idr,
    }


@app.get("/api/risk-watchlist")
def get_risk_watchlist(year: int | None = None):
    """Every (country, product) pair in scope, ranked worst-first by
    self-sufficiency ratio - the entry point for the Scenario tab's watchlist.
    """
    if TRADE_BALANCE.empty:
        return {"empty": True}
    target_year = year if year is not None else int(TRADE_BALANCE["year"].max())
    sub = TRADE_BALANCE[TRADE_BALANCE["year"] == target_year]
    if sub.empty:
        return {"empty": True}
    sub = sub.sort_values("self_sufficiency_ratio", na_position="last")
    rows = [
        {
            "area_key": r.area_key, "item_key": r.item_key,
            "production": None if pd.isna(r.production) else float(r.production),
            "ssr": None if pd.isna(r.self_sufficiency_ratio) else float(r.self_sufficiency_ratio),
            "idr": None if pd.isna(r.import_dependency_ratio) else float(r.import_dependency_ratio),
        }
        for r in sub.itertuples()
    ]
    return {"empty": False, "year": target_year, "rows": rows}


@app.get("/api/data-explorer")
def get_data_explorer(domain: str, element: str, countries: str, products: str):
    """One row per (country, product) in the given scope - production trend,
    YoY, and self-sufficiency, for the Data Explorer table.
    """
    country_keys = countries.split(",") if countries else []
    product_keys = products.split(",") if products else []
    sub_all = PANEL[
        (PANEL["domain"] == domain) & (PANEL["element_key"] == element)
        & (PANEL["area_key"].isin(country_keys)) & (PANEL["item_key"].isin(product_keys))
    ].dropna(subset=["value"])
    if sub_all.empty:
        return {"empty": True}

    unit = sub_all["unit"].iloc[0]
    grown = add_yoy_growth(sub_all)
    latest_year = int(sub_all["year"].max())

    ssr_by_pair: dict[tuple[str, str], float | None] = {}
    if not TRADE_BALANCE.empty:
        tb_latest = TRADE_BALANCE[TRADE_BALANCE["year"] == latest_year]
        for r in tb_latest.itertuples():
            ssr_by_pair[(r.area_key, r.item_key)] = None if pd.isna(r.self_sufficiency_ratio) else float(r.self_sufficiency_ratio)

    rows = []
    for (area, item), g in sub_all.groupby(["area_key", "item_key"]):
        g = g.sort_values("year")
        latest_row = g[g["year"] == latest_year]
        if latest_row.empty:
            continue
        grown_g = grown[(grown["area_key"] == area) & (grown["item_key"] == item) & (grown["year"] == latest_year)]
        yoy = None
        if not grown_g.empty and not pd.isna(grown_g["yoy_growth_pct"].iloc[0]):
            yoy = float(grown_g["yoy_growth_pct"].iloc[0])
        rows.append({
            "area_key": area, "item_key": item,
            "latest_value": float(latest_row["value"].iloc[0]),
            "yoy_pct": yoy,
            "ssr": ssr_by_pair.get((area, item)),
            "trend": g["value"].tolist(),
        })

    return {"empty": False, "unit": unit, "latest_year": latest_year, "rows": rows}


class BriefingRequest(BaseModel):
    domain: str
    area: str
    item: str
    element: str
    shock_pct: float | None = None
    shock_year: int | None = None


@app.post("/api/briefing")
def post_briefing(req: BriefingRequest):
    result = generate_memo(
        PANEL, req.domain, req.area, req.item, req.element,
        shock_pct=req.shock_pct, shock_year=req.shock_year,
    )
    return {
        "text": result.text, "source": result.source,
        "fidelity_score": result.faithfulness.fidelity_score,
        "untraceable": result.faithfulness.untraceable,
        "llm_error": result.llm_error,
    }
