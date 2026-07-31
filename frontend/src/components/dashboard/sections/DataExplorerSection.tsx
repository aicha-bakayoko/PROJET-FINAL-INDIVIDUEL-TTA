"use client";

import { useMemo, useState } from "react";
import { ArrowDown, ArrowUp, Info } from "lucide-react";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { SEQUENTIAL_BLUE } from "@/lib/palette";
import { formatNumber, formatPct } from "@/lib/format";
import { entityName, t } from "@/lib/i18n";
import type { DataExplorerResponse, Entity, Lang } from "@/lib/types";

type SortKey = "country" | "product" | "value" | "yoy" | "ssr";

interface Props {
  lang: Lang;
  data: DataExplorerResponse | undefined;
  countries: Entity[];
  products: Entity[];
  isLoading: boolean;
}

function Sparkline({ values, color }: { values: number[]; color: string }) {
  if (values.length < 2) return null;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const points = values
    .map((v, i) => `${(i / (values.length - 1)) * 60},${20 - ((v - min) / span) * 18 - 1}`)
    .join(" ");
  return (
    <svg width={60} height={20} viewBox="0 0 60 20">
      <polyline points={points} fill="none" stroke={color} strokeWidth={1.6} />
    </svg>
  );
}

function SortHeader({ label, active, dir, onClick, align }: { label: string; active: boolean; dir: "asc" | "desc"; onClick: () => void; align?: "right" }) {
  return (
    <th
      onClick={onClick}
      className={`cursor-pointer select-none py-1.5 pr-4 font-medium text-muted-foreground hover:text-foreground ${align === "right" ? "text-right" : "text-left"}`}
    >
      <span className={`inline-flex items-center gap-1 ${align === "right" ? "flex-row-reverse" : ""}`}>
        {label}
        {active && (dir === "asc" ? <ArrowUp className="size-3" /> : <ArrowDown className="size-3" />)}
      </span>
    </th>
  );
}

export function DataExplorerSection({ lang, data, countries, products, isLoading }: Props) {
  const T = t(lang);
  const [sortKey, setSortKey] = useState<SortKey>("ssr");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");

  const countryByKey = new Map(countries.map((c) => [c.key, c]));
  const productByKey = new Map(products.map((p) => [p.key, p]));

  const rows = useMemo(() => {
    if (!data || data.empty) return [];
    const withLabels = data.rows.map((r) => ({
      ...r,
      countryLabel: countryByKey.has(r.area_key) ? entityName(countryByKey.get(r.area_key)!, lang) : r.area_key,
      productLabel: productByKey.has(r.item_key) ? entityName(productByKey.get(r.item_key)!, lang) : r.item_key,
    }));
    const dir = sortDir === "asc" ? 1 : -1;
    return [...withLabels].sort((a, b) => {
      switch (sortKey) {
        case "country": return a.countryLabel.localeCompare(b.countryLabel) * dir;
        case "product": return a.productLabel.localeCompare(b.productLabel) * dir;
        case "value": return (a.latest_value - b.latest_value) * dir;
        case "yoy": return ((a.yoy_pct ?? -Infinity) - (b.yoy_pct ?? -Infinity)) * dir;
        case "ssr": return ((a.ssr ?? Infinity) - (b.ssr ?? Infinity)) * dir;
        default: return 0;
      }
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, sortKey, sortDir, lang]);

  function handleSort(key: SortKey) {
    if (key === sortKey) {
      setSortDir(sortDir === "asc" ? "desc" : "asc");
    } else {
      setSortKey(key);
      setSortDir(key === "ssr" ? "asc" : "desc");
    }
  }

  if (isLoading) return <div className="text-sm text-muted-foreground">…</div>;
  if (!data || data.empty) return <p className="text-sm text-muted-foreground">{T.noData}</p>;

  return (
    <div className="flex flex-col gap-5">
      <ChartCard title={T.tabDataExplorer}>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border">
                <SortHeader label={T.country} active={sortKey === "country"} dir={sortDir} onClick={() => handleSort("country")} />
                <SortHeader label={T.product} active={sortKey === "product"} dir={sortDir} onClick={() => handleSort("product")} />
                <SortHeader label={T.production} active={sortKey === "value"} dir={sortDir} onClick={() => handleSort("value")} align="right" />
                <th className="py-1.5 pr-4 text-left font-medium text-muted-foreground">Trend</th>
                <SortHeader label={T.yoyHelp} active={sortKey === "yoy"} dir={sortDir} onClick={() => handleSort("yoy")} align="right" />
                <SortHeader label={T.selfSufficiency} active={sortKey === "ssr"} dir={sortDir} onClick={() => handleSort("ssr")} align="right" />
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={`${r.area_key}-${r.item_key}`} className="border-b border-border/60 last:border-0 hover:bg-muted/50">
                  <td className="py-2 pr-4">{r.countryLabel}</td>
                  <td className="py-2 pr-4">{r.productLabel}</td>
                  <td className="py-2 pr-4 text-right tabular-nums">{formatNumber(r.latest_value)} {data.unit}</td>
                  <td className="py-2 pr-4"><Sparkline values={r.trend} color={SEQUENTIAL_BLUE} /></td>
                  <td className="py-2 pr-4 text-right tabular-nums">{r.yoy_pct != null ? formatPct(r.yoy_pct) : "n/a"}</td>
                  <td className="py-2 text-right">
                    {r.ssr != null ? (
                      <div className="flex items-center justify-end gap-2">
                        <span className="tabular-nums">{r.ssr.toFixed(1)}%</span>
                        <div className="h-1.5 w-14 rounded-full bg-muted">
                          <div
                            className="h-1.5 rounded-full"
                            style={{ width: `${Math.min(r.ssr, 150) / 1.5}%`, backgroundColor: SEQUENTIAL_BLUE }}
                          />
                        </div>
                      </div>
                    ) : "n/a"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 flex items-start gap-1.5 text-xs text-muted-foreground">
          <Info className="size-3.5 shrink-0 translate-y-0.5" />
          {T.dataExplorerHelp}
        </p>
      </ChartCard>
    </div>
  );
}
