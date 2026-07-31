"use client";

import { AlertTriangle, Boxes, Info, Shield } from "lucide-react";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { MemoPanel } from "@/components/dashboard/MemoPanel";
import { ScenarioSensitivityChart } from "@/components/charts/ScenarioSensitivityChart";
import { RiskWatchlist } from "@/components/charts/RiskWatchlist";
import { Slider } from "@/components/ui/slider";
import type { Entity, Lang, RiskWatchlistResponse, ScenarioResult, ScenarioSweepResponse, TradeBalanceResponse } from "@/lib/types";
import { t } from "@/lib/i18n";
import { formatFull, formatPct } from "@/lib/format";
import { INFO_RATIO, INFO_VOLUME } from "@/lib/palette";

interface Props {
  lang: Lang;
  domain: string;
  area: string;
  item: string;
  element: string;
  countries: Entity[];
  products: Entity[];
  riskWatchlist: RiskWatchlistResponse | undefined;
  onSelectPair: (area: string, item: string) => void;
  tradeBalance: TradeBalanceResponse | undefined;
  shockYear: number | null;
  onShockYearChange: (year: number) => void;
  shockPct: number;
  onShockPctChange: (pct: number) => void;
  shockMin: number;
  shockMax: number;
  scenario: ScenarioResult | undefined;
  sweep: ScenarioSweepResponse | undefined;
  isLoading: boolean;
}

function formatPtsDelta(shocked: number, baseline: number): string {
  const delta = shocked - baseline;
  return `${delta >= 0 ? "+" : ""}${delta.toFixed(1)} pts`;
}

