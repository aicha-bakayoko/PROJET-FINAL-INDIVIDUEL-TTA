"use client";

import {
  Area,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { GRIDLINE, MUTED, SEQUENTIAL_BLUE, SEQUENTIAL_BLUE_BAND, STATUS_CRITICAL } from "@/lib/palette";
import type { Anomaly, Break, Forecast } from "@/lib/types";
import { formatNumber } from "@/lib/format";

interface Props {
  years: number[];
  values: number[];
  unit: string;
  forecast: Forecast | null;
  anomalies: Anomaly[];
  breaks: Break[];
  historicalLabel: string;
  forecastLabel: string;
  intervalLabel: string;
  anomalyLabel: string;
}

interface Row {
  year: number;
  historical: number | null;
  forecastPoint: number | null;
  lower: number | null;
  bandDelta: number | null;
}

export function TimeSeriesForecastChart({
  years, values, unit, forecast, anomalies, breaks,
  historicalLabel, forecastLabel, intervalLabel, anomalyLabel,
}: Props) {
  const rows: Row[] = years.map((year, i) => ({
    year, historical: values[i], forecastPoint: null, lower: null, bandDelta: null,
  }));

  if (forecast && years.length > 0) {
    rows[rows.length - 1].forecastPoint = rows[rows.length - 1].historical;
    forecast.years.forEach((year, i) => {
      rows.push({
        year,
        historical: null,
        forecastPoint: forecast.point[i],
        lower: forecast.lower[i],
        bandDelta: forecast.upper[i] - forecast.lower[i],
      });
    });
  }

  const anomalyByYear = new Map(anomalies.map((a) => [a.year, a.value]));

  return (
    <ResponsiveContainer width="100%" height={340}>
      <ComposedChart data={rows} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={GRIDLINE} />
        <XAxis dataKey="year" tick={{ fontSize: 11.5, fill: MUTED }} axisLine={{ stroke: GRIDLINE }} tickLine={{ stroke: GRIDLINE }} />
        <YAxis
          tick={{ fontSize: 11.5, fill: MUTED }}
          axisLine={false}
          tickLine={false}
          width={56}
          tickFormatter={(v) => formatNumber(v)}
        />
        <Tooltip
          contentStyle={{ borderColor: GRIDLINE, borderRadius: 8, fontSize: 12.5 }}
          formatter={((value: unknown, name: unknown) =>
            value == null ? ["—", name] : [`${formatNumber(Number(value))} ${unit}`, name]) as never}
        />
        <Legend
          wrapperStyle={{ paddingTop: 12 }}
          content={() => (
            <ul className="flex flex-wrap items-center justify-center gap-4 text-[12.5px]" style={{ color: MUTED }}>
              <LegendEntry color={SEQUENTIAL_BLUE} shape="line" label={historicalLabel} />
              {forecast && <LegendEntry color={SEQUENTIAL_BLUE} shape="dashed" label={`${forecastLabel} (${forecast.model_name})`} />}
              {forecast && <LegendEntry color={SEQUENTIAL_BLUE} shape="square" label={intervalLabel} />}
              {anomalies.length > 0 && <LegendEntry color={STATUS_CRITICAL} shape="circle" label={anomalyLabel} />}
            </ul>
          )}
        />

        {forecast && (
          <>
            <Area dataKey="lower" stackId="pi" fill="transparent" stroke="none" legendType="none" isAnimationActive={false} />
            <Area
              dataKey="bandDelta" stackId="pi" fill={SEQUENTIAL_BLUE_BAND} stroke="none"
              name={intervalLabel} isAnimationActive={false}
            />
          </>
        )}

        <Line
          dataKey="historical" name={historicalLabel} stroke={SEQUENTIAL_BLUE} strokeWidth={2.75}
          dot={{ r: 4, fill: "white", stroke: SEQUENTIAL_BLUE, strokeWidth: 2 }}
          type="monotone" connectNulls={false} isAnimationActive={false}
        />
        {forecast && (
          <Line
            dataKey="forecastPoint" name={`${forecastLabel} (${forecast.model_name})`}
            stroke={SEQUENTIAL_BLUE} strokeWidth={2.25} strokeDasharray="6 4" dot={false}
            type="monotone" connectNulls isAnimationActive={false}
          />
        )}

        {anomalies.length > 0 && (
          <Scatter
            name={anomalyLabel}
            data={years.filter((y) => anomalyByYear.has(y)).map((y) => ({ year: y, historical: anomalyByYear.get(y) }))}
            dataKey="historical"
            shape={(props: unknown) => {
              const p = props as { cx: number; cy: number };
              return (
                <circle cx={p.cx} cy={p.cy} r={7} fill="none" stroke={STATUS_CRITICAL} strokeWidth={2.5} />
              );
            }}
            isAnimationActive={false}
          />
        )}

        {breaks.map((b) => (
          <ReferenceLine key={b.break_year} x={b.break_year} stroke={MUTED} strokeDasharray="2 3" />
        ))}
      </ComposedChart>
    </ResponsiveContainer>
  );
}

function LegendEntry({ color, shape, label }: { color: string; shape: "line" | "dashed" | "square" | "circle"; label: string }) {
  return (
    <li className="flex items-center gap-1.5">
      {shape === "square" ? (
        <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ backgroundColor: color, opacity: 0.4 }} />
      ) : shape === "circle" ? (
        <span className="inline-block size-2.5 rounded-full border-2" style={{ borderColor: color }} />
      ) : (
        <svg width="16" height="8">
          <line x1="0" y1="4" x2="16" y2="4" stroke={color} strokeWidth={2.25} strokeDasharray={shape === "dashed" ? "4 3" : undefined} />
        </svg>
      )}
      {label}
    </li>
  );
}
