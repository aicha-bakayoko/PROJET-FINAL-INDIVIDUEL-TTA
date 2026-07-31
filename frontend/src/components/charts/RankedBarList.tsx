"use client";

import { SEQUENTIAL_BLUE } from "@/lib/palette";
import { formatNumber, formatPct } from "@/lib/format";

interface Row {
  country: string;
  value: number;
  yoyPct: number | null;
}

interface Props {
  rows: Row[];
  unit: string;
  yoyHelp: string;
  shareOfTotalLabel: string;
}

export function RankedBarList({ rows, unit, yoyHelp, shareOfTotalLabel }: Props) {
  const sorted = [...rows].sort((a, b) => b.value - a.value);
  const max = Math.max(...sorted.map((r) => r.value), 1);
  const total = sorted.reduce((s, r) => s + r.value, 0) || 1;

  return (
    <div className="flex flex-col gap-3.5">
      {sorted.map((r, i) => {
        const widthPct = (r.value / max) * 100;
        const share = (r.value / total) * 100;
        return (
          <div key={r.country} className="flex items-center gap-3">
            <span className="w-5 shrink-0 text-right text-xs font-semibold text-muted-foreground">{i + 1}</span>
            <div className="min-w-0 flex-1">
              <div className="mb-1 flex items-baseline justify-between gap-2">
                <span className="truncate text-sm text-foreground" title={r.country}>{r.country}</span>
                <span className="shrink-0 text-sm font-medium tabular-nums text-foreground">
                  {formatNumber(r.value)} {unit}
                </span>
              </div>
              <div className="h-2 rounded-full bg-muted">
                <div className="h-2 rounded-full" style={{ width: `${widthPct}%`, backgroundColor: SEQUENTIAL_BLUE }} />
              </div>
            </div>
            {r.yoyPct != null && (
              <span
                title={yoyHelp}
                className={`w-16 shrink-0 rounded px-1.5 py-0.5 text-right text-xs font-medium ${
                  r.yoyPct >= 0 ? "bg-[#0ca30c]/10 text-[#0ca30c]" : "bg-[#d03b3b]/10 text-[#d03b3b]"
                }`}
              >
                {formatPct(r.yoyPct)}
              </span>
            )}
            <span title={shareOfTotalLabel} className="w-14 shrink-0 text-right text-xs text-muted-foreground">
              {share.toFixed(1)}%
            </span>
          </div>
        );
      })}
    </div>
  );
}
