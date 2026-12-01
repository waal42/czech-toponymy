import { geoMercator, geoPath, type GeoProjection } from "d3-geo";
import { t } from "./i18n";
import { matchesScope } from "./matcher";
import type {
  CompactPlace,
  Lang,
  MatchedPlace,
  RegionInfo,
  RegionsGeoJSON,
  Scope,
} from "./types";

export interface MapCallbacks {
  onSelectRegion: (regionIdx: number | null) => void;
}

export class CzechVectorMap {
  private container: HTMLElement;
  private svg: SVGSVGElement;
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private tooltip: HTMLDivElement;

  private regionsGeo: RegionsGeoJSON;
  private regions: RegionInfo[];
  private places: CompactPlace[];
  private callbacks: MapCallbacks;

  private width = 800;
  private height = 480;
  private projection: GeoProjection = geoMercator();
  private projectedXY: Float32Array;

  private currentMatches: MatchedPlace[] = [];
  private currentScope: Scope = "all";
  private currentLang: Lang = "en";
  private selectedRegionIdx: number | null = null;
  private hoveredRegionIdx: number | null = null;
  private pingedIndex: number | null = null;

  private regionPaths: Map<number, SVGPathElement> = new Map();
  private resizeObserver: ResizeObserver;

  constructor(
    container: HTMLElement,
    regionsGeo: RegionsGeoJSON,
    regions: RegionInfo[],
    places: CompactPlace[],
    callbacks: MapCallbacks,
  ) {
    this.container = container;
    this.regionsGeo = regionsGeo;
    this.regions = regions;
    this.places = places;
    this.callbacks = callbacks;
    this.projectedXY = new Float32Array(places.length * 2);

    this.container.innerHTML = "";
    this.container.classList.add("map-stage");

    this.svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    this.svg.classList.add("map-svg");
    this.container.appendChild(this.svg);

    this.canvas = document.createElement("canvas");
    this.canvas.classList.add("map-canvas");
    this.container.appendChild(this.canvas);
    const ctx = this.canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas 2D context unavailable");
    this.ctx = ctx;

    this.tooltip = document.createElement("div");
    this.tooltip.className = "map-tooltip hidden";
    this.container.appendChild(this.tooltip);

    this.buildRegionPaths();
    this.bindEvents();

    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(this.container);
    this.resize();
  }

  private buildRegionPaths(): void {
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    this.svg.appendChild(g);

    for (const feat of this.regionsGeo.features) {
      const idx = feat.properties.idx;
      const pathEl = document.createElementNS("http://www.w3.org/2000/svg", "path");
      pathEl.classList.add("region-path");
      pathEl.dataset.idx = String(idx);
      pathEl.addEventListener("mouseenter", () => {
        this.hoveredRegionIdx = idx;
        this.updateRegionStyles();
      });
      pathEl.addEventListener("mouseleave", () => {
        if (this.hoveredRegionIdx === idx) {
          this.hoveredRegionIdx = null;
          this.updateRegionStyles();
        }
      });
      pathEl.addEventListener("click", () => {
        const next = this.selectedRegionIdx === idx ? null : idx;
        this.callbacks.onSelectRegion(next);
      });
      g.appendChild(pathEl);
      this.regionPaths.set(idx, pathEl);
    }
  }

  private bindEvents(): void {
    this.container.addEventListener("mousemove", (ev) => this.handlePointerMove(ev));
    this.container.addEventListener("mouseleave", () => {
      this.tooltip.classList.add("hidden");
    });
  }

  public resize(): void {
    const rect = this.container.getBoundingClientRect();
    const w = Math.max(300, Math.floor(rect.width));
    const h = Math.max(260, Math.floor(rect.height));
    if (w === this.width && h === this.height && this.projectedXY[0] !== 0) {
      return;
    }
    this.width = w;
    this.height = h;

    const pad = Math.min(w, h) * 0.055;
    this.projection = geoMercator().fitExtent(
      [
        [pad, pad],
        [w - pad, h - pad],
      ],
      this.regionsGeo,
    );

    this.svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    const pathGen = geoPath(this.projection);
    for (const feat of this.regionsGeo.features) {
      const el = this.regionPaths.get(feat.properties.idx);
      if (el) {
        el.setAttribute("d", pathGen(feat) ?? "");
      }
    }

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.width = Math.round(w * dpr);
    this.canvas.height = Math.round(h * dpr);
    this.canvas.style.width = `${w}px`;
    this.canvas.style.height = `${h}px`;
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    for (let i = 0; i < this.places.length; i++) {
      const p = this.places[i];
      const pt = this.projection([p[2], p[1]]);
      if (pt) {
        this.projectedXY[i * 2] = pt[0];
        this.projectedXY[i * 2 + 1] = pt[1];
      }
    }

    this.drawCanvas();
  }

  public update(params: {
    matches: MatchedPlace[];
    scope: Scope;
    lang: Lang;
    selectedRegionIdx: number | null;
    pingedIndex?: number | null;
  }): void {
    this.currentMatches = params.matches;
    this.currentScope = params.scope;
    this.currentLang = params.lang;
    this.selectedRegionIdx = params.selectedRegionIdx;
    if (params.pingedIndex !== undefined) {
      this.pingedIndex = params.pingedIndex;
    }
    this.updateRegionStyles();
    this.drawCanvas();
  }

  public pingPlace(index: number | null): void {
    this.pingedIndex = index;
    this.drawCanvas();
  }

