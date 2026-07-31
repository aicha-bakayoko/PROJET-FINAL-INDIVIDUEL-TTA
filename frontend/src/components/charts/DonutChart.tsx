"use client";

import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { CATEGORICAL, MUTED } from "@/lib/palette";
import { formatNumber } from "@/lib/format";
import { orderedLegendContent } from "./OrderedLegend";

interface Props {
  data: { label: string; value: number }[];
  unit: string;
  maxSlices?: number;
  otherLabel: string;
}

export function DonutChart({ data, unit, maxSlices = 6, otherLabel }: Props) {
  const sorted = [...data].sort((a, b) => b.value - a.value);
  const top = sorted.slice(0, maxSlices);
  const rest = sorted.slice(maxSlices);
  const restTotal = rest.reduce((s, r) => s + r.value, 0);
  const rows = restTotal > 0 ? [...top, { label: otherLabel, value: restTotal }] : top;
  const total = rows.reduce((s, r) => s + r.value, 0);

  return (
    <ResponsiveContainer width="100%" height={330}>
      <PieChart margin={{ top: 24, right: 8, bottom: 0, left: 8 }}>
        <Pie
          data={rows} dataKey="value" nameKey="label" cx="50%" cy="46%"
          innerRadius={62} outerRadius={100} paddingAngle={1.5} isAnimationActive={false}
          label={({ value }: { value: number }) => `${((value / total) * 100).toFixed(0)}%`}
          labelLine={false}
        >
          {rows.map((r, i) => (
            <Cell key={r.label} fill={r.label === otherLabel ? MUTED : CATEGORICAL[i % CATEGORICAL.length]} stroke="white" strokeWidth={2} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown, name: unknown) => [`${formatNumber(Number(value))} ${unit}`, name]) as never}
        />
        <Legend
          verticalAlign="bottom"
          content={orderedLegendContent(
            rows.map((r, i) => ({ label: r.label, color: r.label === otherLabel ? MUTED : CATEGORICAL[i % CATEGORICAL.length] })),
          )}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
