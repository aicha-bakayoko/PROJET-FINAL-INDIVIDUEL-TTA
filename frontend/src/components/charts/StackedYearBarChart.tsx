"use client";

import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CATEGORICAL, GRIDLINE, MUTED } from "@/lib/palette";
import { formatNumber } from "@/lib/format";
import { orderedLegendContent } from "./OrderedLegend";
import type { DashboardYearRow } from "@/lib/types";

interface Props {
  rows: DashboardYearRow[];
  unit: string;
  productLabels: Record<string, string>;
  maxSeries?: number;
}

export function StackedYearBarChart({ rows, unit, productLabels, maxSeries = 6 }: Props) {
  const totalsByProduct = new Map<string, number>();
  rows.forEach((r) => {
    Object.entries(r.by_product).forEach(([key, value]) => {
      totalsByProduct.set(key, (totalsByProduct.get(key) ?? 0) + value);
    });
  });
  const productKeys = [...totalsByProduct.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, maxSeries)
    .map(([key]) => key);

  const chartRows = rows.map((r) => {
    const row: Record<string, number | string> = { year: r.year };
    productKeys.forEach((key) => { row[key] = r.by_product[key] ?? 0; });
    return row;
  });

  return (
    <ResponsiveContainer width="100%" height={320}>
      <BarChart data={chartRows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={56} tickFormatter={formatNumber} />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown, name: unknown) => [`${formatNumber(Number(value))} ${unit}`, name]) as never}
        />
        <Legend
          wrapperStyle={{ paddingTop: 12 }}
          content={orderedLegendContent(productKeys.map((key, i) => ({ label: productLabels[key] ?? key, color: CATEGORICAL[i % CATEGORICAL.length] })))}
        />
        {productKeys.map((key, i) => (
          <Bar key={key} dataKey={key} name={productLabels[key] ?? key} stackId="year" fill={CATEGORICAL[i % CATEGORICAL.length]} isAnimationActive={false} />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}
