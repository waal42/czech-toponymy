import "./styles.css";
import { formatInt, formatPct, t } from "./i18n";
import { CzechVectorMap } from "./map";
import {
  buildNormalizedNames,
  evaluateCustomRegex,
  evaluatePresetPattern,
  type EvalResult,
} from "./matcher";
import type {
  Lang,
  PatternEntry,
  PatternsPayload,
  PlacesDataset,
  RegionSort,
  RegionsGeoJSON,
  Scope,
} from "./types";

interface AppState {
  lang: Lang;
  theme: "dark" | "light";
  scope: Scope;
  regionSort: RegionSort;
  selectedPatternId: string | null;
  customRegex: string;
  caseInsensitive: boolean;
  ignoreDiacritics: boolean;
  selectedRegionIdx: number | null;
  resultsFilter: string;
  copiedToast: boolean;
}

async function bootstrap(): Promise<void> {
  const root = document.getElementById("app");
  if (!root) return;

  const params = new URLSearchParams(window.location.search);
  const urlLang = params.get("lang");
  const initialLang: Lang =
    urlLang === "en" || urlLang === "cs"
      ? urlLang
      : localStorage.getItem("cz-top-lang") === "cs"
        ? "cs"
        : "en";
  const initialTheme: "dark" | "light" =
    localStorage.getItem("cz-top-theme") === "light" ? "light" : "dark";
  document.documentElement.dataset.theme = initialTheme;
  document.documentElement.lang = initialLang;

  root.innerHTML = `<div class="loading-state">${t(initialLang, "loading")}</div>`;

  const fetchJson = async <T>(url: string): Promise<T> => {
    const resp = await fetch(url);
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status} loading ${url}`);
    }
    return resp.json() as Promise<T>;
  };

  let placesData: PlacesDataset;
  let regionsGeo: RegionsGeoJSON;
  let patternsData: PatternsPayload;
  try {
    [placesData, regionsGeo, patternsData] = await Promise.all([
      fetchJson<PlacesDataset>("./data/places.min.json"),
      fetchJson<RegionsGeoJSON>("./data/regions.geojson"),
      fetchJson<PatternsPayload>("./data/patterns.json"),
    ]);
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    root.innerHTML = `<div class="loading-state">Failed to load dataset: ${escapeHtml(msg)}</div>`;
    return;
  }

  const normalizedNames = buildNormalizedNames(placesData.places);
  const patternMap = new Map<string, PatternEntry>(
    patternsData.patterns.map((p) => [p.id, p]),
  );

  const qParam = params.get("q");
  const patParam = params.get("pattern");
  const scopeParam = params.get("scope");
  const initialScope: Scope =
    scopeParam === "municipalities" || scopeParam === "parts" ? scopeParam : "all";

  const state: AppState = {
    lang: initialLang,
    theme: initialTheme,
    scope: initialScope,
    regionSort: "share",
    selectedPatternId:
      qParam !== null
        ? null
        : patParam && patternMap.has(patParam)
          ? patParam
          : patternsData.patterns[0]?.id ?? null,
    customRegex: qParam ?? "",
    caseInsensitive: true,
    ignoreDiacritics: false,
    selectedRegionIdx: null,
    resultsFilter: "",
    copiedToast: false,
  };

  // Build static shell once so the vector map instance persists across UI updates
  root.innerHTML = `
    <div class="layout">
      <header class="topbar" id="topbar"></header>
      <main class="workspace">
        <aside class="sidebar" id="sidebar"></aside>
        <section class="map-column">
          <div class="active-banner" id="active-banner"></div>
          <div class="map-wrapper" id="map-wrapper"></div>
          <div class="map-footer" id="map-footer"></div>
        </section>
        <aside class="stats-panel" id="stats-panel"></aside>
      </main>
    </div>
  `;

  const topbarEl = document.getElementById("topbar")!;
  const sidebarEl = document.getElementById("sidebar")!;
  const bannerEl = document.getElementById("active-banner")!;
  const mapWrapperEl = document.getElementById("map-wrapper")!;
  const footerEl = document.getElementById("map-footer")!;
  const statsEl = document.getElementById("stats-panel")!;

  const vectorMap = new CzechVectorMap(
    mapWrapperEl,
    regionsGeo,
    placesData.regions,
    placesData.places,
    {
      onSelectRegion: (idx) => {
        state.selectedRegionIdx = idx;
        renderAll();
      },
    },
  );

  function syncUrl(): void {
    const u = new URL(window.location.href);
    u.searchParams.set("lang", state.lang);
    u.searchParams.set("scope", state.scope);
    if (state.selectedPatternId) {
      u.searchParams.set("pattern", state.selectedPatternId);
      u.searchParams.delete("q");
    } else {
      u.searchParams.delete("pattern");
      if (state.customRegex) u.searchParams.set("q", state.customRegex);
      else u.searchParams.delete("q");
    }
    window.history.replaceState(null, "", u.toString());
  }

  function evaluate(): EvalResult {
    const preset = state.selectedPatternId ? patternMap.get(state.selectedPatternId) : undefined;
    if (preset) {
      return evaluatePresetPattern(
        placesData.places,
        normalizedNames,
        placesData.regions,
        preset,
        {
          scope: state.scope,
          ignoreDiacritics: state.ignoreDiacritics,
          selectedRegionIdx: state.selectedRegionIdx,
        },
      );
    }
    return evaluateCustomRegex(
      placesData.places,
      normalizedNames,
      placesData.regions,
      state.customRegex,
      {
        scope: state.scope,
        caseInsensitive: state.caseInsensitive,
        ignoreDiacritics: state.ignoreDiacritics,
        selectedRegionIdx: state.selectedRegionIdx,
      },
    );
  }

  function renderTopbar(): void {
    topbarEl.innerHTML = `
      <div class="brand">
        <h1>${t(state.lang, "appTitle")}</h1>
        <p>${t(state.lang, "appSubtitle")}</p>
      </div>
      <div class="topbar-actions">
        <div class="segmented" role="group" aria-label="Language">
          <button type="button" data-lang="en" class="${state.lang === "en" ? "active" : ""}">EN</button>
          <button type="button" data-lang="cs" class="${state.lang === "cs" ? "active" : ""}">CZ</button>
        </div>
        <button type="button" class="btn" id="theme-toggle">
          ${state.theme === "dark" ? t(state.lang, "themeLight") : t(state.lang, "themeDark")}
        </button>
        <button type="button" class="btn" id="share-btn">
          ${state.copiedToast ? t(state.lang, "copied") : t(state.lang, "shareBtn")}
        </button>
        <a
          class="btn"
          href="https://github.com/waal42/czech-toponymy"
          target="_blank"
          rel="noopener noreferrer"
        >GitHub</a>
      </div>
    `;

    topbarEl.querySelectorAll<HTMLButtonElement>("[data-lang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = btn.dataset.lang as Lang;
        state.lang = next;
        localStorage.setItem("cz-top-lang", next);
        renderAll();
      });
    });

    topbarEl.querySelector("#theme-toggle")?.addEventListener("click", () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = state.theme;
      localStorage.setItem("cz-top-theme", state.theme);
      renderTopbar();
      vectorMap.drawCanvas();
    });

    topbarEl.querySelector("#share-btn")?.addEventListener("click", async () => {
      syncUrl();
      try {
        await navigator.clipboard.writeText(window.location.href);
        state.copiedToast = true;
        renderTopbar();
        window.setTimeout(() => {
          state.copiedToast = false;
          renderTopbar();
        }, 1800);
      } catch {
        // Clipboard permission unavailable
      }
    });
  }

  function renderSidebar(evalResult: EvalResult): void {
    const activeInputValue =
      state.selectedPatternId === null
        ? state.customRegex
        : patternMap.get(state.selectedPatternId)?.regex ?? "";

    const categoriesHtml = patternsData.categories
      .map((cat) => {
        const items = patternsData.patterns.filter((p) => p.category === cat.id);
        const buttons = items
          .map((p) => {
            const dotColor = p.color ?? p.series?.[0]?.color ?? "#38BDF8";
            const activeCls = state.selectedPatternId === p.id ? "active" : "";
            return `
              <button type="button" class="pattern-btn ${activeCls}" data-pattern="${p.id}" title="${escapeHtml(p[state.lang].title)}">
                <span class="pattern-dot" style="background:${dotColor}"></span>
                <span class="pattern-name">${escapeHtml(p[state.lang].title)}</span>
                <span class="pattern-count">${formatInt(p.count, state.lang)}</span>
              </button>
            `;
          })
          .join("");
        return `
          <div class="cat-group">
            <div class="cat-title">${escapeHtml(cat[state.lang].title)}</div>
            ${buttons}
          </div>
        `;
      })
      .join("");

    sidebarEl.innerHTML = `
      <div class="sidebar-section">
        <div class="section-label">${t(state.lang, "customMode")}</div>
        <input
          type="text"
          class="regex-input"
          id="regex-input"
          value="${escapeHtml(activeInputValue)}"
          placeholder="${escapeHtml(t(state.lang, "regexPlaceholder"))}"
          spellcheck="false"
        />
        ${
          evalResult.error
            ? `<div class="regex-error">${t(state.lang, "invalidRegex")}: ${escapeHtml(evalResult.error)}</div>`
            : ""
        }
        <div class="checkbox-row">
          <label>
            <input type="checkbox" id="chk-ci" ${state.caseInsensitive ? "checked" : ""} />
            <span>${t(state.lang, "caseInsensitive")}</span>
          </label>
          <label>
            <input type="checkbox" id="chk-dia" ${state.ignoreDiacritics ? "checked" : ""} />
            <span>${t(state.lang, "ignoreDiacritics")}</span>
          </label>
        </div>
        <div class="segmented scope-group">
          <button type="button" data-scope="all" class="${state.scope === "all" ? "active" : ""}">${t(state.lang, "scopeAll")}</button>
          <button type="button" data-scope="municipalities" class="${state.scope === "municipalities" ? "active" : ""}">${t(state.lang, "scopeMuni")}</button>
          <button type="button" data-scope="parts" class="${state.scope === "parts" ? "active" : ""}">${t(state.lang, "scopeParts")}</button>
        </div>
      </div>
      <div class="sidebar-section">
        <div class="section-label">${t(state.lang, "patternsHeading")}</div>
        ${categoriesHtml}
      </div>
    `;

    const regexInput = sidebarEl.querySelector<HTMLInputElement>("#regex-input");
    regexInput?.addEventListener("input", () => {
      state.selectedPatternId = null;
      state.customRegex = regexInput.value;
      const nextEval = evaluate();
      syncUrl();
      renderBanner(nextEval);
      renderStats(nextEval);
      vectorMap.update({
        matches: nextEval.matches,
        scope: state.scope,
        lang: state.lang,
        selectedRegionIdx: state.selectedRegionIdx,
        pingedIndex: null,
      });
      // Update active highlight on preset buttons without rebuilding input focus
      sidebarEl.querySelectorAll(".pattern-btn.active").forEach((el) => el.classList.remove("active"));
      const errEl = sidebarEl.querySelector(".regex-error");
      if (nextEval.error) {
        if (errEl) {
          errEl.textContent = `${t(state.lang, "invalidRegex")}: ${nextEval.error}`;
        } else {
          const div = document.createElement("div");
          div.className = "regex-error";
          div.textContent = `${t(state.lang, "invalidRegex")}: ${nextEval.error}`;
          regexInput.insertAdjacentElement("afterend", div);
        }
      } else {
        errEl?.remove();
      }
    });

    sidebarEl.querySelector<HTMLInputElement>("#chk-ci")?.addEventListener("change", (ev) => {
      state.caseInsensitive = (ev.target as HTMLInputElement).checked;
      renderAll();
    });
    sidebarEl.querySelector<HTMLInputElement>("#chk-dia")?.addEventListener("change", (ev) => {
      state.ignoreDiacritics = (ev.target as HTMLInputElement).checked;
      renderAll();
    });

    sidebarEl.querySelectorAll<HTMLButtonElement>("[data-scope]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.scope = btn.dataset.scope as Scope;
        renderAll();
      });
    });

    sidebarEl.querySelectorAll<HTMLButtonElement>("[data-pattern]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedPatternId = btn.dataset.pattern ?? null;
        state.customRegex = "";
        renderAll();
      });
    });
  }

  function renderBanner(evalResult: EvalResult): void {
    const preset = state.selectedPatternId ? patternMap.get(state.selectedPatternId) : undefined;
    const regionChip =
      state.selectedRegionIdx !== null
        ? `<button type="button" class="btn active" id="clear-region-btn">✕ ${escapeHtml(
            state.lang === "cs"
              ? placesData.regions[state.selectedRegionIdx].cs_short
              : placesData.regions[state.selectedRegionIdx].en,
          )}</button>`
        : "";

    if (preset) {
      const txt = preset[state.lang];
      const legendHtml = evalResult.seriesCounts
        ? `<div class="series-legend">${evalResult.seriesCounts
            .map(
              (s) => `
              <span class="legend-pill">
                <span class="pattern-dot" style="background:${s.color}"></span>
                <strong>${escapeHtml(state.lang === "cs" ? s.labelCs : s.labelEn)}</strong>
                <span>${formatInt(s.count, state.lang)}</span>
              </span>`,
            )
            .join("")}</div>`
        : "";
      bannerEl.innerHTML = `
        <div class="active-banner-top">
          <h2>${escapeHtml(txt.title)}</h2>
          ${regionChip}
        </div>
        <p class="desc">${escapeHtml(txt.short_desc)}</p>
        ${legendHtml}
        <div class="tip-box"><strong>${t(state.lang, "geoguessrTip")}:</strong> ${escapeHtml(txt.geoguessr_tip)}</div>
      `;
    } else {
      bannerEl.innerHTML = `
        <div class="active-banner-top">
          <h2>${t(state.lang, "customMode")}: <code>${escapeHtml(state.customRegex || "—")}</code></h2>
          ${regionChip}
        </div>
      `;
    }

    bannerEl.querySelector("#clear-region-btn")?.addEventListener("click", () => {
      state.selectedRegionIdx = null;
      renderAll();
    });
  }

  function renderStats(evalResult: EvalResult): void {
    const denominator =
      state.selectedRegionIdx !== null
        ? (evalResult.regionStats[state.selectedRegionIdx]?.regionTotal ?? evalResult.scopedCount)
        : evalResult.scopedCount;
    const share = denominator > 0 ? (evalResult.matches.length / denominator) * 100 : 0;

    const sortedRegions = [...evalResult.regionStats].sort((a, b) =>
      state.regionSort === "share"
        ? b.sharePct - a.sharePct || b.count - a.count
        : b.count - a.count || b.sharePct - a.sharePct,
    );
    const maxVal =
      state.regionSort === "share"
        ? Math.max(...sortedRegions.map((r) => r.sharePct), 0.1)
        : Math.max(...sortedRegions.map((r) => r.count), 1);

    const regionsHtml = sortedRegions
      .map((rs) => {
        const val = state.regionSort === "share" ? rs.sharePct : rs.count;
        const pctWidth = Math.max(0, Math.min(100, (val / maxVal) * 100));
        const label = state.lang === "cs" ? rs.region.cs_short : rs.region.en;
        const activeCls = state.selectedRegionIdx === rs.regionIdx ? "active" : "";
        return `
          <div class="region-row ${activeCls}" data-region="${rs.regionIdx}">
            <div class="region-row-top">
              <span>${escapeHtml(label)}</span>
              <span>${formatPct(rs.sharePct, state.lang)} (${formatInt(rs.count, state.lang)})</span>
            </div>
            <div class="region-bar-track">
              <div class="region-bar-fill" style="width:${pctWidth.toFixed(1)}%"></div>
            </div>
          </div>
        `;
      })
      .join("");

    const filterNorm = state.resultsFilter.trim().toLowerCase();
    const filteredMatches = filterNorm
      ? evalResult.matches.filter((m) => m.place[0].toLowerCase().includes(filterNorm))
      : evalResult.matches;
    const shown = filteredMatches.slice(0, 120);

    const listHtml = shown.length
      ? shown
          .map((m) => {
            const p = m.place;
            const reg = placesData.regions[p[3]];
            const regTag = state.lang === "cs" ? reg.cs_short : reg.code;
            const sub = p[4] === 0 && p[5] ? ` (${p[5]})` : "";
            return `
              <button type="button" class="result-item" data-place-idx="${m.index}">
                <span>${escapeHtml(p[0])}<span class="result-meta">${escapeHtml(sub)}</span></span>
                <span class="result-meta">${escapeHtml(regTag)}</span>
              </button>
            `;
          })
          .join("")
      : `<div class="result-meta">${t(state.lang, "noMatches")}</div>`;

    statsEl.innerHTML = `
      <div class="sidebar-section">
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-value">${formatInt(evalResult.matches.length, state.lang)}</div>
            <div class="kpi-label">${t(state.lang, "matches")} (${formatPct(share, state.lang)})</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-value">${formatInt(evalResult.municipalitiesCount, state.lang)} / ${formatInt(evalResult.partsCount, state.lang)}</div>
            <div class="kpi-label">${t(state.lang, "municipalities")} / ${t(state.lang, "parts")}</div>
          </div>
        </div>
      </div>

      <div class="sidebar-section">
        <div class="panel-header-row">
          <div class="section-label" style="margin:0">${t(state.lang, "topRegions")}</div>
          <div class="segmented">
            <button type="button" data-sort="share" class="${state.regionSort === "share" ? "active" : ""}">${t(state.lang, "sortShare")}</button>
            <button type="button" data-sort="count" class="${state.regionSort === "count" ? "active" : ""}">${t(state.lang, "sortCount")}</button>
          </div>
        </div>
        ${regionsHtml}
      </div>

      <div class="sidebar-section">
        <div class="section-label">${t(state.lang, "settlementsList")}</div>
        <input
          type="text"
          class="results-filter"
          id="results-filter"
          value="${escapeHtml(state.resultsFilter)}"
          placeholder="${escapeHtml(t(state.lang, "filterResults"))}"
        />
        ${
          filteredMatches.length > shown.length
            ? `<div class="result-meta" style="margin-bottom:0.4rem">${t(state.lang, "showingFirst")} ${shown.length} ${t(state.lang, "of")} ${formatInt(filteredMatches.length, state.lang)}</div>`
            : ""
        }
        <div class="results-list">${listHtml}</div>
      </div>
    `;

    statsEl.querySelectorAll<HTMLButtonElement>("[data-sort]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.regionSort = btn.dataset.sort as RegionSort;
        renderStats(evalResult);
      });
    });

    statsEl.querySelectorAll<HTMLElement>("[data-region]").forEach((row) => {
      row.addEventListener("click", () => {
        const idx = Number(row.dataset.region);
        state.selectedRegionIdx = state.selectedRegionIdx === idx ? null : idx;
        renderAll();
      });
    });

    const filterInput = statsEl.querySelector<HTMLInputElement>("#results-filter");
    filterInput?.addEventListener("input", () => {
      state.resultsFilter = filterInput.value;
      const cursor = filterInput.selectionStart ?? filterInput.value.length;
      renderStats(evalResult);
      const nextInput = statsEl.querySelector<HTMLInputElement>("#results-filter");
      nextInput?.focus();
      nextInput?.setSelectionRange(cursor, cursor);
    });

    statsEl.querySelectorAll<HTMLButtonElement>("[data-place-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        vectorMap.pingPlace(Number(btn.dataset.placeIdx));
      });
    });
  }

  function renderFooter(): void {
    footerEl.innerHTML = `
      <span>${t(state.lang, "footerSource")} • ${escapeHtml(placesData.meta.dataset_month)}</span>
      <span>${formatInt(placesData.meta.total, state.lang)} (${formatInt(placesData.meta.municipalities, state.lang)} + ${formatInt(placesData.meta.parts, state.lang)})</span>
    `;
  }

  function renderAll(): void {
    document.documentElement.lang = state.lang;
    document.title = t(state.lang, "pageTitle");
    const evalResult = evaluate();
    syncUrl();
    renderTopbar();
    renderSidebar(evalResult);
    renderBanner(evalResult);
    renderStats(evalResult);
    renderFooter();
    vectorMap.update({
      matches: evalResult.matches,
      scope: state.scope,
      lang: state.lang,
      selectedRegionIdx: state.selectedRegionIdx,
      pingedIndex: null,
    });
  }

  renderAll();
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

bootstrap();