export function ScenarioSection({
  lang, domain, area, item, element, countries, products, riskWatchlist, onSelectPair,
  tradeBalance, shockYear, onShockYearChange, shockPct, onShockPctChange,
  shockMin, shockMax, scenario, sweep, isLoading,
}: Props) {
  const T = t(lang);
  const records = tradeBalance?.records ?? [];
  const years = records.map((r) => r.year);

  return (
    <div className="flex flex-col gap-5">
      {riskWatchlist && !riskWatchlist.empty && (
        <ChartCard title={T.riskWatchlistTitle}>
          <RiskWatchlist
            rows={riskWatchlist.rows} countries={countries} products={products} lang={lang}
            onSelectPair={onSelectPair}
            statusLabels={{ critical: T.statusCritical, watch: T.statusWatch, healthy: T.statusHealthy }}
            simulateLabel={T.simulateAction}
          />
          <p className="mt-2 flex items-start gap-1.5 text-xs text-muted-foreground">
            <Info className="size-3.5 shrink-0 translate-y-0.5" />
            {T.riskWatchlistHelp}
          </p>
        </ChartCard>
      )}

      {(!tradeBalance || tradeBalance.empty || years.length === 0) ? (
        <p className="text-sm text-muted-foreground">{T.noData}</p>
      ) : (
      <>
      <ChartCard>
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between text-sm">
              <label className="text-muted-foreground">{T.shockYear}</label>
              <span className="font-semibold">{shockYear ?? years[years.length - 1]}</span>
            </div>
            <Slider
              min={years[0]} max={years[years.length - 1]} step={1}
              value={[shockYear ?? years[years.length - 1]]}
              onValueChange={(v) => onShockYearChange(Array.isArray(v) ? v[0] : v)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between text-sm">
              <label className="text-muted-foreground">{T.shockPct}</label>
              <span className="font-semibold">{shockPct}</span>
            </div>
            <Slider
              min={shockMin} max={shockMax} step={1}
              value={[shockPct]}
              onValueChange={(v) => onShockPctChange(Array.isArray(v) ? v[0] : v)}
            />
          </div>
        </div>
      </ChartCard>

      {isLoading && <div className="text-sm text-muted-foreground">…</div>}

      {scenario && (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <MetricCard
              icon={Boxes} label={`${T.baseline} ${T.production}`} help={T.baselineProductionHelp} accent={INFO_VOLUME}
              value={scenario.baseline_production != null ? `${formatFull(scenario.baseline_production)} t` : "n/a"}
            />
            <MetricCard
              icon={Boxes} label={`${T.shocked} ${T.production}`} help={T.shockedProductionHelp} accent={INFO_VOLUME}
              value={scenario.shocked_production != null ? `${formatFull(scenario.shocked_production)} t` : "n/a"}
              delta={formatPct(scenario.shock_pct)}
              deltaPositive={scenario.shock_pct >= 0}
            />
            <MetricCard
              icon={Shield} label={`${T.baseline} ${T.selfSufficiency}`} help={T.baselineSsrHelp} formula={T.ssrFormula} accent={INFO_RATIO}
              value={scenario.baseline_ssr != null ? `${scenario.baseline_ssr.toFixed(1)}%` : "n/a"}
            />
            <MetricCard
              icon={Shield} label={`${T.shocked} ${T.selfSufficiency}`} help={T.shockedSsrHelp} formula={T.ssrFormula} accent={INFO_RATIO}
              value={scenario.shocked_ssr != null ? `${scenario.shocked_ssr.toFixed(1)}%` : "n/a"}
              delta={
                scenario.shocked_ssr != null && scenario.baseline_ssr != null
                  ? formatPtsDelta(scenario.shocked_ssr, scenario.baseline_ssr)
                  : undefined
              }
              deltaPositive={
                scenario.shocked_ssr != null && scenario.baseline_ssr != null
                  ? scenario.shocked_ssr >= scenario.baseline_ssr
                  : undefined
              }
            />
          </div>

          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
            {sweep && sweep.baseline_production != null && (
              <ChartCard title={T.production}>
                <ScenarioSensitivityChart
                  shockPcts={sweep.shock_pcts} values={sweep.production} unit="t"
                  currentShockPct={shockPct} currentValue={scenario.shocked_production}
                  baselineValue={sweep.baseline_production}
                  noShockLabel={T.noShock} currentShockLabel={T.currentShock}
                />
                <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
                  <Info className="size-3.5 shrink-0 translate-y-0.5" />
                  {T.sensitivityHelp}
                </p>
              </ChartCard>
            )}
            <ChartCard title={T.selfSufficiency}>
              {sweep && sweep.baseline_ssr != null ? (
                <>
                  <ScenarioSensitivityChart
                    shockPcts={sweep.shock_pcts} values={sweep.ssr} unit="%"
                    currentShockPct={shockPct} currentValue={scenario.shocked_ssr}
                    baselineValue={sweep.baseline_ssr} showHundredLine
                    noShockLabel={T.noShock} currentShockLabel={T.currentShock}
                  />
                  <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
                    <Info className="size-3.5 shrink-0 translate-y-0.5" />
                    {T.ssrAboveHundredHelp}
                  </p>
                </>
              ) : (
                <p className="flex items-start gap-1.5 text-sm text-muted-foreground">
                  <AlertTriangle className="size-4 shrink-0 translate-y-0.5" />
                  {T.ssrUndefined}
                </p>
              )}
            </ChartCard>
          </div>

          <div className="flex items-start gap-2 rounded-lg border border-[#eda100]/30 bg-[#eda100]/10 px-4 py-3 text-sm text-[#8a6216]">
            <AlertTriangle className="size-4 shrink-0 translate-y-0.5" />
            <span><strong>{T.scenarioDisclaimerPrefix}:</strong> {scenario.disclaimer}</span>
          </div>
        </>
      )}

      <ChartCard title={T.tabBriefing}>
        <MemoPanel
          lang={lang} domain={domain} area={area} item={item} element={element}
          shock={shockYear != null ? { year: shockYear, pct: shockPct } : null}
          defaultIncludeShock
        />
      </ChartCard>
      </>
      )}
    </div>
  );
}
