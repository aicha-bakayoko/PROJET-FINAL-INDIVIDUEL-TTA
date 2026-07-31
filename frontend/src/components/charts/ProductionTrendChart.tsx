"use client";

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { GRIDLINE, MUTED, SEQUENTIAL_BLUE, SEQUENTIAL_BLUE_BAND } from "@/lib/palette";
import { formatNumber } from "@/lib/format";

interface Props {
  years: number[];
  production: (number | null)[];
  unit: string;
  label: string;
}

export function ProductionTrendChart({ years, production, unit, label }: Props) {
  const rows = years.map((year, i) => ({ year, production: production[i] }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={56} tickFormatter={formatNumber} />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown) => [`${formatNumber(Number(value))} ${unit}`, label]) as never}
        />
        <Area
          dataKey="production" name={label} stroke={SEQUENTIAL_BLUE} strokeWidth={2.5}
          fill={SEQUENTIAL_BLUE_BAND} type="monotone" connectNulls isAnimationActive={false}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
