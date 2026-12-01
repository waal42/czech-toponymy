"""Validation tests for config/regions.yaml and config/patterns.yaml."""

from __future__ import annotations

import re

from cz_toponymy.matcher import load_patterns_config, load_regions_config


def test_regions_config_complete() -> None:
    regions = load_regions_config()
    assert len(regions) == 14
    codes = {r["code"] for r in regions.values()}
    assert len(codes) == 14
    for r in regions.values():
        assert r["cs_name"]
        assert r["cs_short"]
        assert r["en_name"]


def test_patterns_config_schema_and_bilingual_fields() -> None:
    cfg = load_patterns_config()
    cat_ids = {c["id"] for c in cfg["categories"]}
    assert len(cat_ids) >= 5
    for cat in cfg["categories"]:
        assert cat["en"]["title"] and cat["en"]["description"]
        assert cat["cs"]["title"] and cat["cs"]["description"]

    seen_ids: set[str] = set()
    for pat in cfg["patterns"]:
        pid = pat["id"]
        assert pid not in seen_ids, f"Duplicate pattern id: {pid}"
        seen_ids.add(pid)
        assert pat["category"] in cat_ids
        assert pat["en"]["title"] and pat["en"]["short_desc"] and pat["en"]["geoguessr_tip"]
        assert pat["cs"]["title"] and pat["cs"]["short_desc"] and pat["cs"]["geoguessr_tip"]

        if pat.get("type") == "comparative":
            assert len(pat["series"]) >= 2
            for ser in pat["series"]:
                assert "(?i)" not in ser["regex"], "Avoid Python-only inline (?i) for JS compat"
                re.compile(ser["regex"], re.IGNORECASE)
        else:
            assert "(?i)" not in pat["regex"], "Avoid Python-only inline (?i) for JS compat"
            re.compile(pat["regex"], re.IGNORECASE)
            if pat.get("exclude_regex"):
                re.compile(pat["exclude_regex"], re.IGNORECASE)
