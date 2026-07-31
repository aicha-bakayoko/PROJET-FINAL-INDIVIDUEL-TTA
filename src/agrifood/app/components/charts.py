"""Plotly chart builders using the project's validated categorical/sequential palette.

Design choices (see the dataviz skill this was built against):
- One axis per chart - never dual-axis. Production/imports/exports (tonnes)
  and SSR/IDR (%) are always two separate charts, never overlaid on twin axes.
- A single series never needs a legend; a ranked bar comparison encodes
  country identity through the axis labels, not through 8+ distinct hues.
- Forecast bands and anomaly/breakpoint markers use one fixed color per role
  (not re-picked per chart), so "projection", "anomaly", and "break" always
  look the same across the whole app.
- Typography and ink match the app's Inter/near-black theme (.streamlit/config.toml)
  so charts read as part of the same product, not an embedded third-party widget.
"""
from __future__ import annotations

import plotly.graph_objects as go

CATEGORICAL = ["#2a78d6", "#1baf7a", "#eda100", "#008300", "#4a3aa7", "#e34948", "#e87ba4", "#eb6834"]
SEQUENTIAL_BLUE = "#2a78d6"
SEQUENTIAL_BLUE_BAND = "rgba(42, 120, 214, 0.14)"
STATUS_CRITICAL = "#d03b3b"
STATUS_WARNING = "#eda100"
INK = "#18181b"
MUTED = "#8b8a85"
GRIDLINE = "#ececE7"
FONT_FAMILY = "Inter, -apple-system, 'Segoe UI', sans-serif"

_TITLE_STYLE = dict(font=dict(color=INK, size=16, family=FONT_FAMILY), x=0, xanchor="left", pad=dict(b=18))

_BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=MUTED, size=13, family=FONT_FAMILY),
    margin=dict(l=8, r=8, t=56, b=8),
    hovermode="x unified",
    hoverlabel=dict(bgcolor="white", bordercolor=GRIDLINE, font=dict(family=FONT_FAMILY, color=INK, size=12)),
    legend=dict(orientation="h", y=-0.16, yanchor="top", font=dict(size=12), bgcolor="rgba(0,0,0,0)"),
)


def _titled(title: str) -> dict:
    return dict(text=f"<b>{title}</b>", **_TITLE_STYLE)


def _style_axes(fig: go.Figure) -> None:
    fig.update_xaxes(showgrid=False, zeroline=False, showline=True, linecolor=GRIDLINE, ticks="outside",
                      tickcolor=GRIDLINE, tickfont=dict(size=11.5))
    fig.update_yaxes(showgrid=True, gridcolor=GRIDLINE, zeroline=False, showline=False, tickfont=dict(size=11.5))


def time_series_forecast_chart(
    hist_years: list[int], hist_values: list[float], unit: str, title: str,
    forecast: dict | None = None, anomaly_years: list[int] | None = None,
    anomaly_values: list[float] | None = None, break_years: list[int] | None = None,
) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist_years, y=hist_values, mode="lines+markers", name="Historical",
        line=dict(color=SEQUENTIAL_BLUE, width=2.75, shape="spline", smoothing=0.3),
        marker=dict(size=6, color="white", line=dict(color=SEQUENTIAL_BLUE, width=2)),
        hovertemplate=f"%{{x}}: <b>%{{y:,.0f}}</b> {unit}<extra></extra>",
    ))

    if forecast:
        fc_years, fc_point = forecast["years"], forecast["point"]
        fc_lower, fc_upper = forecast["lower"], forecast["upper"]
        bridge_years = [hist_years[-1], *fc_years] if hist_years else fc_years
        bridge_point = [hist_values[-1], *fc_point] if hist_values else fc_point
        fig.add_trace(go.Scatter(
            x=bridge_years, y=bridge_point, mode="lines", name=f"Forecast ({forecast['model_name']})",
            line=dict(color=SEQUENTIAL_BLUE, width=2.25, dash="dash"),
            hovertemplate=f"%{{x}}: <b>%{{y:,.0f}}</b> {unit} (projected)<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=[*fc_years, *fc_years[::-1]], y=[*fc_upper, *fc_lower[::-1]],
            mode="none", fill="toself", fillcolor=SEQUENTIAL_BLUE_BAND,
            name="Prediction interval", hoverinfo="skip",
        ))

    if anomaly_years:
        fig.add_trace(go.Scatter(
            x=anomaly_years, y=anomaly_values, mode="markers", name="Anomaly",
            marker=dict(color=STATUS_CRITICAL, size=13, symbol="circle-open", line=dict(width=2.5)),
            hovertemplate=f"%{{x}}: anomaly, <b>%{{y:,.0f}}</b> {unit}<extra></extra>",
        ))

    for by in (break_years or []):
        fig.add_vline(x=by, line=dict(color=MUTED, width=1, dash="dot"))

    fig.update_layout(title=_titled(title), yaxis_title=unit, **_BASE_LAYOUT)
    _style_axes(fig)
    return fig


