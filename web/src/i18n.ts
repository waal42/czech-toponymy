import type { Lang } from "./types";

const STRINGS = {
  en: {
    pageTitle: "Czech Toponymy Explorer — GeoGuessr",
    appTitle: "Czech Toponymy Explorer",
    appSubtitle: "GeoGuessr regionguessing • Official ČÚZK RÚIAN open data",
    regexPlaceholder: "Regex, e.g. Lhota|ice$",
    caseInsensitive: "Case-insensitive (i)",
    ignoreDiacritics: "Ignore diacritics (háčky/čárky)",
    scopeAll: "All",
    scopeMuni: "Municipalities",
    scopeParts: "Parts",
    patternsHeading: "Curated Patterns",
    customMode: "Custom Regex",
    shareBtn: "Copy link",
    copied: "Link copied!",
    clearRegion: "Clear region filter",
    matches: "Matches",
    ofTotal: "of scope",
    municipalities: "Municipalities",
    parts: "Parts",
    topRegions: "Regions",
    sortShare: "% in region",
    sortCount: "Count",
    settlementsList: "Matched Settlements",
    filterResults: "Filter matches...",
    showingFirst: "Showing first",
    of: "of",
    noMatches: "No settlements match this pattern.",
    invalidRegex: "Invalid regex",
    geoguessrTip: "GeoGuessr tip",
    partOf: "part of",
    municipalityTag: "Municipality",
    partTag: "Part",
    footerSource: "Data: ČÚZK RÚIAN (CC-BY 4.0)",
    loading: "Loading Czechia dataset...",
    themeDark: "Dark",
    themeLight: "Light",
  },
  cs: {
    pageTitle: "Česká toponymie — GeoGuessr",
    appTitle: "Česká toponymie",
    appSubtitle: "GeoGuessr regionguessing • Oficiální otevřená data ČÚZK RÚIAN",
    regexPlaceholder: "Regex, např. Lhota|ice$",
    caseInsensitive: "Nerozlišovat velikost (i)",
    ignoreDiacritics: "Ignorovat diakritiku",
    scopeAll: "Vše",
    scopeMuni: "Obce",
    scopeParts: "Části",
    patternsHeading: "Připravené vzory",
    customMode: "Vlastní regex",
    shareBtn: "Sdílet odkaz",
    copied: "Zkopírováno!",
    clearRegion: "Zrušit filtr kraje",
    matches: "Shod",
    ofTotal: "z výběru",
    municipalities: "Obce",
    parts: "Části obcí",
    topRegions: "Kraje",
    sortShare: "% v kraji",
    sortCount: "Počet",
    settlementsList: "Nalezená sídla",
    filterResults: "Filtrovat výsledky...",
    showingFirst: "Zobrazeno prvních",
    of: "z",
    noMatches: "Tomuto vzoru neodpovídá žádné sídlo.",
    invalidRegex: "Neplatný regex",
    geoguessrTip: "GeoGuessr tip",
    partOf: "část obce",
    municipalityTag: "Obec",
    partTag: "Část obce",
    footerSource: "Zdroj: ČÚZK RÚIAN (CC-BY 4.0)",
    loading: "Načítám data ČR...",
    themeDark: "Tmavý",
    themeLight: "Světlý",
  },
} as const;

export type StringKey = keyof (typeof STRINGS)["en"];

export function t(lang: Lang, key: StringKey): string {
  return STRINGS[lang][key];
}

export function formatInt(n: number, lang: Lang): string {
  return new Intl.NumberFormat(lang === "cs" ? "cs-CZ" : "en-US").format(n);
}

export function formatPct(val: number, lang: Lang): string {
  const num = new Intl.NumberFormat(lang === "cs" ? "cs-CZ" : "en-US", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  }).format(val);
  return lang === "cs" ? `${num} %` : `${num}%`;
}
