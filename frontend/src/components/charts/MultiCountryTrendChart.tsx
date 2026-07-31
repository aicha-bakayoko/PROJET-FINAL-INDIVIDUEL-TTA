"use client";

import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CATEGORICAL, GRIDLINE, MUTED } from "@/lib/palette";
import { formatNumber } from "@/lib/format";
import { orderedLegendContent } from "./OrderedLegend";

interface Props {
  seriesByCountry: Record<string, { years: number[]; values: number[] }>;
  unit: string;
}

export function MultiCountryTrendChart({ seriesByCountry, unit }: Props) {
  const countries = Object.keys(seriesByCountry);
  const allYears = Array.from(new Set(countries.flatMap((c) => seriesByCountry[c].years))).sort();
  const rows = allYears.map((year) => {
    const row: Record<string, number | null> = { year };
    countries.forEach((c) => {
      const idx = seriesByCountry[c].years.indexOf(year);
      row[c] = idx >= 0 ? seriesByCountry[c].values[idx] : null;
    });
    return row;
  });

  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={56} tickFormatter={formatNumber} />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown) => `${formatNumber(Number(value))} ${unit}`) as never}
        />
        <Legend
          wrapperStyle={{ paddingTop: 12 }}
          content={orderedLegendContent(countries.map((c, i) => ({ label: c, color: CATEGORICAL[i % CATEGORICAL.length] })))}
        />
        {countries.map((c, i) => (
          <Line
            key={c} dataKey={c} name={c} stroke={CATEGORICAL[i % CATEGORICAL.length]}
            strokeWidth={2.5} dot={false} type="monotone" connectNulls isAnimationActive={false}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