def ranked_comparison_chart(ranking: list[dict], unit: str, title: str) -> go.Figure:
    """Single-hue bar chart: identity is carried by the axis label, not by color."""
    ranking_sorted = sorted(ranking, key=lambda r: r["value"], reverse=True)
    fig = go.Figure(go.Bar(
        x=[r["value"] for r in ranking_sorted],
        y=[r["country"] for r in ranking_sorted],
        orientation="h", marker=dict(color=SEQUENTIAL_BLUE, cornerradius=4),
        hovertemplate=f"%{{y}}: <b>%{{x:,.0f}}</b> {unit}<extra></extra>",
    ))
    fig.update_layout(title=_titled(title), xaxis_title=unit, yaxis=dict(autorange="reversed"), showlegend=False, **_BASE_LAYOUT)
    _style_axes(fig)
    return fig


def multi_country_trend_chart(series_by_country: dict[str, dict], unit: str, title: str) -> go.Figure:
    """Up to len(CATEGORICAL) countries as distinct, fixed-order hues; caller enforces the cap."""
    fig = go.Figure()
    for i, (country, s) in enumerate(series_by_country.items()):
        color = CATEGORICAL[i % len(CATEGORICAL)]
        fig.add_trace(go.Scatter(
            x=s["years"], y=s["values"], mode="lines", name=country,
            line=dict(color=color, width=2.5, shape="spline", smoothing=0.3),
            hovertemplate=f"{country}: <b>%{{y:,.0f}}</b> {unit}<extra></extra>",
        ))
    fig.update_layout(title=_titled(title), yaxis_title=unit, **_BASE_LAYOUT)
    _style_axes(fig)
    return fig


def trade_components_chart(years: list[int], production: list[float], imports: list[float],
                            exports: list[float], unit: str, title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=production, name="Production", marker=dict(color=CATEGORICAL[0], cornerradius=2),
                          hovertemplate=f"Production %{{x}}: <b>%{{y:,.0f}}</b> {unit}<extra></extra>"))
    fig.add_trace(go.Bar(x=years, y=imports, name="Imports", marker=dict(color=CATEGORICAL[1], cornerradius=2),
                          hovertemplate=f"Imports %{{x}}: <b>%{{y:,.0f}}</b> {unit}<extra></extra>"))
    fig.add_trace(go.Bar(x=years, y=exports, name="Exports", marker=dict(color=CATEGORICAL[7], cornerradius=2),
                          hovertemplate=f"Exports %{{x}}: <b>%{{y:,.0f}}</b> {unit}<extra></extra>"))
    fig.update_layout(title=_titled(title), yaxis_title=unit, barmode="group", bargap=0.25, bargroupgap=0.08, **_BASE_LAYOUT)
    _style_axes(fig)
    return fig


def ratio_chart(years: list[int], ssr: list[float], idr: list[float], title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=ssr, mode="lines+markers", name="Self-sufficiency ratio",
                              line=dict(color=CATEGORICAL[0], width=2.5, shape="spline", smoothing=0.3),
                              marker=dict(size=5, color="white", line=dict(color=CATEGORICAL[0], width=2)),
                              hovertemplate="SSR %{x}: <b>%{y:,.1f}%</b><extra></extra>"))
    fig.add_trace(go.Scatter(x=years, y=idr, mode="lines+markers", name="Import dependency ratio",
                              line=dict(color=CATEGORICAL[7], width=2.5, shape="spline", smoothing=0.3),
                              marker=dict(size=5, color="white", line=dict(color=CATEGORICAL[7], width=2)),
                              hovertemplate="IDR %{x}: <b>%{y:,.1f}%</b><extra></extra>"))
    fig.add_hline(y=100, line=dict(color=MUTED, width=1, dash="dot"))
    fig.update_layout(title=_titled(title), yaxis_title="%", **_BASE_LAYOUT)
    _style_axes(fig)
    return fig


def scenario_bar_chart(baseline: float, shocked: float, unit: str, title: str) -> go.Figure:
    fig = go.Figure(go.Bar(
        x=["Baseline", "Shocked (hypothetical)"], y=[baseline, shocked],
        marker=dict(color=[SEQUENTIAL_BLUE, STATUS_WARNING], cornerradius=4),
        hovertemplate=f"%{{x}}: <b>%{{y:,.1f}}</b> {unit}<extra></extra>",
        width=0.55,
    ))
    fig.update_layout(title=_titled(title), yaxis_title=unit, showlegend=False, **_BASE_LAYOUT)
    _style_axes(fig)
    return fig
