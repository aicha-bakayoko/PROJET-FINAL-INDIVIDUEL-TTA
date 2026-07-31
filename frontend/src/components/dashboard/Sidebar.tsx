"use client";

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { CountryMultiSelect } from "./CountryMultiSelect";
import { DashboardFilters } from "./DashboardFilters";
import type { Entity, IndicatorOption, Lang } from "@/lib/types";
import { entityName, t } from "@/lib/i18n";

interface Props {
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  activeTab: string;
  indicators: IndicatorOption[];
  indicatorValue: string;
  onIndicatorChange: (value: string) => void;
  products: Entity[];
  productKey: string;
  onProductChange: (key: string) => void;
  countries: Entity[];
  countryKey: string;
  onCountryChange: (key: string) => void;
  compareKeys: string[];
  onCompareChange: (keys: string[]) => void;
  dashboardCountryKeys: string[];
  onDashboardCountryKeysChange: (keys: string[]) => void;
  dashboardProductKeys: string[];
  onDashboardProductKeysChange: (keys: string[]) => void;
  dashboardYearRange: [number, number];
  onDashboardYearRangeChange: (range: [number, number]) => void;
  yearMin: number;
  yearMax: number;
}

export function Sidebar({
  lang, onLangChange, activeTab, indicators, indicatorValue, onIndicatorChange,
  products, productKey, onProductChange, countries, countryKey, onCountryChange,
  compareKeys, onCompareChange,
  dashboardCountryKeys, onDashboardCountryKeysChange, dashboardProductKeys, onDashboardProductKeysChange,
  dashboardYearRange, onDashboardYearRangeChange, yearMin, yearMax,
}: Props) {
  const T = t(lang);

  const indicatorItems = Object.fromEntries(
    indicators.map((ind) => [
      `${ind.domain_key}::${ind.element_key}`,
      `${lang === "fr" ? ind.domain_label_fr : ind.domain_label_en} — ${lang === "fr" ? ind.element_label_fr : ind.element_label_en}`,
    ]),
  );
  const productItems = Object.fromEntries(products.map((p) => [p.key, entityName(p, lang)]));
  const countryItems = Object.fromEntries(countries.map((c) => [c.key, entityName(c, lang)]));

  return (
    <aside className="w-72 shrink-0 border-r border-sidebar-border bg-sidebar px-5 py-6 flex flex-col gap-6 overflow-y-auto">
      <div className="inline-flex w-fit rounded-lg border border-border bg-background p-0.5 text-sm">
        {(["en", "fr"] as Lang[]).map((l) => (
          <button
            key={l}
            onClick={() => onLangChange(l)}
            className={`rounded-md px-2.5 py-1 transition-colors ${
              lang === l ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            {l === "en" ? "English" : "Français"}
          </button>
        ))}
      </div>

      {activeTab === "dashboard" ? (
        <DashboardFilters
          lang={lang}
          indicators={indicators} indicatorValue={indicatorValue} onIndicatorChange={onIndicatorChange}
          countries={countries} countryKeys={dashboardCountryKeys} onCountryKeysChange={onDashboardCountryKeysChange}
          products={products} productKeys={dashboardProductKeys} onProductKeysChange={onDashboardProductKeysChange}
          yearRange={dashboardYearRange} onYearRangeChange={onDashboardYearRangeChange}
          yearMin={yearMin} yearMax={yearMax}
        />
      ) : (
        <>
          <div className="flex flex-col gap-3">
            <p className="text-sm font-semibold text-sidebar-foreground">{T.focus}</p>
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
            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-muted-foreground">{T.product}</label>
              <Select items={productItems} value={productKey} onValueChange={(v) => v && onProductChange(v)}>
                <SelectTrigger className="w-full"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {products.map((p) => (
                    <SelectItem key={p.key} value={p.key}>{entityName(p, lang)}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-muted-foreground">{T.country}</label>
              <Select items={countryItems} value={countryKey} onValueChange={(v) => v && onCountryChange(v)}>
                <SelectTrigger className="w-full"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {countries.map((c) => (
                    <SelectItem key={c.key} value={c.key}>{entityName(c, lang)}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {activeTab === "compare" && (
            <div className="flex flex-col gap-2">
              <p className="text-sm font-semibold text-sidebar-foreground">{T.compareSection}</p>
              <CountryMultiSelect
                countries={countries} value={compareKeys} onChange={onCompareChange}
                lang={lang} max={8} placeholder={T.compareCountries}
              />
            </div>
          )}
        </>
      )}
    </aside>
  );
}
