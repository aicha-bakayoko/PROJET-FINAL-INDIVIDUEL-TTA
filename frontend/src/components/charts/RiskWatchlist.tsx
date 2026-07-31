"use client";

import { STATUS_CRITICAL, STATUS_GOOD, STATUS_WARNING } from "@/lib/palette";
import type { Entity, Lang, RiskWatchlistRow } from "@/lib/types";
import { entityName } from "@/lib/i18n";

interface Props {
  rows: RiskWatchlistRow[];
  countries: Entity[];
  products: Entity[];
  lang: Lang;
  onSelectPair: (area: string, item: string) => void;
  statusLabels: { critical: string; watch: string; healthy: string };
  simulateLabel: string;
  limit?: number;
}

function statusFor(ssr: number | null): { label: keyof Props["statusLabels"]; color: string } | null {
  if (ssr == null) return null;
  if (ssr < 90) return { label: "critical", color: STATUS_CRITICAL };
  if (ssr < 100) return { label: "watch", color: STATUS_WARNING };
  return { label: "healthy", color: STATUS_GOOD };
}

export function RiskWatchlist({ rows, countries, products, lang, onSelectPair, statusLabels, simulateLabel, limit = 8 }: Props) {
  const countryByKey = new Map(countries.map((c) => [c.key, c]));
  const productByKey = new Map(products.map((p) => [p.key, p]));
  const visible = rows.slice(0, limit);

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-xs text-muted-foreground">
            <th className="py-1.5 pr-3 font-medium">#</th>
            <th className="py-1.5 pr-3 font-medium">Country</th>
            <th className="py-1.5 pr-3 font-medium">Product</th>
            <th className="py-1.5 pr-3 text-right font-medium">SSR</th>
            <th className="py-1.5 pr-3 font-medium">Status</th>
            <th className="py-1.5 font-medium"></th>
          </tr>
        </thead>
        <tbody>
          {visible.map((r, i) => {
            const status = statusFor(r.ssr);
            const country = countryByKey.get(r.area_key);
            const product = productByKey.get(r.item_key);
            return (
              <tr
                key={`${r.area_key}-${r.item_key}`}
                onClick={() => onSelectPair(r.area_key, r.item_key)}
                className="cursor-pointer border-t border-border first:border-t-0 hover:bg-muted/50"
              >
                <td className="py-2 pr-3 text-muted-foreground">{i + 1}</td>
                <td className="py-2 pr-3">{country ? entityName(country, lang) : r.area_key}</td>
                <td className="py-2 pr-3">{product ? entityName(product, lang) : r.item_key}</td>
                <td className="py-2 pr-3 text-right font-medium tabular-nums">{r.ssr != null ? `${r.ssr.toFixed(1)}%` : "n/a"}</td>
                <td className="py-2 pr-3">
                  {status && (
                    <span
                      className="rounded px-1.5 py-0.5 text-xs font-medium"
                      style={{ backgroundColor: `${status.color}1A`, color: status.color }}
                    >
                      {statusLabels[status.label]}
                    </span>
                  )}
                </td>
                <td className="py-2 text-right text-xs font-medium text-primary">{simulateLabel} →</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
