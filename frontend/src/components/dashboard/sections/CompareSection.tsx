"use client";

import { MapPin } from "lucide-react";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { RankedBarList } from "@/components/charts/RankedBarList";
import { MultiCountryTrendChart } from "@/components/charts/MultiCountryTrendChart";
import { AfricaMap } from "@/components/charts/AfricaMap";
import { Slider } from "@/components/ui/slider";
import type { CompareResponse, Entity, Lang } from "@/lib/types";
import { entityName, t } from "@/lib/i18n";
import { formatNumber } from "@/lib/format";
import { INFO_SCOPE } from "@/lib/palette";

interface Props {
  lang: Lang;
  title: string;
  trendTitle: string;
  compare: CompareResponse | undefined;
  mapData: CompareResponse | undefined;
  selectedCountry: string;
  onSelectCountry: (areaKey: string) => void;
  countries: Entity[];
  isLoading: boolean;
  year: number;
  onYearChange: (year: number) => void;
  yearMin: number;
  yearMax: number;
}

export function CompareSection({
  lang, title, trendTitle, compare, mapData, selectedCountry, onSelectCountry, countries, isLoading,
  year, onYearChange, yearMin, yearMax,
}: Props) {
  const T = t(lang);
  const byKey = new Map(countries.map((c) => [c.key, c]));

  if (isLoading) return <div className="text-sm text-muted-foreground">…</div>;
  if (!compare || compare.empty) return <p className="text-sm text-muted-foreground">{T.noData}</p>;

  const ranking = compare.ranking.map((r) => ({
    country: byKey.has(r.area_key) ? entityName(byKey.get(r.area_key)!, lang) : r.area_key,
    value: r.value,
    yoyPct: r.yoy_pct,
  }));
  const seriesByCountry = Object.fromEntries(
    Object.entries(compare.series_by_area).map(([key, s]) => [
      byKey.has(key) ? entityName(byKey.get(key)!, lang) : key,
      s,
    ]),
  );

  const mapValues = Object.fromEntries((mapData?.ranking ?? []).map((r) => [r.area_key, r.value]));
  const mapLabels = Object.fromEntries(countries.map((c) => [c.key, entityName(c, lang)]));
  const mapRanking = [...(mapData?.ranking ?? [])].sort((a, b) => b.value - a.value);

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between text-sm">
          <label className="text-muted-foreground">{T.compareYearLabel}</label>
          <span className="font-semibold">{year}</span>
        </div>
        <Slider
          min={yearMin} max={yearMax} step={1}
          value={[year]}
          onValueChange={(v) => onYearChange(Array.isArray(v) ? v[0] : v)}
        />
      </div>

      {mapData && !mapData.empty && (
        <ChartCard
          title={`${T.mapTitle} — ${title}`}
          info={{ icon: MapPin, accent: INFO_SCOPE, description: T.mapHelp }}
        >
          <div className="grid grid-cols-1 gap-6 md:grid-cols-[auto_1fr]">
            <AfricaMap
              valueByCountry={mapValues} labelByCountry={mapLabels} unit={mapData.unit}
              selectedCountry={selectedCountry} onSelectCountry={onSelectCountry}
            />
            <div className="flex flex-col gap-1 text-sm">
              {mapRanking.map((r) => (
                <button
                  key={r.area_key}
                  onClick={() => onSelectCountry(r.area_key)}
                  className={`flex items-center justify-between rounded px-2 py-1 text-left hover:bg-muted/60 ${
                    r.area_key === selectedCountry ? "bg-muted font-medium" : ""
                  }`}
                >
                  <span>{mapLabels[r.area_key] ?? r.area_key}</span>
                  <span className="tabular-nums text-muted-foreground">{formatNumber(r.value)} {mapData.unit}</span>
                </button>
              ))}
            </div>
          </div>
        </ChartCard>
      )}

      <ChartCard title={`${title} — ${compare.latest_year}`}>
        <RankedBarList rows={ranking} unit={compare.unit} yoyHelp={T.yoyHelp} shareOfTotalLabel={T.shareOfTotal} />
      </ChartCard>
      <ChartCard title={trendTitle}>
        <MultiCountryTrendChart seriesByCountry={seriesByCountry} unit={compare.unit} />
      </ChartCard>
    </div>
  );
}
