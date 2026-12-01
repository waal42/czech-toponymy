"""Bilingual README generator (README.md in English, README.cs.md in Czech)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

from cz_toponymy.matcher import compute_all_stats, load_patterns_config
from cz_toponymy.paths import DATA_PROCESSED_DIR, ROOT_DIR, TEMPLATES_DIR


def _fmt_int_en(n: int) -> str:
    return f"{n:,}"


def _fmt_int_cs(n: int) -> str:
    return f"{n:,}".replace(",", "\u00a0")


def _fmt_pct_cs(val: float) -> str:
    return f"{val:.1f} %".replace(".", ",")


def build_readmes() -> tuple[Path, Path]:
    """Render README.md (English) and README.cs.md (Czech) from Jinja2 templates."""
    stats_path = DATA_PROCESSED_DIR / "stats.json"
    if not stats_path.exists():
        stats_data = compute_all_stats()
    else:
        stats_data = json.loads(stats_path.read_text(encoding="utf-8"))

    patterns_cfg = load_patterns_config()
    by_category: dict[str, list[dict[str, Any]]] = {
        cat["id"]: [] for cat in patterns_cfg["categories"]
    }
    for pat in patterns_cfg["patterns"]:
        entry = {
            **pat,
            "stat": stats_data["patterns"][pat["id"]],
        }
        by_category[pat["category"]].append(entry)

    categories = [
        {
            **cat,
            "patterns": by_category[cat["id"]],
        }
        for cat in patterns_cfg["categories"]
    ]

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["fmt_int_en"] = _fmt_int_en
    env.filters["fmt_int_cs"] = _fmt_int_cs
    env.filters["fmt_pct_cs"] = _fmt_pct_cs

    context = {
        "dataset": stats_data["dataset"],
        "categories": categories,
        "pattern_count": len(patterns_cfg["patterns"]),
    }

    en_out = ROOT_DIR / "README.md"
    cs_out = ROOT_DIR / "README.cs.md"

    en_out.write_text(
        env.get_template("README.en.md.j2").render(**context),
        encoding="utf-8",
    )
    cs_out.write_text(
        env.get_template("README.cs.md.j2").render(**context),
        encoding="utf-8",
    )
    print(f"[docs] Generated {en_out.name} (EN) and {cs_out.name} (CZ).")
    return en_out, cs_out
