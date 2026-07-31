"use client";

import { Boxes, Globe2, Layers, TrendingUp } from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { DonutChart } from "@/components/charts/DonutChart";
import { RankedComparisonChart } from "@/components/charts/RankedComparisonChart";
import { StackedYearBarChart } from "@/components/charts/StackedYearBarChart";
import type { DashboardResponse, Entity, Lang } from "@/lib/types";
import { entityName, t } from "@/lib/i18n";
import { formatFull, formatPct } from "@/lib/format";
import { INFO_SCOPE, INFO_TIME, INFO_VOLUME } from "@/lib/palette";

interface Props {
  lang: Lang;
  dashboard: DashboardResponse | undefined;
  countries: Entity[];
  products: Entity[];
  isLoading: boolean;
}

export function DashboardSection({ lang, dashboard, countries, products, isLoading }: Props) {
  const T = t(lang);
  const countryLabel = (key: string) => {
    const c = countries.find((c) => c.key === key);
    return c ? entityName(c, lang) : key;
  };
  const productLabel = (key: string) => {
    const p = products.find((p) => p.key === key);
    return p ? entityName(p, lang) : key;
  };

  if (isLoading) return <div className="text-sm text-muted-foreground">…</div>;
  if (!dashboard || dashboard.empty) return <p className="text-sm text-muted-foreground">{T.noData}</p>;

  const productLabels = Object.fromEntries(products.map((p) => [p.key, entityName(p, lang)]));

  return (
    <div className="flex flex-col gap-5">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          icon={Boxes} label={`${T.totalValue} (${dashboard.latest_year})`} help={T.totalValueHelp} accent={INFO_VOLUME}
          value={`${formatFull(dashboard.total_value)} ${dashboard.unit}`}
          delta={dashboard.yoy_pct != null ? formatPct(dashboard.yoy_pct) : undefined}
          deltaPositive={(dashboard.yoy_pct ?? 0) >= 0}
        />
        <MetricCard icon={Globe2} label={T.countriesInScope} help={T.countriesInScopeHelp} accent={INFO_SCOPE} value={String(dashboard.n_countries)} />
        <MetricCard icon={Layers} label={T.productsInScope} help={T.productsInScopeHelp} accent={INFO_SCOPE} value={String(dashboard.n_products)} />
        <MetricCard
          icon={TrendingUp} label={T.yoyHelp} help={T.yoyChangeHelp} accent={INFO_TIME}
          value={dashboard.yoy_pct != null ? formatPct(dashboard.yoy_pct) : "n/a"}
        />
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <ChartCard title={T.byProductTitle}>
          <DonutChart
            data={dashboard.by_product.map((r) => ({ label: productLabel(r.key), value: r.value }))}
            unit={dashboard.unit} otherLabel={T.other}
          />
        </ChartCard>
        <ChartCard title={T.byCountryTitle}>
          <RankedComparisonChart
            ranking={dashboard.by_country.map((r) => ({ country: countryLabel(r.key), value: r.value }))}
            unit={dashboard.unit}
          />
        </ChartCard>
      </div>

      <ChartCard title={`${T.byYearTitle} (${T.byProductTitle.toLowerCase()})`}>
        <StackedYearBarChart rows={dashboard.by_year} unit={dashboard.unit} productLabels={productLabels} />
      </ChartCard>
    </div>
  );
}
