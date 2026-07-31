"use client";

import { Database, Sprout } from "lucide-react";
import type { Lang } from "@/lib/types";
import { t } from "@/lib/i18n";

interface Props {
  lang: Lang;
  yearStart: number;
  yearEnd: number;
}

export function Header({ lang, yearStart, yearEnd }: Props) {
  const T = t(lang);
  return (
    <div className="bg-primary px-8 py-5 text-primary-foreground">
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-2.5">
          <Sprout className="size-6" />
          <div>
            <h1 className="text-xl font-bold tracking-tight">{T.title}</h1>
            <p className="text-xs text-white/80">{T.subtitle}</p>
          </div>
        </div>
        <div className="flex items-center gap-1.5 whitespace-nowrap rounded-full bg-white/15 px-3 py-1.5 text-xs font-medium">
          <Database className="size-3.5" />
          FAOSTAT · {yearStart}–{yearEnd}
        </div>
      </div>
    </div>
  );
}
