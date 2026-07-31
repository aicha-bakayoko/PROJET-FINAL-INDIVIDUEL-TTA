import type {
  BriefingResponse,
  CompareResponse,
  DashboardResponse,
  DataExplorerResponse,
  Meta,
  RiskWatchlistResponse,
  ScenarioResult,
  ScenarioSweepResponse,
  SeriesResponse,
  TradeBalanceResponse,
} from "./types";

// Trailing slash stripped defensively - a base URL with one (an easy copy-paste
// mistake in a host's env var settings) would otherwise double up against the
// leading slash on every path below, producing a literal "//api/..." that
// most routers (including FastAPI's) 404 on rather than normalizing.
const API_BASE = (process.env.NEXT_PUBLIC_API_BASE ?? "http://127.0.0.1:8000").replace(/\/+$/, "");

async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json() as Promise<T>;
}

async function postJSON<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json() as Promise<T>;
}

export const api = {
  meta: () => getJSON<Meta>("/api/meta"),

  series: (domain: string, area: string, item: string, element: string) =>
    getJSON<SeriesResponse>(
      `/api/series?domain=${domain}&area=${area}&item=${item}&element=${element}`,
    ),

  tradeBalance: (area: string, item: string) =>
    getJSON<TradeBalanceResponse>(`/api/trade-balance?area=${area}&item=${item}`),

  dashboard: (domain: string, element: string, countries: string[], products: string[], yearStart: number, yearEnd: number) =>
    getJSON<DashboardResponse>(
      `/api/dashboard?domain=${domain}&element=${element}&countries=${countries.join(",")}&products=${products.join(",")}&year_start=${yearStart}&year_end=${yearEnd}`,
    ),

  compare: (domain: string, item: string, element: string, areas: string[], year?: number) =>
    getJSON<CompareResponse>(
      `/api/compare?domain=${domain}&item=${item}&element=${element}&areas=${areas.join(",")}${year != null ? `&year=${year}` : ""}`,
    ),

  scenario: (area: string, item: string, year: number, shockPct: number) =>
    postJSON<ScenarioResult>("/api/scenario", { area, item, year, shock_pct: shockPct }),

  scenarioSweep: (area: string, item: string, year: number) =>
    getJSON<ScenarioSweepResponse>(`/api/scenario/sweep?area=${area}&item=${item}&year=${year}`),

  riskWatchlist: (year?: number) =>
    getJSON<RiskWatchlistResponse>(`/api/risk-watchlist${year != null ? `?year=${year}` : ""}`),

  dataExplorer: (domain: string, element: string, countries: string[], products: string[]) =>
    getJSON<DataExplorerResponse>(
      `/api/data-explorer?domain=${domain}&element=${element}&countries=${countries.join(",")}&products=${products.join(",")}`,
    ),

  briefing: (
    domain: string,
    area: string,
    item: string,
    element: string,
    shockPct?: number,
    shockYear?: number,
  ) =>
    postJSON<BriefingResponse>("/api/briefing", {
      domain,
      area,
      item,
      element,
      shock_pct: shockPct ?? null,
      shock_year: shockYear ?? null,
    }),
};
