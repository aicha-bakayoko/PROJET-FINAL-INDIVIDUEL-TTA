"use client";

import type { LucideIcon } from "lucide-react";
import { Info } from "lucide-react";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

interface Props {
  icon: LucideIcon;
  accent: string;
  title: string;
  description: string;
  formula?: string;
}

export function MetricInfo({ icon: Icon, accent, title, description, formula }: Props) {
  return (
    <Popover>
      <PopoverTrigger
        render={
          <button
            type="button"
            aria-label={`About ${title}`}
            className="inline-flex size-4 shrink-0 items-center justify-center rounded-full text-muted-foreground/70 transition-colors hover:text-foreground"
          >
            <Info className="size-3.5" />
          </button>
        }
      />
      <PopoverContent align="start" className="w-80 overflow-hidden p-0">
        <div className="flex items-start gap-3 p-4">
          <div
            className="flex size-10 shrink-0 items-center justify-center rounded-full"
            style={{ backgroundColor: `${accent}1f`, color: accent }}
          >
            <Icon className="size-5" strokeWidth={2} />
          </div>
          <div className="flex min-w-0 flex-col gap-1 pt-0.5">
            <h4 className="text-sm font-semibold text-foreground">{title}</h4>
            <p className="text-xs leading-relaxed text-muted-foreground">{description}</p>
            {formula && (
              <code className="mt-1 block rounded bg-muted px-2 py-1 font-mono text-[11px] text-foreground/80">
                {formula}
              </code>
            )}
          </div>
        </div>
      </PopoverContent>
    </Popover>
  );
}
