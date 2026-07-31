"use client";

import { DollarSign, Scale, Truck } from "lucide-react";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { MemoPanel } from "@/components/dashboard/MemoPanel";
import { ProductionTrendChart } from "@/components/charts/ProductionTrendChart";
import { ImportExportBarChart } from "@/components/charts/ImportExportBarChart";
import { RatioChart } from "@/components/charts/RatioChart";
import { SupplyBalanceBridge } from "@/components/charts/SupplyBalanceBridge";
import { SelfSufficiencyGauge } from "@/components/charts/SelfSufficiencyGauge";
import type { Lang, TradeBalanceResponse } from "@/lib/types";
import { t } from "@/lib/i18n";
import { INFO_PRICE, INFO_TRADE } from "@/lib/palette";

interface Props {
  lang: Lang;
  title: string;
  domain: string;
  area: string;
  item: string;
  element: string;
  tradeBalance: TradeBalanceResponse | undefined;
  isLoading: boolean;
}

export function TradeSection({ lang, title, domain, area, item, element, tradeBalance, isLoading }: Props) {
  const T = t(lang);

  if (isLoading) return <div className="text-sm text-muted-foreground">…</div>;
  if (!tradeBalance || tradeBalance.empty) return <p className="text-sm text-muted-foreground">{T.noData}</p>;

  const records = tradeBalance.records;
  const years = records.map((r) => r.year);
  const latest = records[records.length - 1];

  return (
    <div className="flex flex-col gap-5">
      <ChartCard
        title={`${T.supplyBalanceTitle} — ${title} (${latest.year})`}
        info={{ icon: Scale, accent: INFO_TRADE, description: T.supplyBalanceHelp, formula: T.supplyBalanceFormula }}
      >
        <div className="grid grid-cols-1 gap-6 md:grid-cols-[1fr_auto]">
          <SupplyBalanceBridge
            production={latest.production} imports={latest.imports} exports={latest.exports}
            apparentConsumption={latest.apparent_consumption} unit="t"
            labels={{
              production: T.production, imports: T.imports, exports: T.exports,
              apparentConsumption: T.apparentConsumption,
            }}
          />
          <SelfSufficiencyGauge value={latest.self_sufficiency_ratio} label={T.selfSufficiency} />
        </div>
      </ChartCard>
      <ChartCard title={`${T.productionTrendTitle} — ${title}`}>
        <ProductionTrendChart years={years} production={records.map((r) => r.production)} unit="t" label={T.production} />
      </ChartCard>
      <ChartCard
        title={T.tradeVolumesTitle}
        info={{ icon: Truck, accent: INFO_TRADE, description: T.tradeVolumesHelp }}
      >
        <ImportExportBarChart
          years={years}
          imports={records.map((r) => r.imports)}
          exports={records.map((r) => r.exports)}
          unit="t"
          labels={{ imports: T.imports, exports: T.exports }}
        />
      </ChartCard>
      <ChartCard
        title={T.tradeValueTitle}
        info={{ icon: DollarSign, accent: INFO_PRICE, description: T.tradeValueHelp }}
      >
        <ImportExportBarChart
          years={years}
          imports={records.map((r) => r.import_value_usd)}
          exports={records.map((r) => r.export_value_usd)}
          unit="1000 USD"
          labels={{ imports: T.imports, exports: T.exports }}
        />
      </ChartCard>
      <ChartCard title={`${T.selfSufficiency} & ${T.importDependency}`}>
        <RatioChart
          years={years}
          ssr={records.map((r) => r.self_sufficiency_ratio)}
          idr={records.map((r) => r.import_dependency_ratio)}
          ssrLabel={T.selfSufficiency} idrLabel={T.importDependency}
        />
      </ChartCard>
      <ChartCard title={T.definitions}>
        <ul className="list-inside list-disc space-y-1 text-sm text-muted-foreground">
          {T.definitionsText.map((line) => <li key={line}>{line}</li>)}
        </ul>
      </ChartCard>

      <ChartCard title={T.tabBriefing}>
        <MemoPanel lang={lang} domain={domain} area={area} item={item} element={element} shock={null} />
      </ChartCard>
    </div>
  );
}
