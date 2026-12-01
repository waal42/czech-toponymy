import type {
  CompactPlace,
  MatchedPlace,
  PatternEntry,
  RegionInfo,
  RegionStat,
  Scope,
} from "./types";

export function stripDiacritics(input: string): string {
  return input.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

export function matchesScope(place: CompactPlace, scope: Scope): boolean {
  if (scope === "municipalities") return place[4] === 1;
  if (scope === "parts") return place[4] === 0;
  return true;
}

export function buildNormalizedNames(places: CompactPlace[]): string[] {
  return places.map((p) => stripDiacritics(p[0]));
}

export interface EvalResult {
  matches: MatchedPlace[];
  scopedCount: number;
  municipalitiesCount: number;
  partsCount: number;
  regionStats: RegionStat[];
  seriesCounts?: { id: string; labelCs: string; labelEn: string; color: string; count: number }[];
  error?: string;
}

export function evaluateCustomRegex(
  places: CompactPlace[],
  normalizedNames: string[],
  regions: RegionInfo[],
  pattern: string,
  options: {
    scope: Scope;
    caseInsensitive: boolean;
    ignoreDiacritics: boolean;
    selectedRegionIdx: number | null;
    color?: string;
    excludeRegex?: string | null;
  },
): EvalResult {
  const accent = options.color ?? "#38BDF8";
  const regionTotals = computeRegionTotals(regions, options.scope);
  const scopedCount = regionTotals.reduce((a, b) => a + b, 0);

  if (!pattern.trim()) {
    return {
      matches: [],
      scopedCount,
      municipalitiesCount: 0,
      partsCount: 0,
      regionStats: buildRegionStats(regions, regionTotals, new Array(regions.length).fill(0)),
    };
  }

  let re: RegExp;
  let exclRe: RegExp | null = null;
  try {
    const flags = options.caseInsensitive ? "i" : "";
    const source = options.ignoreDiacritics ? stripDiacritics(pattern) : pattern;
    re = new RegExp(source, flags);
    if (options.excludeRegex) {
      const exclSrc = options.ignoreDiacritics
        ? stripDiacritics(options.excludeRegex)
        : options.excludeRegex;
      exclRe = new RegExp(exclSrc, flags);
    }
  } catch (err) {
    const rawMsg = err instanceof Error ? err.message : String(err);
    const cleanMsg = rawMsg.replace(/^Invalid regular expression:\s*/i, "");
    return {
      matches: [],
      scopedCount,
      municipalitiesCount: 0,
      partsCount: 0,
      regionStats: buildRegionStats(regions, regionTotals, new Array(regions.length).fill(0)),
      error: cleanMsg,
    };
  }

  const hitsByRegion = new Array<number>(regions.length).fill(0);
  const matches: MatchedPlace[] = [];
  let muniCount = 0;
  let partCount = 0;

  for (let i = 0; i < places.length; i++) {
    const place = places[i];
    if (!matchesScope(place, options.scope)) continue;
    const text = options.ignoreDiacritics ? normalizedNames[i] : place[0];
    if (!re.test(text)) continue;
    if (exclRe && exclRe.test(text)) continue;

    hitsByRegion[place[3]]++;
    if (options.selectedRegionIdx !== null && place[3] !== options.selectedRegionIdx) {
      continue;
    }
    matches.push({ index: i, place, color: accent });
    if (place[4] === 1) muniCount++;
    else partCount++;
  }

  return {
    matches,
    scopedCount,
    municipalitiesCount: muniCount,
    partsCount: partCount,
    regionStats: buildRegionStats(regions, regionTotals, hitsByRegion),
  };
}

export function evaluatePresetPattern(
  places: CompactPlace[],
  normalizedNames: string[],
  regions: RegionInfo[],
  preset: PatternEntry,
  options: {
    scope: Scope;
    ignoreDiacritics: boolean;
    selectedRegionIdx: number | null;
  },
): EvalResult {
  if (preset.type === "single") {
    return evaluateCustomRegex(places, normalizedNames, regions, preset.regex ?? "", {
      scope: options.scope,
      caseInsensitive: true,
      ignoreDiacritics: options.ignoreDiacritics,
      selectedRegionIdx: options.selectedRegionIdx,
      color: preset.color ?? "#38BDF8",
      excludeRegex: preset.exclude_regex,
    });
  }

  const regionTotals = computeRegionTotals(regions, options.scope);
  const scopedCount = regionTotals.reduce((a, b) => a + b, 0);
  const series = preset.series ?? [];
  const compiled = series.map((s) => ({
    ...s,
    re: new RegExp(options.ignoreDiacritics ? stripDiacritics(s.regex) : s.regex, "i"),
    excl: s.exclude_regex
      ? new RegExp(
          options.ignoreDiacritics ? stripDiacritics(s.exclude_regex) : s.exclude_regex,
          "i",
        )
      : null,
  }));

  const hitsByRegion = new Array<number>(regions.length).fill(0);
  const seriesCounts = compiled.map((s) => ({
    id: s.id,
    labelCs: s.label_cs,
    labelEn: s.label_en,
    color: s.color,
    count: 0,
  }));

  const matches: MatchedPlace[] = [];
  let muniCount = 0;
  let partCount = 0;

  for (let i = 0; i < places.length; i++) {
    const place = places[i];
    if (!matchesScope(place, options.scope)) continue;
    const text = options.ignoreDiacritics ? normalizedNames[i] : place[0];

    let matchedAny = false;
    for (let sIdx = 0; sIdx < compiled.length; sIdx++) {
      const s = compiled[sIdx];
      if (!s.re.test(text)) continue;
      if (s.excl && s.excl.test(text)) continue;

      seriesCounts[sIdx].count++;
      if (!matchedAny) {
        hitsByRegion[place[3]]++;
        matchedAny = true;
        if (options.selectedRegionIdx === null || place[3] === options.selectedRegionIdx) {
          matches.push({ index: i, place, color: s.color, seriesId: s.id });
          if (place[4] === 1) muniCount++;
          else partCount++;
        }
      }
    }
  }

  return {
    matches,
    scopedCount,
    municipalitiesCount: muniCount,
    partsCount: partCount,
    regionStats: buildRegionStats(regions, regionTotals, hitsByRegion),
    seriesCounts,
  };
}

function computeRegionTotals(regions: RegionInfo[], scope: Scope): number[] {
  return regions.map((r) => {
    if (scope === "municipalities") return r.muni_total;
    if (scope === "parts") return r.part_total;
    return r.total;
  });
}

function buildRegionStats(
  regions: RegionInfo[],
  regionTotals: number[],
  hitsByRegion: number[],
): RegionStat[] {
  return regions.map((region, idx) => {
    const regionTotal = regionTotals[idx] ?? 0;
    const count = hitsByRegion[idx] ?? 0;
    const sharePct = regionTotal > 0 ? (count / regionTotal) * 100 : 0;
    return { regionIdx: idx, region, count, regionTotal, sharePct };
  });
}
