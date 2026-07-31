import { MUTED } from "@/lib/palette";

interface Entry {
  label: string;
  color: string;
  shape?: "line" | "square" | "circle";
}

// Recharts' auto-generated Legend reorders/reverses items in ComposedChart
// and multi-series BarChart/LineChart in this version - an explicit `content`
// render keeps the legend in the same order the series are declared/read.
export function orderedLegendContent(entries: Entry[]) {
  return () => (
    <ul className="flex flex-wrap items-center justify-center gap-4 text-[12.5px]" style={{ color: MUTED }}>
      {entries.map((e) => (
        <li key={e.label} className="flex items-center gap-1.5">
          {e.shape === "circle" ? (
            <span className="inline-block size-2.5 rounded-full" style={{ backgroundColor: e.color }} />
          ) : (
            <span className="inline-block h-2 w-3 rounded-sm" style={{ backgroundColor: e.color }} />
          )}
          {e.label}
        </li>
      ))}
    </ul>
  );
}
