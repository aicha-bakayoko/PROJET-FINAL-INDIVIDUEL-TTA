"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { GRIDLINE, MUTED, SEQUENTIAL_BLUE } from "@/lib/palette";
import { formatNumber } from "@/lib/format";

interface Props {
  ranking: { country: string; value: number }[];
  unit: string;
}

export function RankedComparisonChart({ ranking, unit }: Props) {
  const sorted = [...ranking].sort((a, b) => b.value - a.value);
  const height = Math.max(180, sorted.length * 52);

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={sorted} layout="vertical" margin={{ top: 4, right: 24, left: 4, bottom: 4 }}>
        <CartesianGrid horizontal={false} stroke={GRIDLINE} />
        <XAxis type="number" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={false} tickFormatter={formatNumber} />
        <YAxis type="category" dataKey="country" tick={{ fontSize: 12.5, fill: MUTED }} axisLine={false} tickLine={false} width={100} />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown) => [`${formatNumber(Number(value))} ${unit}`, ""]) as never}
        />
        <Bar dataKey="value" radius={[0, 4, 4, 0]} barSize={26} isAnimationActive={false}>
          {sorted.map((r) => (
            <Cell key={r.country} fill={SEQUENTIAL_BLUE} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
