"use client";

import { useEffect, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { BarChart3, FileText, Globe2, LayoutDashboard, SlidersHorizontal, Table2, TrendingUp } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Sidebar } from "@/components/dashboard/Sidebar";
import { Header } from "@/components/dashboard/Header";
import { DashboardSection } from "@/components/dashboard/sections/DashboardSection";
import { OverviewSection } from "@/components/dashboard/sections/OverviewSection";
import { CompareSection } from "@/components/dashboard/sections/CompareSection";
import { TradeSection } from "@/components/dashboard/sections/TradeSection";
import { ScenarioSection } from "@/components/dashboard/sections/ScenarioSection";
import { DataExplorerSection } from "@/components/dashboard/sections/DataExplorerSection";
import { BriefingSection } from "@/components/dashboard/sections/BriefingSection";
import { api } from "@/lib/api";
import { entityName, t } from "@/lib/i18n";
import type { Lang } from "@/lib/types";

export default function DashboardPage() {
  const [lang, setLang] = useState<Lang>("en");
  const { data: meta } = useQuery({ queryKey: ["meta"], queryFn: api.meta });

  const [activeTab, setActiveTab] = useState("dashboard");
  const [indicatorValue, setIndicatorValue] = useState("production::production");
  const [productKey, setProductKey] = useState("maize");
  const [countryKey, setCountryKey] = useState("nigeria");
  const [compareKeys, setCompareKeys] = useState<string[]>([]);

  const [dashboardCountryKeys, setDashboardCountryKeys] = useState<string[]>([]);
  const [dashboardProductKeys, setDashboardProductKeys] = useState<string[]>([]);
  const [dashboardYearRange, setDashboardYearRange] = useState<[number, number] | null>(null);
  const [compareYear, setCompareYear] = useState<number | null>(null);

  useEffect(() => {
    if (meta && compareKeys.length === 0) {
      setCompareKeys(meta.countries.slice(0, 5).map((c) => c.key));
    }
    if (meta && dashboardCountryKeys.length === 0) {
      setDashboardCountryKeys(meta.countries.map((c) => c.key));
    }
    if (meta && dashboardProductKeys.length === 0) {
      setDashboardProductKeys(meta.products.map((p) => p.key));
    }
    if (meta && dashboardYearRange == null) {
      setDashboardYearRange([meta.year_start, meta.year_end]);
    }
    if (meta && compareYear == null) {
      setCompareYear(meta.year_end);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [meta]);

  const [domainKey, elementKey] = indicatorValue.split("::");
  const T = t(lang);

  const dashboardQuery = useQuery({
    queryKey: ["dashboard", domainKey, elementKey, dashboardCountryKeys, dashboardProductKeys, dashboardYearRange],
    queryFn: () =>
      api.dashboard(domainKey, elementKey, dashboardCountryKeys, dashboardProductKeys, dashboardYearRange![0], dashboardYearRange![1]),
    enabled: !!meta && dashboardCountryKeys.length > 0 && dashboardProductKeys.length > 0 && dashboardYearRange != null,
  });

  const seriesQuery = useQuery({
    queryKey: ["series", domainKey, countryKey, productKey, elementKey],
    queryFn: () => api.series(domainKey, countryKey, productKey, elementKey),
    enabled: !!meta,
  });
  const tradeBalanceQuery = useQuery({
    queryKey: ["trade-balance", countryKey, productKey],
    queryFn: () => api.tradeBalance(countryKey, productKey),
    enabled: !!meta,
  });
  const compareQuery = useQuery({
    queryKey: ["compare", domainKey, productKey, elementKey, compareKeys, compareYear],
    queryFn: () => api.compare(domainKey, productKey, elementKey, compareKeys, compareYear ?? undefined),
    enabled: !!meta && compareKeys.length > 0 && compareYear != null,
  });
  const mapQuery = useQuery({
    queryKey: ["compare-map", domainKey, productKey, elementKey, compareYear, meta?.countries.length],
    queryFn: () => api.compare(domainKey, productKey, elementKey, meta!.countries.map((c) => c.key), compareYear ?? undefined),
    enabled: !!meta && compareYear != null,
  });

  const [shockYear, setShockYear] = useState<number | null>(null);
  const [shockPct, setShockPct] = useState(-20);
  useEffect(() => {
    const records = tradeBalanceQuery.data?.records ?? [];
    if (records.length > 0) setShockYear(records[records.length - 1].year);
  }, [tradeBalanceQuery.data]);

  const scenarioQuery = useQuery({
    queryKey: ["scenario", countryKey, productKey, shockYear, shockPct],
    queryFn: () => api.scenario(countryKey, productKey, shockYear as number, shockPct),
    enabled: shockYear != null,
  });
  const scenarioSweepQuery = useQuery({
    queryKey: ["scenario-sweep", countryKey, productKey, shockYear],
    queryFn: () => api.scenarioSweep(countryKey, productKey, shockYear as number),
    enabled: shockYear != null,
  });
  const riskWatchlistQuery = useQuery({
    queryKey: ["risk-watchlist", shockYear],
    queryFn: () => api.riskWatchlist(shockYear ?? undefined),
    enabled: !!meta,
  });
  const dataExplorerQuery = useQuery({
    queryKey: ["data-explorer", domainKey, elementKey, dashboardCountryKeys, dashboardProductKeys],
    queryFn: () => api.dataExplorer(domainKey, elementKey, dashboardCountryKeys, dashboardProductKeys),
    enabled: !!meta && dashboardCountryKeys.length > 0 && dashboardProductKeys.length > 0,
  });

  function handleSelectPair(selectedArea: string, selectedItem: string) {
    setCountryKey(selectedArea);
    setProductKey(selectedItem);
  }

  const chartTitle = useMemo(() => {
    if (!meta) return "";
    const product = meta.products.find((p) => p.key === productKey);
    const country = meta.countries.find((c) => c.key === countryKey);
    return `${product ? entityName(product, lang) : productKey} — ${country ? entityName(country, lang) : countryKey}`;
  }, [meta, productKey, countryKey, lang]);

  if (!meta || dashboardYearRange == null) {
    return <div className="flex min-h-screen items-center justify-center text-sm text-muted-foreground">Loading…</div>;
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Header lang={lang} yearStart={meta.year_start} yearEnd={meta.year_end} />
      <div className="flex flex-1">
        <Sidebar
          lang={lang} onLangChange={setLang} activeTab={activeTab}
          indicators={meta.indicators} indicatorValue={indicatorValue} onIndicatorChange={setIndicatorValue}
          products={meta.products} productKey={productKey} onProductChange={setProductKey}
          countries={meta.countries} countryKey={countryKey} onCountryChange={setCountryKey}
          compareKeys={compareKeys} onCompareChange={setCompareKeys}
          dashboardCountryKeys={dashboardCountryKeys} onDashboardCountryKeysChange={setDashboardCountryKeys}
          dashboardProductKeys={dashboardProductKeys} onDashboardProductKeysChange={setDashboardProductKeys}
          dashboardYearRange={dashboardYearRange} onDashboardYearRangeChange={setDashboardYearRange}
          yearMin={meta.year_start} yearMax={meta.year_end}
        />
        <div className="flex flex-1 flex-col">
          <div className="flex-1 px-8 py-6">
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList variant="shell" className="mb-5">
                <TabsTrigger value="dashboard" className="gap-1.5"><LayoutDashboard className="size-4" />{T.tabDashboard}</TabsTrigger>
                <TabsTrigger value="overview" className="gap-1.5"><BarChart3 className="size-4" />{T.tabOverview}</TabsTrigger>
                <TabsTrigger value="compare" className="gap-1.5"><Globe2 className="size-4" />{T.tabCompare}</TabsTrigger>
                <TabsTrigger value="explorer" className="gap-1.5"><Table2 className="size-4" />{T.tabDataExplorer}</TabsTrigger>
                <TabsTrigger value="trade" className="gap-1.5"><TrendingUp className="size-4" />{T.tabTrade}</TabsTrigger>
                <TabsTrigger value="scenario" className="gap-1.5"><SlidersHorizontal className="size-4" />{T.tabScenario}</TabsTrigger>
                <TabsTrigger value="briefing" className="gap-1.5"><FileText className="size-4" />{T.tabBriefing}</TabsTrigger>
              </TabsList>

              <TabsContent value="dashboard">
                <DashboardSection
                  lang={lang} dashboard={dashboardQuery.data}
                  countries={meta.countries} products={meta.products} isLoading={dashboardQuery.isLoading}
                />
              </TabsContent>
              <TabsContent value="overview" keepMounted>
                <OverviewSection
                  lang={lang} title={chartTitle} domain={domainKey} area={countryKey} item={productKey} element={elementKey}
                  series={seriesQuery.data} tradeBalance={tradeBalanceQuery.data} isLoading={seriesQuery.isLoading}
                />
              </TabsContent>
              <TabsContent value="compare">
                <CompareSection
                  lang={lang} title={chartTitle.split(" — ")[0]} trendTitle={`${chartTitle.split(" — ")[0]} — trend`}
                  compare={compareQuery.data} mapData={mapQuery.data}
                  selectedCountry={countryKey} onSelectCountry={setCountryKey}
                  countries={meta.countries} isLoading={compareQuery.isLoading}
                  year={compareYear ?? meta.year_end} onYearChange={setCompareYear}
                  yearMin={meta.year_start} yearMax={meta.year_end}
                />
              </TabsContent>
              <TabsContent value="explorer" keepMounted>
                <DataExplorerSection
                  lang={lang} data={dataExplorerQuery.data}
                  countries={meta.countries} products={meta.products} isLoading={dataExplorerQuery.isLoading}
                />
              </TabsContent>
              <TabsContent value="trade" keepMounted>
                <TradeSection
                  lang={lang} title={chartTitle} domain={domainKey} area={countryKey} item={productKey} element={elementKey}
                  tradeBalance={tradeBalanceQuery.data} isLoading={tradeBalanceQuery.isLoading}
                />
              </TabsContent>
              <TabsContent value="scenario" keepMounted>
                <ScenarioSection
                  lang={lang} domain={domainKey} area={countryKey} item={productKey} element={elementKey}
                  countries={meta.countries} products={meta.products}
                  riskWatchlist={riskWatchlistQuery.data} onSelectPair={handleSelectPair}
                  tradeBalance={tradeBalanceQuery.data}
                  shockYear={shockYear} onShockYearChange={setShockYear}
                  shockPct={shockPct} onShockPctChange={setShockPct}
                  shockMin={meta.shock_pct_min} shockMax={meta.shock_pct_max}
                  scenario={scenarioQuery.data} sweep={scenarioSweepQuery.data} isLoading={scenarioQuery.isLoading}
                />
              </TabsContent>
              <TabsContent value="briefing" keepMounted>
                <BriefingSection
                  lang={lang} domain={domainKey} area={countryKey} item={productKey} element={elementKey}
                  shock={shockYear != null ? { year: shockYear, pct: shockPct } : null}
                />
              </TabsContent>
            </Tabs>
          </div>

          <footer className="border-t border-border px-8 py-4 text-xs text-muted-foreground">{T.footer}</footer>
        </div>
      </div>
    </div>
  );
}
