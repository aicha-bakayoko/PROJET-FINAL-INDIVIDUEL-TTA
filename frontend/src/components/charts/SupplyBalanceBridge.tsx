"use client";

import { CATEGORICAL, MUTED, SEQUENTIAL_BLUE } from "@/lib/palette";
import { formatFull, formatNumber } from "@/lib/format";

interface Props {
  production: number | null;
  imports: number;
  exports: number;
  apparentConsumption: number | null;
  unit: string;
  labels: { production: string; imports: string; exports: string; apparentConsumption: string };
}

export function SupplyBalanceBridge({ production, imports, exports: exp, apparentConsumption, unit, labels }: Props) {
  if (production == null || apparentConsumption == null) return null;

  const steps = [
    { label: labels.production, value: production, color: SEQUENTIAL_BLUE, prefix: "" },
    { label: `+ ${labels.imports}`, value: imports, color: CATEGORICAL[1], prefix: "+" },
    { label: `− ${labels.exports}`, value: exp, color: CATEGORICAL[7], prefix: "−" },
    { label: `= ${labels.apparentConsumption}`, value: apparentConsumption, color: "#06413a", prefix: "" },
  ];
  const max = Math.max(production, apparentConsumption, 1);

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-end gap-3" style={{ height: 180 }}>
        {steps.map((s) => (
          <div key={s.label} className="flex h-full flex-1 flex-col items-center justify-end gap-2">
            <span className="text-xs font-medium tabular-nums text-foreground">
              {s.prefix}{formatNumber(s.value)}
            </span>
            <div
              className="w-full rounded-t-sm"
              style={{ height: `${Math.max((s.value / max) * 100, 2)}%`, backgroundColor: s.color, minHeight: 3 }}
            />
            <span className="text-center text-[11px] text-muted-foreground">{s.label}</span>
          </div>
        ))}
      </div>
      <p className="text-center text-xs tabular-nums" style={{ color: MUTED }}>
        {formatFull(production)} {unit} {"+"} {formatFull(imports)} {unit} {"−"} {formatFull(exp)} {unit} {"="} {formatFull(apparentConsumption)} {unit}
      </p>
    </div>
  );
}