  private updateRegionStyles(): void {
    for (const [idx, el] of this.regionPaths) {
      el.classList.toggle("is-selected", this.selectedRegionIdx === idx);
      el.classList.toggle("is-hovered", this.hoveredRegionIdx === idx);
      el.classList.toggle(
        "is-dimmed",
        this.selectedRegionIdx !== null && this.selectedRegionIdx !== idx,
      );
    }
  }

  public drawCanvas(): void {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.width, this.height);

    const isLight = document.documentElement.dataset.theme === "light";
    const contextColor = isLight ? "rgba(100, 116, 139, 0.22)" : "rgba(148, 163, 184, 0.16)";

    // 1. Background context settlements
    ctx.fillStyle = contextColor;
    ctx.beginPath();
    for (let i = 0; i < this.places.length; i++) {
      const p = this.places[i];
      if (!matchesScope(p, this.currentScope)) continue;
      if (this.selectedRegionIdx !== null && p[3] !== this.selectedRegionIdx) continue;
      const x = this.projectedXY[i * 2];
      const y = this.projectedXY[i * 2 + 1];
      ctx.moveTo(x + 1.1, y);
      ctx.arc(x, y, 1.1, 0, Math.PI * 2);
    }
    ctx.fill();

    // 2. Matched settlements (glow + crisp core)
    const sparse = this.currentMatches.length < 60;
    const glowR = sparse ? 7.5 : 4.8;
    const coreR = sparse ? 3.5 : 2.3;

    // Group by color to minimize canvas state changes
    const byColor = new Map<string, MatchedPlace[]>();
    for (const m of this.currentMatches) {
      const list = byColor.get(m.color);
      if (list) list.push(m);
      else byColor.set(m.color, [m]);
    }

    for (const [color, items] of byColor) {
      ctx.save();
      ctx.fillStyle = color;
      ctx.globalAlpha = isLight ? 0.16 : 0.2;
      ctx.beginPath();
      for (const m of items) {
        const x = this.projectedXY[m.index * 2];
        const y = this.projectedXY[m.index * 2 + 1];
        ctx.moveTo(x + glowR, y);
        ctx.arc(x, y, glowR, 0, Math.PI * 2);
      }
      ctx.fill();

      ctx.globalAlpha = 0.94;
      ctx.beginPath();
      for (const m of items) {
        const x = this.projectedXY[m.index * 2];
        const y = this.projectedXY[m.index * 2 + 1];
        ctx.moveTo(x + coreR, y);
        ctx.arc(x, y, coreR, 0, Math.PI * 2);
      }
      ctx.fill();
      ctx.restore();
    }

    // 3. Pinged / highlighted place ring
    if (this.pingedIndex !== null) {
      const x = this.projectedXY[this.pingedIndex * 2];
      const y = this.projectedXY[this.pingedIndex * 2 + 1];
      ctx.save();
      ctx.strokeStyle = isLight ? "#0F172A" : "#F8FAFC";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.arc(x, y, 8.5, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }

  private handlePointerMove(ev: MouseEvent): void {
    const rect = this.container.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const my = ev.clientY - rect.top;

    // Find closest matched settlement within 11px
    let best: MatchedPlace | null = null;
    let bestDistSq = 121;
    for (const m of this.currentMatches) {
      const x = this.projectedXY[m.index * 2];
      const y = this.projectedXY[m.index * 2 + 1];
      const dx = x - mx;
      const dy = y - my;
      const d2 = dx * dx + dy * dy;
      if (d2 < bestDistSq) {
        bestDistSq = d2;
        best = m;
      }
    }

    if (best) {
      const p = best.place;
      const reg = this.regions[p[3]];
      const isMuni = p[4] === 1;
      const kindLabel = isMuni
        ? t(this.currentLang, "municipalityTag")
        : `${t(this.currentLang, "partOf")} ${p[5] ?? ""}`;
      const regLabel =
        this.currentLang === "cs" ? reg.cs : `${reg.en} (${reg.cs_short})`;

      this.tooltip.innerHTML = `
        <div class="tt-title">${escapeHtml(p[0])}</div>
        <div class="tt-sub">${escapeHtml(kindLabel)}</div>
        <div class="tt-reg">${escapeHtml(regLabel)}</div>
      `;
      this.positionTooltip(mx, my);
      this.tooltip.classList.remove("hidden");
      return;
    }

    if (this.hoveredRegionIdx !== null) {
      const reg = this.regions[this.hoveredRegionIdx];
      const regLabel =
        this.currentLang === "cs" ? reg.cs : `${reg.en} (${reg.cs})`;
      this.tooltip.innerHTML = `<div class="tt-title">${escapeHtml(regLabel)}</div>`;
      this.positionTooltip(mx, my);
      this.tooltip.classList.remove("hidden");
      return;
    }

    this.tooltip.classList.add("hidden");
  }

  private positionTooltip(mx: number, my: number): void {
    const flipX = mx > this.width - 210;
    const flipY = my < 70;
    this.tooltip.style.left = `${flipX ? mx - 14 : mx + 14}px`;
    this.tooltip.style.top = `${flipY ? my + 16 : my - 12}px`;
    this.tooltip.style.transform = `${flipX ? "translateX(-100%)" : "translateX(0)"} ${
      flipY ? "translateY(0)" : "translateY(-100%)"
    }`;
  }

  public destroy(): void {
    this.resizeObserver.disconnect();
  }
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
