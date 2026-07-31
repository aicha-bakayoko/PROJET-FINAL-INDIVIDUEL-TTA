"use client";

import { useMemo } from "react";
import { geoMercator, geoPath } from "d3-geo";
import type { FeatureCollection, Geometry } from "geojson";
import { loadAfricaFeatures } from "@/lib/geo";

interface Props {
  valueByCountry: Record<string, number>;
  labelByCountry: Record<string, string>;
  unit: string;
  selectedCountry?: string;
  onSelectCountry: (areaKey: string) => void;
  width?: number;
  height?: number;
}

// A 5-step sequential ramp in the same blue family as SEQUENTIAL_BLUE
// (lib/palette.ts) - light-to-dark, one hue, per the dataviz skill's
// "compare magnitude: sequential" rule.
const RAMP = ["#dceefe", "#a9d2fb", "#5fa8f5", "#2a78d6", "#0a4f9e"];
const NO_DATA_FILL = "#e5e7eb";

function colorFor(value: number, min: number, max: number): string {
  if (max === min) return RAMP[Math.floor(RAMP.length / 2)];
  const ratio = (value - min) / (max - min);
  const idx = Math.min(RAMP.length - 1, Math.floor(ratio * RAMP.length));
  return RAMP[idx];
}

export function AfricaMap({ valueByCountry, labelByCountry, unit, selectedCountry, onSelectCountry, width = 360, height = 380 }: Props) {
  const features = useMemo(() => loadAfricaFeatures(), []);

  const collection: FeatureCollection = useMemo(
    () => ({
      type: "FeatureCollection",
      features: features.map((f) => ({ type: "Feature", properties: {}, geometry: f.geometry })),
    }),
    [features],
  );

  const pathGen = useMemo(() => {
    const projection = geoMercator().fitSize([width, height], collection);
    return geoPath(projection);
  }, [collection, width, height]);

  const values = Object.values(valueByCountry).filter((v) => v != null && Number.isFinite(v));
  const min = values.length ? Math.min(...values) : 0;
  const max = values.length ? Math.max(...values) : 1;

  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="img">
      {features.map((f) => {
        const geom: Geometry = f.geometry;
        const d = pathGen({ type: "Feature", properties: {}, geometry: geom });
        if (!d) return null;
        const value = valueByCountry[f.areaKey];
        const isSelected = f.areaKey === selectedCountry;
        return (
          <path
            key={f.areaKey}
            d={d}
            fill={value != null ? colorFor(value, min, max) : NO_DATA_FILL}
            stroke={isSelected ? "#182642" : "white"}
            strokeWidth={isSelected ? 2.5 : 1}
            onClick={() => onSelectCountry(f.areaKey)}
            className="cursor-pointer transition-opacity hover:opacity-85"
          >
            <title>
              {labelByCountry[f.areaKey] ?? f.areaKey}
              {value != null ? `: ${value.toLocaleString()} ${unit}` : ""}
            </title>
          </path>
        );
      })}
    </svg>
  );
}
