import { feature } from "topojson-client";
import type { Topology, GeometryCollection } from "topojson-specification";
import type { FeatureCollection, Geometry } from "geojson";
import worldTopology from "world-atlas/countries-110m.json";

// ISO-3166-1 numeric codes for the 15 countries in config/countries.yaml -
// static reference data, so it lives here rather than round-tripping to the
// Python backend just to label a map.
export const COUNTRY_ISO_NUMERIC: Record<string, string> = {
  nigeria: "566",
  ethiopia: "231",
  egypt: "818",
  south_africa: "710",
  kenya: "404",
  tanzania: "834",
  morocco: "504",
  algeria: "012",
  ghana: "288",
  uganda: "800",
  mozambique: "508",
  cameroon: "120",
  cote_divoire: "384",
  senegal: "686",
  mali: "466",
};

const ISO_TO_AREA_KEY: Record<string, string> = Object.fromEntries(
  Object.entries(COUNTRY_ISO_NUMERIC).map(([key, iso]) => [iso, key]),
);

export interface AfricaCountryFeature {
  areaKey: string;
  geometry: Geometry;
}

let cached: AfricaCountryFeature[] | null = null;

export function loadAfricaFeatures(): AfricaCountryFeature[] {
  if (cached) return cached;
  const topology = worldTopology as unknown as Topology;
  const collection = feature(
    topology,
    topology.objects.countries as GeometryCollection,
  ) as unknown as FeatureCollection;

  cached = collection.features
    .map((f) => ({ areaKey: ISO_TO_AREA_KEY[String(f.id)], geometry: f.geometry }))
    .filter((f): f is AfricaCountryFeature => !!f.areaKey);
  return cached;
}
