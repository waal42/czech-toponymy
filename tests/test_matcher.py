"""Tests for the regex matcher engine and curated pattern examples."""

from __future__ import annotations

import re

import pandas as pd
import pytest

from cz_toponymy.matcher import filter_scope, load_patterns_config, match_regex
from cz_toponymy.paths import DATA_PROCESSED_DIR


def test_examples_expected_match_their_regex() -> None:
    cfg = load_patterns_config()
    for pat in cfg["patterns"]:
        if pat.get("type") == "comparative":
            continue
        compiled = re.compile(pat["regex"], re.IGNORECASE)
        for sample in pat.get("examples_expected", []):
            assert compiled.search(sample), (
                f"Pattern {pat['id']} ({pat['regex']}) failed to match example '{sample}'"
            )
        if pat.get("exclude_regex"):
            excl = re.compile(pat["exclude_regex"], re.IGNORECASE)
            for sample in pat.get("examples_excluded", []):
                assert excl.search(sample), (
                    f"Pattern {pat['id']} exclude_regex failed on '{sample}'"
                )


def test_scope_filtering() -> None:
    df = pd.DataFrame(
        [
            {"name": "Lhota", "is_municipality": True},
            {"name": "Horní Lhotka", "is_municipality": False},
        ]
    )
    assert len(filter_scope(df, "all")) == 2
    assert len(filter_scope(df, "municipalities")) == 1
    assert len(filter_scope(df, "parts")) == 1


def test_match_regex_with_exclude_regex() -> None:
    df = pd.DataFrame(
        [
            {"name": "Pardubice"},
            {"name": "Otrokovice"},
            {"name": "Teplice"},
        ]
    )
    matched = match_regex(df, r"ice(?:$|[\s-])", exclude_pattern=r"ovice(?:$|[\s-])")
    assert set(matched["name"]) == {"Pardubice", "Teplice"}


def test_normalize_sjtsk_pair() -> None:
    from cz_toponymy.parse_ruian import normalize_sjtsk_pair

    # Standard negative (Easting, Northing)
    assert normalize_sjtsk_pair(-743100.0, -1043300.0) == (-743100.0, -1043300.0)
    # Positive inputs negated
    assert normalize_sjtsk_pair(743100.0, 1043300.0) == (-743100.0, -1043300.0)
    # Swapped (Northing, Easting) normalized to (Easting, Northing)
    assert normalize_sjtsk_pair(-1043300.0, -743100.0) == (-743100.0, -1043300.0)


@pytest.mark.skipif(
    not (DATA_PROCESSED_DIR / "places.parquet").exists(),
    reason="Processed RÚIAN parquet not present (run `cz-toponymy parse` first).",
)
def test_all_patterns_match_real_czech_settlements() -> None:
    df = pd.read_parquet(DATA_PROCESSED_DIR / "places.parquet")
    cfg = load_patterns_config()
    for pat in cfg["patterns"]:
        scoped = filter_scope(df, pat.get("scope", "all"))
        if pat.get("type") == "comparative":
            for ser in pat["series"]:
                matched = match_regex(scoped, ser["regex"], ser.get("exclude_regex"))
                assert len(matched) > 0, f"Series {pat['id']}/{ser['id']} matched 0 settlements"
        else:
            matched = match_regex(scoped, pat["regex"], pat.get("exclude_regex"))
            assert len(matched) > 0, f"Pattern {pat['id']} matched 0 settlements"
