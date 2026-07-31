"use client";

import { useId } from "react";
import type { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Sparkline } from "@/components/charts/Sparkline";
import { MetricInfo } from "@/components/dashboard/MetricInfo";
import { INFO_SCOPE } from "@/lib/palette";

interface Props {
  icon: LucideIcon;
  label: string;
  value: string;
  help?: string;
  formula?: string;
  accent?: string;
  delta?: string;
  deltaPositive?: boolean;
  sparkline?: number[];
  sparklineColor?: string;
}

export function MetricCard({
  icon: Icon, label, value, help, formula, accent = INFO_SCOPE, delta, deltaPositive, sparkline, sparklineColor = "#2a78d6",
}: Props) {
  // A DOM-safe id, independent of label content - the label can contain
  // characters (apostrophes, parentheses, non-ASCII) that break an SVG
  // gradient id/url() reference if derived from raw text (regression:
  // French "Taux d'autosuffisance" broke the SSR sparkline this way).
  const gradientId = `spark-${useId()}`;
  return (
    <Card className="gap-2 py-4">
      <div className="flex items-center gap-1.5 px-4 text-sm text-muted-foreground">
        <Icon className="size-4" strokeWidth={2} />
        <span>{label}</span>
        {help && <MetricInfo icon={Icon} accent={accent} title={label} description={help} formula={formula} />}
      </div>
      <div className="flex items-baseline gap-2 px-4">
        <span className="text-2xl font-semibold tracking-tight text-foreground">{value}</span>
        {delta && (
          <span
            className={`rounded px-1.5 py-0.5 text-xs font-medium ${
              deltaPositive ? "bg-[#0ca30c]/10 text-[#0ca30c]" : "bg-[#d03b3b]/10 text-[#d03b3b]"
            }`}
          >
            {delta}
          </span>
        )}
      </div>
      {sparkline && sparkline.length > 1 && (
        <div className="px-2 -mt-1">
          <Sparkline values={sparkline} color={sparklineColor} fillId={gradientId} />
        </div>
      )}
    </Card>
  );
}
