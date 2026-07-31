"use client";

import {
  CartesianGrid, Line, LineChart, ReferenceDot, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { GRIDLINE, MUTED, SEQUENTIAL_BLUE, STATUS_WARNING } from "@/lib/palette";
import { formatNumber } from "@/lib/format";

interface Props {
  shockPcts: number[];
  values: (number | null)[];
  unit: string;
  currentShockPct: number;
  currentValue: number | null;
  baselineValue: number | null;
  showHundredLine?: boolean;
  noShockLabel: string;
  currentShockLabel: string;
}

function fmt(value: number, unit: string): string {
  return unit === "%" ? `${value.toFixed(1)}%` : `${formatNumber(value)} ${unit}`;
}

export function ScenarioSensitivityChart({
  shockPcts, values, unit, currentShockPct, currentValue, baselineValue, showHundredLine, noShockLabel, currentShockLabel,
}: Props) {
  const rows = shockPcts.map((pct, i) => ({ pct, value: values[i] }));

  return (
    <div className="flex flex-col gap-2">
      {/* Value callouts live outside the SVG plot so they never clip/overlap
          near the left or right edge of the chart (the marked point can sit
          at either extreme of the shock range). */}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted-foreground">
        {baselineValue != null && (
          <span className="flex items-center gap-1.5">
            <span className="inline-block size-2.5 rounded-full border-2" style={{ borderColor: SEQUENTIAL_BLUE }} />
            {noShockLabel}: <span className="font-medium text-foreground">{fmt(baselineValue, unit)}</span>
          </span>
        )}
        {currentValue != null && (
          <span className="flex items-center gap-1.5">
            <span className="inline-block size-2.5 rounded-full" style={{ backgroundColor: STATUS_WARNING }} />
            {currentShockLabel}: <span className="font-medium text-foreground">{fmt(currentValue, unit)}</span>
          </span>
        )}
      </div>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 4 }}>
          <CartesianGrid vertical={false} stroke={GRIDLINE} />
          <XAxis
            dataKey="pct" type="number" domain={["dataMin", "dataMax"]}
            tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={false}
            tickFormatter={(v) => `${v}%`}
          />
          <YAxis
            tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={56}
            tickFormatter={(v) => (unit === "%" ? `${v}%` : formatNumber(v))}
          />
          <Tooltip
            contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
            labelFormatter={(v) => `${v}%`}
            formatter={((value: unknown) => [fmt(Number(value), unit), ""]) as never}
          />
          {showHundredLine && <ReferenceLine y={100} stroke={MUTED} strokeDasharray="2 3" label={{ value: "100%", position: "insideTopRight", fill: MUTED, fontSize: 11 }} />}
          <Line dataKey="value" stroke={SEQUENTIAL_BLUE} strokeWidth={2.5} dot={false} type="monotone" connectNulls isAnimationActive={false} />
          {baselineValue != null && (
            <ReferenceDot x={0} y={baselineValue} r={4.5} fill="white" stroke={SEQUENTIAL_BLUE} strokeWidth={2} />
          )}
          {currentValue != null && currentShockPct !== 0 && (
            <ReferenceDot x={currentShockPct} y={currentValue} r={5.5} fill={STATUS_WARNING} stroke="white" strokeWidth={2} />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
