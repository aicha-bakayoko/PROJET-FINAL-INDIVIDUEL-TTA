"use client";

import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CATEGORICAL, GRIDLINE, MUTED } from "@/lib/palette";
import { formatNumber } from "@/lib/format";
import { orderedLegendContent } from "./OrderedLegend";

interface Props {
  years: number[];
  imports: (number | null)[];
  exports: (number | null)[];
  unit: string;
  labels: { imports: string; exports: string };
}

export function ImportExportBarChart({ years, imports, exports: exp, unit, labels }: Props) {
  const rows = years.map((year, i) => ({ year, imports: imports[i], exports: exp[i] }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }} barGap={2}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={56} tickFormatter={formatNumber} />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown) => (value == null ? ["n/a", ""] : `${formatNumber(Number(value))} ${unit}`)) as never}
        />
        <Legend
          wrapperStyle={{ paddingTop: 12 }}
          content={orderedLegendContent([
            { label: labels.imports, color: CATEGORICAL[1] },
            { label: labels.exports, color: CATEGORICAL[7] },
          ])}
        />
        <Bar dataKey="imports" name={labels.imports} fill={CATEGORICAL[1]} radius={[3, 3, 0, 0]} isAnimationActive={false} />
        <Bar dataKey="exports" name={labels.exports} fill={CATEGORICAL[7]} radius={[3, 3, 0, 0]} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
  );
}
