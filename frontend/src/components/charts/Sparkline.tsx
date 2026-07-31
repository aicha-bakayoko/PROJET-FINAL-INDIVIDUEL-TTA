"use client";

import { Area, AreaChart, ResponsiveContainer } from "recharts";

interface Props {
  values: number[];
  color: string;
  fillId: string;
}

export function Sparkline({ values, color, fillId }: Props) {
  const rows = values.map((v, i) => ({ i, v }));
  return (
    <ResponsiveContainer width="100%" height={40}>
      <AreaChart data={rows} margin={{ top: 2, right: 0, left: 0, bottom: 0 }}>
        <defs>
          <linearGradient id={fillId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.35} />
            <stop offset="100%" stopColor={color} stopOpacity={0} />
          </linearGradient>
        </defs>
        <Area dataKey="v" stroke={color} strokeWidth={2} fill={`url(#${fillId})`} type="monotone" isAnimationActive={false} dot={false} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
