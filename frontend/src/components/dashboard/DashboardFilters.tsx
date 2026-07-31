"use client";

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Slider } from "@/components/ui/slider";
import { CheckboxList } from "./CheckboxList";
import type { Entity, IndicatorOption, Lang } from "@/lib/types";
import { entityName, t } from "@/lib/i18n";

interface Props {
  lang: Lang;
  indicators: IndicatorOption[];
  indicatorValue: string;
  onIndicatorChange: (value: string) => void;
  countries: Entity[];
  countryKeys: string[];
  onCountryKeysChange: (keys: string[]) => void;
  products: Entity[];
  productKeys: string[];
  onProductKeysChange: (keys: string[]) => void;
  yearRange: [number, number];
  onYearRangeChange: (range: [number, number]) => void;
  yearMin: number;
  yearMax: number;
}

export function DashboardFilters({
  lang, indicators, indicatorValue, onIndicatorChange,
  countries, countryKeys, onCountryKeysChange, products, productKeys, onProductKeysChange,
  yearRange, onYearRangeChange, yearMin, yearMax,
}: Props) {
  const T = t(lang);

  const indicatorItems = Object.fromEntries(
    indicators.map((ind) => [
      `${ind.domain_key}::${ind.element_key}`,
      `${lang === "fr" ? ind.domain_label_fr : ind.domain_label_en} — ${lang === "fr" ? ind.element_label_fr : ind.element_label_en}`,
    ]),
  );

  return (
    <div className="flex flex-col gap-5">
      <p className="text-sm font-semibold text-sidebar-foreground">{T.filters}</p>

      <div className="flex flex-col gap-1.5">
        <label className="text-xs text-muted-foreground">{T.indicator}</label>
        <Select items={indicatorItems} value={indicatorValue} onValueChange={(v) => v && onIndicatorChange(v)}>
          <SelectTrigger className="w-full"><SelectValue /></SelectTrigger>
          <SelectContent>
            {indicators.map((ind) => {
              const value = `${ind.domain_key}::${ind.element_key}`;
              return (
                <SelectItem key={value} value={value}>
                  {(lang === "fr" ? ind.domain_label_fr : ind.domain_label_en)} — {(lang === "fr" ? ind.element_label_fr : ind.element_label_en)}
                </SelectItem>
              );
            })}
          </SelectContent>
        </Select>
      </div>

      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <label>{T.year}</label>
          <span className="font-medium text-foreground">{yearRange[0]}–{yearRange[1]}</span>
        </div>
        <Slider
          min={yearMin} max={yearMax} step={1}
          value={yearRange}
          onValueChange={(v) => Array.isArray(v) && v.length === 2 && onYearRangeChange([v[0], v[1]])}
        />
      </div>

      <div>
        <p className="mb-1.5 text-xs text-muted-foreground">{T.country}</p>
        <CheckboxList
          items={countries.map((c) => ({ key: c.key, label: entityName(c, lang) }))}
          selected={countryKeys} onChange={onCountryKeysChange}
          selectAllLabel={T.selectAll} clearLabel={T.clear}
        />
      </div>

      <div>
        <p className="mb-1.5 text-xs text-muted-foreground">{T.product}</p>
        <CheckboxList
          items={products.map((p) => ({ key: p.key, label: entityName(p, lang) }))}
          selected={productKeys} onChange={onProductKeysChange}
          selectAllLabel={T.selectAll} clearLabel={T.clear}
        />
      </div>
    </div>
  );
}
