import type { FeatureCollection, MultiPolygon, Polygon } from "geojson";

export type Lang = "en" | "cs";
export type Scope = "all" | "municipalities" | "parts";
export type RegionSort = "share" | "count";

export interface RegionInfo {
  id: number;
  code: string;
  cs: string;
  cs_short: string;
  en: string;
  total: number;
  muni_total: number;
  part_total: number;
}

/** [name, lat, lon, regionIdx, isMuni (0|1), parentMunicipalityNameOrNull] */
export type CompactPlace = [string, number, number, number, 0 | 1, string | null];

export interface PlacesDataset {
  meta: {
    dataset_month: string;
    total: number;
    municipalities: number;
    parts: number;
  };
  regions: RegionInfo[];
  places: CompactPlace[];
}

export interface LocalizedText {
  title: string;
  short_desc: string;
  geoguessr_tip: string;
}

export interface PatternSeries {
  id: string;
  label_cs: string;
  label_en: string;
  regex: string;
  exclude_regex?: string | null;
  color: string;
}

export interface PatternEntry {
  id: string;
  category: string;
  type: "single" | "comparative";
  scope: Scope;
  regex?: string;
  exclude_regex?: string | null;
  color?: string;
  series?: PatternSeries[];
  en: LocalizedText;
  cs: LocalizedText;
  count: number;
}

export interface CategoryEntry {
  id: string;
  en: { title: string; description: string };
  cs: { title: string; description: string };
}

export interface PatternsPayload {
  categories: CategoryEntry[];
  patterns: PatternEntry[];
}

export interface RegionGeoProperties {
  vusc_code: number;
  idx: number;
  code: string;
  cs: string;
  cs_short: string;
  en: string;
}

export type RegionsGeoJSON = FeatureCollection<Polygon | MultiPolygon, RegionGeoProperties>;

export interface MatchedPlace {
  index: number;
  place: CompactPlace;
  color: string;
  seriesId?: string;
}

export interface RegionStat {
  regionIdx: number;
  region: RegionInfo;
  count: number;
  regionTotal: number;
  sharePct: number;
}
