"use client";

import { ArrowLeftRight, Boxes, CalendarClock, Info, Shield, Tag, TrendingUp, Truck } from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { MemoPanel } from "@/components/dashboard/MemoPanel";
import { TimeSeriesForecastChart } from "@/components/charts/TimeSeriesForecastChart";
import type { Lang, SeriesResponse, TradeBalanceResponse } from "@/lib/types";
import { t } from "@/lib/i18n";
import { formatFull, formatNumber, formatPct } from "@/lib/format";
import { CATEGORICAL, INFO_PRICE, INFO_RATIO, INFO_TIME, INFO_TRADE, INFO_VOLUME } from "@/lib/palette";

interface Props {
  lang: Lang;
  title: string;
  domain: string;
  area: string;
  item: string;
  element: string;
  series: SeriesResponse | undefined;
  tradeBalance: TradeBalanceResponse | undefined;
  isLoading: boolean;
}

export function OverviewSection({ lang, title, domain, area, item, element, series, tradeBalance, isLoading }: Props) {
  const T = t(lang);

  if (isLoading) return <div className="text-sm text-muted-foreground">…</div>;
  if (!series || series.empty) return <p className="text-sm text-muted-foreground">{T.noData}</p>;

  const records = tradeBalance?.records ?? [];
  const ssrHistory = records.map((r) => r.self_sufficiency_ratio).filter((v): v is number => v != null);
  const idrHistory = records.map((r) => r.import_dependency_ratio).filter((v): v is number => v != null);
  const ssrLatest = ssrHistory.length ? ssrHistory[ssrHistory.length - 1] : null;
  const idrLatest = idrHistory.length ? idrHistory[idrHistory.length - 1] : null;
  const recentValues = series.values.slice(-8);

  const latestTrade = records.length ? records[records.length - 1] : null;
  const tradePositionValue = latestTrade
    ? `${latestTrade.net_trade >= 0 ? T.netImporter : T.netExporter} (${formatNumber(Math.abs(latestTrade.net_trade))} t)`
    : "n/a";

  const nextYearForecast = series.forecast && series.forecast.years.length > 0
    ? { year: series.forecast.years[0], value: series.forecast.point[0] }
    : null;

  return (
    <div className="flex flex-col gap-5">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          icon={Boxes} label={T.latestValue} help={T.latestValueHelp} accent={INFO_VOLUME}
          value={`${formatFull(series.latest_value)} ${series.unit}`}
          delta={series.yoy_growth_pct != null ? formatPct(series.yoy_growth_pct) : undefined}
          deltaPositive={(series.yoy_growth_pct ?? 0) >= 0}
          sparkline={recentValues} sparklineColor={CATEGORICAL[0]}
        />
        <MetricCard
          icon={TrendingUp} label={T.cagr} help={T.cagrHelp} formula={T.cagrFormula} accent={INFO_TIME}
          value={series.cagr_pct != null ? formatPct(series.cagr_pct) : "n/a"}
        />
        <MetricCard
          icon={Shield} label={T.selfSufficiency} help={T.ssrHelp} formula={T.ssrFormula} accent={INFO_RATIO}
          value={ssrLatest != null ? `${ssrLatest.toFixed(1)}%` : "n/a"}
          sparkline={ssrHistory.slice(-8)} sparklineColor={CATEGORICAL[1]}
        />
        <MetricCard
          icon={Truck} label={T.importDependency} help={T.idrHelp} formula={T.idrFormula} accent={INFO_RATIO}
          value={idrLatest != null ? `${idrLatest.toFixed(1)}%` : "n/a"}
          sparkline={idrHistory.slice(-8)} sparklineColor={CATEGORICAL[7]}
        />
        <MetricCard icon={ArrowLeftRight} label={T.tradePosition} help={T.tradePositionHelp} accent={INFO_TRADE} value={tradePositionValue} />
        <MetricCard
          icon={CalendarClock} label={`${T.nextYearForecast}${nextYearForecast ? ` (${nextYearForecast.year})` : ""}`}
          help={T.nextYearForecastHelp} accent={INFO_TIME}
          value={nextYearForecast ? `${formatFull(nextYearForecast.value)} ${series.unit}` : "n/a"}
        />
        <MetricCard
          icon={Tag} label={`${T.producerPrice}${series.producer_price ? ` (${series.producer_price.year})` : ""}`}
          help={T.producerPriceHelp} accent={INFO_PRICE}
          value={series.producer_price != null ? `${formatFull(series.producer_price.value, 1)} USD/t` : "n/a"}
        />
      </div>

      <ChartCard title={title}>
        <TimeSeriesForecastChart
          years={series.years} values={series.values} unit={series.unit}
          forecast={series.forecast} anomalies={series.anomalies} breaks={series.breaks}
          historicalLabel={T.historical} forecastLabel={T.forecastLabel}
          intervalLabel={T.predictionInterval} anomalyLabel={T.anomaly}
        />
        {series.forecast && (
          <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
            <Info className="size-3.5 shrink-0 translate-y-0.5" />
            {T.forecastDisclaimer}
          </p>
        )}
      </ChartCard>

      {series.breaks.length > 0 && (
        <ChartCard title={T.structuralBreaks}>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-muted-foreground">
                  <th className="py-1.5 pr-4 font-medium">Year</th>
                  <th className="py-1.5 pr-4 font-medium">Before</th>
                  <th className="py-1.5 pr-4 font-medium">After</th>
                  <th className="py-1.5 font-medium">Change</th>
                </tr>
              </thead>
              <tbody>
                {series.breaks.map((b) => (
                  <tr key={b.break_year} className="border-b border-border/60 last:border-0">
                    <td className="py-1.5 pr-4">{b.break_year}</td>
                    <td className="py-1.5 pr-4">{formatFull(b.before_mean, 1)}</td>
                    <td className="py-1.5 pr-4">{formatFull(b.after_mean, 1)}</td>
                    <td className="py-1.5">{b.pct_change != null ? formatPct(b.pct_change) : "n/a"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </ChartCard>
      )}

      <ChartCard title={T.tabBriefing}>
        <MemoPanel lang={lang} domain={domain} area={area} item={item} element={element} shock={null} />
      </ChartCard>
    </div>
  );
}
