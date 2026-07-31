import type { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";
import { MetricInfo } from "@/components/dashboard/MetricInfo";
import { INFO_SCOPE } from "@/lib/palette";

interface Info {
  icon: LucideIcon;
  accent?: string;
  description: string;
  formula?: string;
}

export function ChartCard({ title, info, children }: { title?: string; info?: Info; children: React.ReactNode }) {
  return (
    <Card className="p-5 gap-3">
      {title && (
        <div className="flex items-center gap-1.5">
          <h3 className="text-base font-bold text-foreground">{title}</h3>
          {info && (
            <MetricInfo
              icon={info.icon} accent={info.accent ?? INFO_SCOPE} title={title}
              description={info.description} formula={info.formula}
            />
          )}
        </div>
      )}
      {children}
    </Card>
  );
}
