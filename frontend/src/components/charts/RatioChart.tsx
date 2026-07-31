"use client";

import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CATEGORICAL, GRIDLINE, MUTED } from "@/lib/palette";
import { orderedLegendContent } from "./OrderedLegend";

interface Props {
  years: number[];
  ssr: (number | null)[];
  idr: (number | null)[];
  ssrLabel: string;
  idrLabel: string;
}

export function RatioChart({ years, ssr, idr, ssrLabel, idrLabel }: Props) {
  const rows = years.map((year, i) => ({ year, ssr: ssr[i], idr: idr[i] }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis tick={{ fontSize: 11.5, fill: MUTED }} axisLine={false} tickLine={false} width={44} tickFormatter={(v) => `${v}%`} />
        <Tooltip contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }} formatter={((value: unknown) => `${Number(value).toFixed(1)}%`) as never} />
        <Legend
          wrapperStyle={{ paddingTop: 12 }}
          content={orderedLegendContent([
            { label: ssrLabel, color: CATEGORICAL[0] },
            { label: idrLabel, color: CATEGORICAL[7] },
          ])}
        />
        <ReferenceLine y={100} stroke={MUTED} strokeDasharray="2 3" />
        <Line dataKey="ssr" name={ssrLabel} stroke={CATEGORICAL[0]} strokeWidth={2.5}
              dot={{ r: 3.5, fill: "white", stroke: CATEGORICAL[0], strokeWidth: 2 }} type="monotone" connectNulls isAnimationActive={false} />
        <Line dataKey="idr" name={idrLabel} stroke={CATEGORICAL[7]} strokeWidth={2.5}
              dot={{ r: 3.5, fill: "white", stroke: CATEGORICAL[7], strokeWidth: 2 }} type="monotone" connectNulls isAnimationActive={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
