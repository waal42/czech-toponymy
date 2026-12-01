"""Data integrity tests for parsed RÚIAN outputs and web JSON exports."""

from __future__ import annotations

import json

import pandas as pd
import pytest

from cz_toponymy.parse_ruian import CZ_LAT_MAX, CZ_LAT_MIN, CZ_LON_MAX, CZ_LON_MIN
from cz_toponymy.paths import DATA_PROCESSED_DIR, WEB_DATA_DIR


@pytest.mark.skipif(
    not (DATA_PROCESSED_DIR / "places.parquet").exists(),
    reason="Processed RÚIAN parquet not present.",
)
def test_processed_places_integrity() -> None:
    df = pd.read_parquet(DATA_PROCESSED_DIR / "places.parquet")
    muni_count = int(df["is_municipality"].sum())
    parts_count = int((~df["is_municipality"]).sum())

    assert 6200 <= muni_count <= 6450
    assert parts_count >= 8000
    assert df["vusc_code"].nunique() == 14
    assert df["lon"].between(CZ_LON_MIN, CZ_LON_MAX).all()
    assert df["lat"].between(CZ_LAT_MIN, CZ_LAT_MAX).all()

    # No duplicate (municipality_code, name) rows
    dupes = df.duplicated(subset=["municipality_code", "name"]).sum()
    assert dupes == 0

    # Czech diacritics preserved
    names = set(df["name"])
    assert "Žďár nad Sázavou" in names
    assert "Ústí nad Labem" in names
    assert "Břeclav" in names


@pytest.mark.skipif(
    not (WEB_DATA_DIR / "places.min.json").exists(),
    reason="Web JSON export not present.",
)
def test_web_export_integrity() -> None:
    places_path = WEB_DATA_DIR / "places.min.json"
    assert places_path.stat().st_size < 3_000_000

    payload = json.loads(places_path.read_text(encoding="utf-8"))
    assert len(payload["regions"]) == 14
    assert len(payload["places"]) == payload["meta"]["total"]
    assert payload["meta"]["total"] > 14000

    regions_geo = json.loads((WEB_DATA_DIR / "regions.geojson").read_text(encoding="utf-8"))
    assert len(regions_geo["features"]) == 14
