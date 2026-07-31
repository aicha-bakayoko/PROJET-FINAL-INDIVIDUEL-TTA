export type Lang = "en" | "fr";

export interface Entity {
  key: string;
  name_en: string;
  name_fr: string;
}

export interface IndicatorOption {
  domain_key: string;
  element_key: string;
  domain_label_en: string;
  domain_label_fr: string;
  element_label_en: string;
  element_label_fr: string;
}

export interface Meta {
  year_start: number;
  year_end: number;
  shock_pct_min: number;
  shock_pct_max: number;
  countries: Entity[];
  products: Entity[];
  indicators: IndicatorOption[];
}

export interface Forecast {
  model_name: string;
  years: number[];
  point: number[];
  lower: number[];
  upper: number[];
  backtest_mape: number | null;
  backtest_mae: number;
  n_obs: number;
  disclaimer_text: string;
}

export interface Anomaly {
  year: number;
  value: number;
  z_score: number | null;
}

export interface Break {
  break_year: number;
  before_mean: number;
  after_mean: number;
  pct_change: number | null;
}

export interface ProducerPrice {
  value: number;
  year: number;
}

export interface SeriesResponse {
  empty: boolean;
  unit: string;
  years: number[];
  values: number[];
  latest_year: number;
  latest_value: number;
  yoy_growth_pct: number | null;
  cagr_pct: number | null;
  anomalies: Anomaly[];
  breaks: Break[];
  forecast: Forecast | null;
  producer_price: ProducerPrice | null;
}

export interface TradeBalanceRecord {
  area_key: string;
  item_key: string;
  year: number;
  production: number | null;
  imports: number;
  exports: number;
  imports_reported: boolean;
  exports_reported: boolean;
  net_trade: number;
  apparent_consumption: number | null;
  self_sufficiency_ratio: number | null;
  import_dependency_ratio: number | null;
  import_value_usd: number | null;
  export_value_usd: number | null;
}

export interface TradeBalanceResponse {
  empty: boolean;
  records: TradeBalanceRecord[];
}

export interface DashboardYearRow {
  year: number;
  total: number;
  by_product: Record<string, number>;
}

export interface DashboardResponse {
  empty: boolean;
  unit: string;
  latest_year: number;
  total_value: number;
  yoy_pct: number | null;
  n_countries: number;
  n_products: number;
  by_product: { key: string; value: number }[];
  by_country: { key: string; value: number }[];
  by_year: DashboardYearRow[];
}

export interface CompareResponse {
  empty: boolean;
  unit: string;
  latest_year: number;
  ranking: { area_key: string; value: number; yoy_pct: number | null }[];
  series_by_area: Record<string, { years: number[]; values: number[] }>;
}

export interface ScenarioSweepResponse {
  empty: boolean;
  shock_pcts: number[];
  production: (number | null)[];
  ssr: (number | null)[];
  idr: (number | null)[];
  baseline_production: number | null;
  baseline_ssr: number | null;
  baseline_idr: number | null;
}

export interface ScenarioResult {
  area_key: string;
  item_key: string;
  year: number;
  shock_pct: number;
  baseline_production: number | null;
  shocked_production: number | null;
  baseline_imports: number;
  baseline_exports: number;
  baseline_ssr: number | null;
  shocked_ssr: number | null;
  baseline_idr: number | null;
  shocked_idr: number | null;
  disclaimer: string;
}

export interface RiskWatchlistRow {
  area_key: string;
  item_key: string;
  production: number | null;
  ssr: number | null;
  idr: number | null;
}

export interface RiskWatchlistResponse {
  empty: boolean;
  year: number;
  rows: RiskWatchlistRow[];
}

export interface DataExplorerRow {
  area_key: string;
  item_key: string;
  latest_value: number;
  yoy_pct: number | null;
  ssr: number | null;
  trend: number[];
}

export interface DataExplorerResponse {
  empty: boolean;
  unit: string;
  latest_year: number;
  rows: DataExplorerRow[];
}

export interface BriefingResponse {
  text: string;
  source: "llm" | "template";
  fidelity_score: number;
  untraceable: string[];
  llm_error: string | null;
}
