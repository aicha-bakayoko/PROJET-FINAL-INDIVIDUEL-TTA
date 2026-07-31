"use client";

import { GRIDLINE, MUTED, SEQUENTIAL_BLUE } from "@/lib/palette";

interface Props {
  value: number | null;
  label: string;
  scaleMax?: number;
}

// Gauge scale is 0-200% (not 0-100%): self-sufficiency ratio can legitimately
// exceed 100% for a net exporter (see ssrAboveHundredHelp), so 100% sits at
// the midpoint (top, 12-o'clock) of the arc rather than at its end.
function polarToCartesian(cx: number, cy: number, r: number, pct: number, scaleMax: number) {
  const clamped = Math.max(0, Math.min(pct, scaleMax));
  const rad = Math.PI * (1 - clamped / scaleMax);
  return { x: cx + r * Math.cos(rad), y: cy - r * Math.sin(rad) };
}

export function SelfSufficiencyGauge({ value, label, scaleMax = 200 }: Props) {
  const cx = 90;
  const cy = 82;
  const r = 70;
  const start = polarToCartesian(cx, cy, r, 0, scaleMax);
  const end = value == null ? start : polarToCartesian(cx, cy, r, value, scaleMax);
  const hundred = polarToCartesian(cx, cy, r, 100, scaleMax);
  const largeArc = value != null && value > scaleMax / 2 ? 1 : 0;

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={180} height={100} viewBox="0 0 180 100">
        <path
          d={`M ${start.x} ${start.y} A ${r} ${r} 0 1 1 ${cx + r} ${cy}`}
          fill="none" stroke={GRIDLINE} strokeWidth={12} strokeLinecap="round"
        />
        {value != null && (
          <path
            d={`M ${start.x} ${start.y} A ${r} ${r} 0 ${largeArc} 1 ${end.x} ${end.y}`}
            fill="none" stroke={SEQUENTIAL_BLUE} strokeWidth={12} strokeLinecap="round"
          />
        )}
        {/* 100% reference tick */}
        <line
          x1={hundred.x} y1={hundred.y}
          x2={cx + (hundred.x - cx) * 0.82} y2={cy + (hundred.y - cy) * 0.82}
          stroke={MUTED} strokeWidth={2}
        />
      </svg>
      <span className="-mt-8 text-2xl font-bold tabular-nums text-foreground">
        {value != null ? `${value.toFixed(1)}%` : "n/a"}
      </span>
      <span className="text-xs text-muted-foreground">{label}</span>
    </div>
  );
}
