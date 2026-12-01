"""Dark Slate cartographic PNG map renderer with Czech in-map labels."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry.polygon import orient

from cz_toponymy.matcher import (
    compute_all_stats,
    filter_scope,
    load_patterns_config,
    match_regex,
)
from cz_toponymy.paths import ASSETS_MAPS_DIR, DATA_PROCESSED_DIR

matplotlib.use("Agg")

# Dark Slate palette
BG_COLOR = "#0F172A"
PANEL_COLOR = "#1E293B"
LAND_COLOR = "#1E293B"
REGION_EDGE = "#334155"
STATE_EDGE = "#64748B"
CONTEXT_DOT = "#64748B"
TEXT_PRIMARY = "#F8FAFC"
TEXT_SECONDARY = "#94A3B8"
TEXT_MUTED = "#64748B"
DEFAULT_ACCENT = "#38BDF8"


def _fmt_int_cs(n: int) -> str:
    return f"{n:,}".replace(",", "\u00a0")


def _fmt_pct_cs(val: float) -> str:
    return f"{val:.1f} %".replace(".", ",")


def _ring_path(coords: list[tuple[float, float]]) -> MplPath:
    pts = np.asarray(coords, dtype=float)
    codes = np.full(len(pts), MplPath.LINETO, dtype=MplPath.code_type)
    codes[0] = MplPath.MOVETO
    codes[-1] = MplPath.CLOSEPOLY
    return MplPath(pts, codes)


def _polygon_to_patch(rings: list[list[list[float]]]) -> PathPatch:
    """Build a PathPatch preserving interior holes (e.g. Prague inside Central Bohemia)."""
    poly = orient(ShapelyPolygon(rings[0], rings[1:]), sign=1.0)
    paths = [_ring_path(list(poly.exterior.coords))]
    for interior in poly.interiors:
        paths.append(_ring_path(list(interior.coords)))
    return PathPatch(MplPath.make_compound_path(*paths))


def _geojson_to_patches(geojson_path: Path) -> list[PathPatch]:
    data = json.loads(geojson_path.read_text(encoding="utf-8"))
    patches: list[PathPatch] = []
    for feat in data["features"]:
        geom = feat["geometry"]
        gtype = geom["type"]
        if gtype == "Polygon":
            patches.append(_polygon_to_patch(geom["coordinates"]))
        elif gtype == "MultiPolygon":
            for poly in geom["coordinates"]:
                patches.append(_polygon_to_patch(poly))
    return patches


def _draw_base_map(
    ax: plt.Axes,
    region_patches: list[PathPatch],
    state_patches: list[PathPatch],
    scoped_df: pd.DataFrame,
) -> None:
    ax.set_facecolor(BG_COLOR)

    reg_col = PatchCollection(
        region_patches,
        facecolor=LAND_COLOR,
        edgecolor=REGION_EDGE,
        linewidth=0.85,
        zorder=1,
    )
    ax.add_collection(reg_col)

    state_col = PatchCollection(
        state_patches,
        facecolor="none",
        edgecolor=STATE_EDGE,
        linewidth=1.4,
        zorder=1.5,
    )
    ax.add_collection(state_col)

    # Background context dots showing settlement density across Czechia
    ax.scatter(
        scoped_df["sjtsk_x"],
        scoped_df["sjtsk_y"],
        s=2.0,
        c=CONTEXT_DOT,
        alpha=0.14,
        linewidths=0,
        zorder=2,
        rasterized=True,
    )

    ax.autoscale_view()
    ax.set_aspect("equal", adjustable="box")
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    dx = (x1 - x0) * 0.03
    dy = (y1 - y0) * 0.04
    ax.set_xlim(x0 - dx, x1 + dx)
    ax.set_ylim(y0 - dy, y1 + dy)
    ax.axis("off")


def _draw_single_panel(
    fig: plt.Figure,
    stat: dict[str, Any],
    accent: str,
) -> None:
    top = [r for r in stat["top_regions"] if r["count"] > 0][:5]
    ax_bar = fig.add_axes([0.72, 0.25, 0.25, 0.50])
    ax_bar.set_facecolor(BG_COLOR)

    ax_bar.text(
        0.0,
        1.10,
        "Top kraje (podíl v kraji)",
        transform=ax_bar.transAxes,
        color=TEXT_PRIMARY,
        fontsize=11.5,
        fontweight="bold",
        va="bottom",
    )

    if not top:
        ax_bar.text(
            0.0,
            0.5,
            "Žádné shody",
            transform=ax_bar.transAxes,
            color=TEXT_SECONDARY,
            fontsize=10,
        )
        ax_bar.axis("off")
    else:
        max_share = max(r["share_pct"] for r in top) or 1.0
        slots = 5
        for idx, reg in enumerate(top):
            y = slots - 1 - idx
            share = reg["share_pct"]
            count = reg["count"]
            # Background track
            ax_bar.barh(y, max_share * 1.02, height=0.42, color=PANEL_COLOR, zorder=1)
            # Value bar
            ax_bar.barh(y, share, height=0.42, color=accent, alpha=0.92, zorder=2)
            # Label above bar (left: region name, right: pct + count)
            ax_bar.text(
                0.0,
                y + 0.30,
                reg["cs_short"],
                color=TEXT_PRIMARY,
                fontsize=9.5,
                va="bottom",
                ha="left",
            )
            ax_bar.text(
                max_share * 1.02,
                y + 0.30,
                f"{_fmt_pct_cs(share)} ({_fmt_int_cs(count)})",
                color=TEXT_SECONDARY,
                fontsize=9.0,
                va="bottom",
                ha="right",
            )

        ax_bar.set_xlim(0, max_share * 1.05)
        ax_bar.set_ylim(-0.6, slots - 0.15)
        ax_bar.axis("off")

    # Summary pill below chart
    muni = _fmt_int_cs(stat["municipalities_count"])
    parts = _fmt_int_cs(stat["parts_count"])
    fig.text(
        0.72,
        0.16,
        f"Obce: {muni}   •   Části obcí: {parts}",
        color=TEXT_SECONDARY,
        fontsize=9.5,
    )


def _draw_comparative_panel(
    fig: plt.Figure,
    stat: dict[str, Any],
) -> None:
    series_list = stat["series"]
    ax_bar = fig.add_axes([0.72, 0.22, 0.25, 0.55])
    ax_bar.set_facecolor(BG_COLOR)

    ax_bar.text(
        0.0,
        1.08,
        "Porovnání vzorů",
        transform=ax_bar.transAxes,
        color=TEXT_PRIMARY,
        fontsize=11.5,
        fontweight="bold",
        va="bottom",
    )

    max_cnt = max((s["total_matches"] for s in series_list), default=1) or 1
    n = len(series_list)
    for idx, ser in enumerate(series_list):
        y = n - 1 - idx
        cnt = ser["total_matches"]
        top_reg = ser["top_regions"][0]["cs_short"] if ser["top_regions"] else "—"
        ax_bar.barh(y, max_cnt * 1.02, height=0.34, color=PANEL_COLOR, zorder=1)
        ax_bar.barh(y, cnt, height=0.34, color=ser["color"], alpha=0.95, zorder=2)
        ax_bar.text(
            0.0,
            y + 0.26,
            f"● {ser['label_cs']}",
            color=ser["color"],
            fontsize=10.5,
            fontweight="bold",
            va="bottom",
            ha="left",
        )
        ax_bar.text(
            max_cnt * 1.02,
            y + 0.26,
            f"{_fmt_int_cs(cnt)} ({_fmt_pct_cs(ser['share_pct'])})",
            color=TEXT_PRIMARY,
            fontsize=9.2,
            va="bottom",
            ha="right",
        )
        ax_bar.text(
            0.0,
            y - 0.34,
            f"Nejčastěji: {top_reg}",
            color=TEXT_SECONDARY,
            fontsize=8.5,
            va="top",
            ha="left",
        )

    ax_bar.set_xlim(0, max_cnt * 1.05)
    ax_bar.set_ylim(-0.7, n - 0.1)
    ax_bar.axis("off")


def render_pattern_map(
    pat: dict[str, Any],
    stat: dict[str, Any],
    df: pd.DataFrame,
    region_patches: list[PathPatch],
    state_patches: list[PathPatch],
    dataset_month: str,
    out_path: Path,
) -> None:
    plt.rcParams["font.family"] = "DejaVu Sans"

    fig = plt.figure(figsize=(12, 6.8), dpi=180, facecolor=BG_COLOR)
    ax_map = fig.add_axes([0.02, 0.08, 0.67, 0.75])

    scope = pat.get("scope", "all")
    scoped = filter_scope(df, scope)
    _draw_base_map(ax_map, region_patches, state_patches, scoped)

    ptype = pat.get("type", "single")
    title_cs = pat["cs"]["title"]

    if ptype == "comparative":
        for ser in pat["series"]:
            matched = match_regex(scoped, ser["regex"], ser.get("exclude_regex"))
            if matched.empty:
                continue
            sparse = len(matched) < 60
            ax_map.scatter(
                matched["sjtsk_x"],
                matched["sjtsk_y"],
                s=65 if sparse else 28,
                c=ser["color"],
                alpha=0.18,
                linewidths=0,
                zorder=3,
            )
            ax_map.scatter(
                matched["sjtsk_x"],
                matched["sjtsk_y"],
                s=20 if sparse else 9,
                c=ser["color"],
                alpha=0.92,
                linewidths=0,
                zorder=4,
            )
        subtitle = f"Celkem unikátních sídel: {_fmt_int_cs(stat['total_matches'])}"
        _draw_comparative_panel(fig, stat)
    else:
        accent = pat.get("color", DEFAULT_ACCENT)
        matched = match_regex(scoped, pat["regex"], pat.get("exclude_regex"))
        sparse = len(matched) < 55
        if not matched.empty:
            ax_map.scatter(
                matched["sjtsk_x"],
                matched["sjtsk_y"],
                s=72 if sparse else 34,
                c=accent,
                alpha=0.20,
                linewidths=0,
                zorder=3,
            )
            ax_map.scatter(
                matched["sjtsk_x"],
                matched["sjtsk_y"],
                s=22 if sparse else 10,
                c=accent,
                alpha=0.94,
                linewidths=0,
                zorder=4,
            )
        subtitle = (
            f"Regex: {pat['regex']}   •   "
            f"Nalezeno: {_fmt_int_cs(stat['total_matches'])} sídel "
            f"({_fmt_pct_cs(stat['share_pct'])})"
        )
        _draw_single_panel(fig, stat, accent)

    # Header
    fig.text(
        0.03,
        0.925,
        title_cs,
        color=TEXT_PRIMARY,
        fontsize=20,
        fontweight="bold",
        va="top",
    )
    fig.text(
        0.03,
        0.868,
        subtitle,
        color=TEXT_SECONDARY,
        fontsize=10.5,
        va="top",
    )

    # Footer
    scope_label = {
        "all": "Obce a části obcí",
        "municipalities": "Pouze samostatné obce",
        "parts": "Pouze části obcí",
    }.get(scope, "Obce a části obcí")
    fig.text(
        0.03,
        0.028,
        f"Zdroj: ČÚZK RÚIAN (CC-BY 4.0) • stav {dataset_month}   |   {scope_label}",
        color=TEXT_MUTED,
        fontsize=8.5,
        va="bottom",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor=BG_COLOR)
    plt.close(fig)


def render_all_maps() -> list[Path]:
    """Render all configured patterns into assets/maps/<id>.png."""
    stats_path = DATA_PROCESSED_DIR / "stats.json"
    if not stats_path.exists():
        stats_data = compute_all_stats()
    else:
        stats_data = json.loads(stats_path.read_text(encoding="utf-8"))

    df = pd.read_parquet(DATA_PROCESSED_DIR / "places.parquet")
    patterns_cfg = load_patterns_config()
    region_patches = _geojson_to_patches(DATA_PROCESSED_DIR / "regions_sjtsk.geojson")
    state_patches = _geojson_to_patches(DATA_PROCESSED_DIR / "state_sjtsk.geojson")
    dataset_month = stats_data["dataset"].get("dataset_month", "unknown")

    ASSETS_MAPS_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[Path] = []
    for pat in patterns_cfg["patterns"]:
        pid = pat["id"]
        out_path = ASSETS_MAPS_DIR / f"{pid}.png"
        render_pattern_map(
            pat=pat,
            stat=stats_data["patterns"][pid],
            df=df,
            region_patches=region_patches,
            state_patches=state_patches,
            dataset_month=dataset_month,
            out_path=out_path,
        )
        rendered.append(out_path)
    print(f"[render] Rendered {len(rendered)} Dark Slate PNG maps to {ASSETS_MAPS_DIR}")
    return rendered
