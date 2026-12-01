"""Regex matching engine and regional statistics aggregator."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from cz_toponymy.paths import CONFIG_DIR, DATA_PROCESSED_DIR


def load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_regions_config() -> dict[int, dict[str, Any]]:
    raw = load_yaml(CONFIG_DIR / "regions.yaml")
    return {int(r["vusc_code"]): r for r in raw["regions"]}


def load_patterns_config() -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / "patterns.yaml")


def filter_scope(df: pd.DataFrame, scope: str = "all") -> pd.DataFrame:
    if scope == "municipalities":
        return df[df["is_municipality"]]
    if scope == "parts":
        return df[~df["is_municipality"]]
    return df


def match_regex(
    df: pd.DataFrame,
    pattern: str,
    exclude_pattern: str | None = None,
    case_sensitive: bool = False,
) -> pd.DataFrame:
    """Return subset of places matching `pattern` and not matching `exclude_pattern`."""
    flags = 0 if case_sensitive else re.IGNORECASE
    compiled = re.compile(pattern, flags)
    mask = df["name"].map(lambda s: bool(compiled.search(s)))
    if exclude_pattern:
        excl = re.compile(exclude_pattern, flags)
        mask &= ~df["name"].map(lambda s: bool(excl.search(s)))
    return df[mask]


def _pick_samples(matched: pd.DataFrame, limit: int = 8) -> list[str]:
    if matched.empty:
        return []
    # Prefer municipalities first, deduplicated by name
    ordered = matched.sort_values(["is_municipality", "name"], ascending=[False, True])
    seen: set[str] = set()
    samples: list[str] = []
    for name in ordered["name"]:
        if name not in seen:
            seen.add(name)
            samples.append(str(name))
            if len(samples) >= limit:
                break
    return samples


def _region_breakdown(
    scoped_df: pd.DataFrame,
    matched_df: pd.DataFrame,
    regions_cfg: dict[int, dict[str, Any]],
) -> list[dict[str, Any]]:
    totals = scoped_df["vusc_code"].value_counts().to_dict()
    hits = matched_df["vusc_code"].value_counts().to_dict()
    rows: list[dict[str, Any]] = []
    for vusc_code, rmeta in regions_cfg.items():
        region_total = int(totals.get(vusc_code, 0))
        count = int(hits.get(vusc_code, 0))
        share = (count / region_total * 100.0) if region_total > 0 else 0.0
        rows.append(
            {
                "vusc_code": vusc_code,
                "code": rmeta["code"],
                "cs_name": rmeta["cs_name"],
                "cs_short": rmeta["cs_short"],
                "en_name": rmeta["en_name"],
                "count": count,
                "region_total": region_total,
                "share_pct": round(share, 2),
            }
        )
    rows.sort(key=lambda r: (r["share_pct"], r["count"]), reverse=True)
    return rows


def compute_all_stats() -> dict[str, Any]:
    """Evaluate all configured patterns against data/processed/places.parquet."""
    places_path = DATA_PROCESSED_DIR / "places.parquet"
    meta_path = DATA_PROCESSED_DIR / "metadata.json"
    if not places_path.exists():
        raise FileNotFoundError("places.parquet missing. Run `cz-toponymy parse` first.")

    df = pd.read_parquet(places_path)
    dataset_meta = json.loads(meta_path.read_text(encoding="utf-8"))
    regions_cfg = load_regions_config()
    patterns_cfg = load_patterns_config()

    pattern_stats: dict[str, Any] = {}

    for pat in patterns_cfg["patterns"]:
        pid = pat["id"]
        ptype = pat.get("type", "single")
        scope = pat.get("scope", "all")
        scoped = filter_scope(df, scope)
        scope_total = len(scoped)

        if ptype == "comparative":
            series_stats = []
            total_unique_codes: set[int] = set()
            for ser in pat["series"]:
                matched = match_regex(scoped, ser["regex"], ser.get("exclude_regex"))
                total_unique_codes.update(int(c) for c in matched["code"].tolist())
                regions = _region_breakdown(scoped, matched, regions_cfg)
                series_stats.append(
                    {
                        "id": ser["id"],
                        "label_cs": ser["label_cs"],
                        "label_en": ser["label_en"],
                        "regex": ser["regex"],
                        "color": ser["color"],
                        "total_matches": len(matched),
                        "share_pct": round(len(matched) / scope_total * 100.0, 2)
                        if scope_total
                        else 0.0,
                        "municipalities_count": int(matched["is_municipality"].sum()),
                        "parts_count": int((~matched["is_municipality"]).sum()),
                        "top_regions": regions[:5],
                        "sample_places": _pick_samples(matched, limit=5),
                    }
                )
            pattern_stats[pid] = {
                "id": pid,
                "type": "comparative",
                "scope": scope,
                "scope_total": scope_total,
                "total_matches": len(total_unique_codes),
                "series": series_stats,
            }
        else:
            matched = match_regex(scoped, pat["regex"], pat.get("exclude_regex"))
            regions = _region_breakdown(scoped, matched, regions_cfg)
            pattern_stats[pid] = {
                "id": pid,
                "type": "single",
                "scope": scope,
                "scope_total": scope_total,
                "total_matches": len(matched),
                "share_pct": round(len(matched) / scope_total * 100.0, 2) if scope_total else 0.0,
                "municipalities_count": int(matched["is_municipality"].sum()),
                "parts_count": int((~matched["is_municipality"]).sum()),
                "top_regions": regions[:5],
                "all_regions": regions,
                "sample_places": _pick_samples(matched, limit=8),
            }

    out = {
        "dataset": dataset_meta,
        "patterns": pattern_stats,
    }
    (DATA_PROCESSED_DIR / "stats.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[match] Computed statistics for {len(pattern_stats)} patterns.")
    return out
