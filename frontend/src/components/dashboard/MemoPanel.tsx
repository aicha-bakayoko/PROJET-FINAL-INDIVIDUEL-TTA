"use client";

import { useId, useState } from "react";
import { AlertTriangle, CheckCircle2, FileText } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { ChartCard } from "@/components/dashboard/ChartCard";
import { api } from "@/lib/api";
import type { BriefingResponse, Lang } from "@/lib/types";
import { t } from "@/lib/i18n";

interface Props {
  lang: Lang;
  domain: string;
  area: string;
  item: string;
  element: string;
  shock: { year: number; pct: number } | null;
  defaultIncludeShock?: boolean;
}

export function MemoPanel({ lang, domain, area, item, element, shock, defaultIncludeShock = false }: Props) {
  const T = t(lang);
  const checkboxId = useId();
  const [includeShock, setIncludeShock] = useState(defaultIncludeShock);
  const [briefing, setBriefing] = useState<BriefingResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleGenerate() {
    setIsLoading(true);
    try {
      const useShock = includeShock && shock != null;
      const result = await api.briefing(
        domain, area, item, element,
        useShock ? shock!.pct : undefined, useShock ? shock!.year : undefined,
      );
      setBriefing(result);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-5">
      {shock != null && (
        <div className="flex items-center gap-2">
          <Checkbox id={checkboxId} checked={includeShock} onCheckedChange={(v) => setIncludeShock(!!v)} />
          <label htmlFor={checkboxId} className="text-sm text-muted-foreground">{T.includeShock}</label>
        </div>
      )}
      <Button onClick={handleGenerate} disabled={isLoading} className="w-fit gap-2">
        <FileText className="size-4" />
        {isLoading ? "…" : T.generateMemo}
      </Button>

      {briefing && (
        <>
          <ChartCard>
            <div className="prose prose-sm max-w-none whitespace-pre-wrap text-foreground [&_h1]:text-2xl [&_h1]:font-extrabold [&_h2]:mt-4 [&_h2]:text-lg [&_h2]:font-bold">
              <Markdown text={briefing.text} />
            </div>
          </ChartCard>
          {briefing.llm_error && (
            <div className="flex items-start gap-2 rounded-lg border border-[#eda100]/30 bg-[#eda100]/10 px-4 py-3 text-sm text-[#8a6216]">
              <AlertTriangle className="size-4 shrink-0 translate-y-0.5" />
              <span><strong>{T.llmUnavailablePrefix}:</strong> {briefing.llm_error} — {T.llmUnavailableFallbackNote}</span>
            </div>
          )}
          {briefing.fidelity_score >= 0.99 ? (
            <div className="flex items-center gap-2 rounded-lg border border-[#0ca30c]/30 bg-[#0ca30c]/10 px-4 py-3 text-sm text-[#0ca30c]">
              <CheckCircle2 className="size-4" />
              {T.faithfulness}: {(briefing.fidelity_score * 100).toFixed(0)}% ({briefing.source})
            </div>
          ) : (
            <div className="flex items-start gap-2 rounded-lg border border-[#eda100]/30 bg-[#eda100]/10 px-4 py-3 text-sm text-[#8a6216]">
              <AlertTriangle className="size-4 shrink-0 translate-y-0.5" />
              <span>
                {T.faithfulness}: {(briefing.fidelity_score * 100).toFixed(0)}% ({briefing.source}) — {T.untraceableFigures}:{" "}
                {briefing.untraceable.join(", ") || T.none}
              </span>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function Markdown({ text }: { text: string }) {
  const lines = text.split("\n");
  return (
    <>
      {lines.map((line, i) => {
        if (line.startsWith("# ")) return <h1 key={i}>{line.slice(2)}</h1>;
        if (line.startsWith("## ")) return <h2 key={i}>{line.slice(3)}</h2>;
        if (line.startsWith("- ")) return <li key={i} className="ml-4 list-disc text-sm">{line.slice(2)}</li>;
        if (line.trim() === "") return <div key={i} className="h-1" />;
        return <p key={i} className="text-sm">{line}</p>;
      })}
    </>
  );
}
