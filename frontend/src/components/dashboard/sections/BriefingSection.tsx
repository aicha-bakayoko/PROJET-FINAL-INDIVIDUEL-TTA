"use client";

import { MemoPanel } from "@/components/dashboard/MemoPanel";
import type { Lang } from "@/lib/types";

interface Props {
  lang: Lang;
  domain: string;
  area: string;
  item: string;
  element: string;
  shock: { year: number; pct: number } | null;
}

export function BriefingSection({ lang, domain, area, item, element, shock }: Props) {
  return <MemoPanel lang={lang} domain={domain} area={area} item={item} element={element} shock={shock} />;
}
