"""Export compact JSON & GeoJSON datasets for the interactive GitHub Pages web app."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from cz_toponymy.matcher import (
    compute_all_stats,
    load_patterns_config,
    load_regions_config,
)
from cz_toponymy.paths import DATA_PROCESSED_DIR, WEB_DATA_DIR


def export_web_data() -> dict[str, Path]:
    """Export places.min.json, regions.geojson, and patterns.json into web/public/data/."""
    places_path = DATA_PROCESSED_DIR / "places.parquet"
    meta_path = DATA_PROCESSED_DIR / "metadata.json"
    regions_geo_path = DATA_PROCESSED_DIR / "regions_wgs84.geojson"
    stats_path = DATA_PROCESSED_DIR / "stats.json"

    if not places_path.exists():
        raise FileNotFoundError("places.parquet missing. Run `cz-toponymy parse` first.")
    if not stats_path.exists():
        compute_all_stats()

    df = pd.read_parquet(places_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    stats_data = json.loads(stats_path.read_text(encoding="utf-8"))
    regions_cfg = load_regions_config()
    patterns_cfg = load_patterns_config()

    WEB_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build ordered region list + lookup index
    ordered_vusc = sorted(regions_cfg.keys())
    vusc_to_idx = {vkod: idx for idx, vkod in enumerate(ordered_vusc)}

    total_by_vusc = df["vusc_code"].value_counts().to_dict()
    muni_by_vusc = df[df["is_municipality"]]["vusc_code"].value_counts().to_dict()
    part_by_vusc = df[~df["is_municipality"]]["vusc_code"].value_counts().to_dict()

    regions_list = []
    for vkod in ordered_vusc:
        r = regions_cfg[vkod]
        regions_list.append(
            {
                "id": vkod,
                "code": r["code"],
                "cs": r["cs_name"],
                "cs_short": r["cs_short"],
                "en": r["en_name"],
                "total": int(total_by_vusc.get(vkod, 0)),
                "muni_total": int(muni_by_vusc.get(vkod, 0)),
                "part_total": int(part_by_vusc.get(vkod, 0)),
            }
        )

    # 2. Compact places array: [name, lat, lon, regionIdx, isMuni(0|1), parentMuniNameOrNull]
    compact_places: list[list[Any]] = []
    for row in df.itertuples(index=False):
        is_muni = 1 if row.is_municipality else 0
        parent_name = None if is_muni else str(row.municipality_name)
        compact_places.append(
            [
                str(row.name),
                round(float(row.lat), 4),
                round(float(row.lon), 4),
                vusc_to_idx[int(row.vusc_code)],
                is_muni,
                parent_name,
            ]
        )

    places_payload = {
        "meta": {
            "dataset_month": meta.get("dataset_month", "unknown"),
            "total": len(compact_places),
            "municipalities": int(meta["municipalities_count"]),
            "parts": int(meta["parts_count"]),
        },
        "regions": regions_list,
        "places": compact_places,
    }

    places_out = WEB_DATA_DIR / "places.min.json"
    places_out.write_text(
        json.dumps(places_payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 3. Enrich regions.geojson with code, cs_short, en, region_idx
    regions_geo = json.loads(regions_geo_path.read_text(encoding="utf-8"))
    for feat in regions_geo["features"]:
        vkod = int(feat["properties"]["vusc_code"])
        r = regions_cfg[vkod]
        feat["properties"] = {
            "vusc_code": vkod,
            "idx": vusc_to_idx[vkod],
            "code": r["code"],
            "cs": r["cs_name"],
            "cs_short": r["cs_short"],
            "en": r["en_name"],
        }
    regions_out = WEB_DATA_DIR / "regions.geojson"
    regions_out.write_text(
        json.dumps(regions_geo, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 4. Export patterns.json with precomputed counts
    patterns_out_list = []
    for pat in patterns_cfg["patterns"]:
        pid = pat["id"]
        pstat = stats_data["patterns"][pid]
        entry: dict[str, Any] = {
            "id": pid,
            "category": pat["category"],
            "type": pat.get("type", "single"),
            "scope": pat.get("scope", "all"),
            "en": pat["en"],
            "cs": pat["cs"],
            "count": pstat["total_matches"],
        }
        if entry["type"] == "comparative":
            entry["series"] = [
                {
                    "id": s["id"],
                    "label_cs": s["label_cs"],
                    "label_en": s["label_en"],
                    "regex": s["regex"],
                    "exclude_regex": s.get("exclude_regex"),
                    "color": s["color"],
                }
                for s in pat["series"]
            ]
        else:
            entry["regex"] = pat["regex"]
            entry["exclude_regex"] = pat.get("exclude_regex")
            entry["color"] = pat.get("color", "#38BDF8")
        patterns_out_list.append(entry)

    patterns_payload = {
        "categories": patterns_cfg["categories"],
        "patterns": patterns_out_list,
    }
    patterns_out = WEB_DATA_DIR / "patterns.json"
    patterns_out.write_text(
        json.dumps(patterns_payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    places_kb = places_out.stat().st_size / 1024
    regions_kb = regions_out.stat().st_size / 1024
    print(
        f"[export-web] Exported places.min.json ({places_kb:.1f} KB), "
        f"regions.geojson ({regions_kb:.1f} KB), patterns.json."
    )
    return {
        "places": places_out,
        "regions": regions_out,
        "patterns": patterns_out,
    }
