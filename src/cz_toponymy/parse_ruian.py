"""Streaming parser for ČÚZK RÚIAN VFR ST_UKSG.xml.zip open data."""

from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
from lxml import etree
from pyproj import Transformer
from shapely.geometry import MultiPolygon, Point, Polygon, mapping
from shapely.ops import transform as shapely_transform
from shapely.ops import unary_union

from cz_toponymy.paths import DATA_PROCESSED_DIR, DATA_RAW_DIR

# Czechia WGS84 sanity bounding box
CZ_LON_MIN, CZ_LON_MAX = 12.0, 18.95
CZ_LAT_MIN, CZ_LAT_MAX = 48.5, 51.1

# Entities we clear after end-tag to keep streaming RAM minimal
_CLEAR_ENTITIES = frozenset(
    {
        "Stat",
        "RegionSoudrznosti",
        "Kraj",
        "Vusc",
        "Okres",
        "Orp",
        "Pou",
        "Obec",
        "CastObce",
        "KatastralniUzemi",
        "Zsj",
        "Momc",
        "Mop",
        "SpravniObvod",
        "Ulice",
        "Parcela",
        "StavebniObjekt",
        "AdresniMisto",
    }
)


@dataclass(slots=True)
class RawPlace:
    code: int
    name: str
    parent_code: int | None
    sjtsk_x: float | None
    sjtsk_y: float | None


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _child_text(elem: etree._Element, local_name: str) -> str | None:
    for child in elem:
        if _local(child.tag) == local_name and child.text:
            return child.text.strip()
    return None


def _nested_kod(elem: etree._Element, container_name: str) -> int | None:
    for child in elem:
        if _local(child.tag) == container_name:
            kod = _child_text(child, "Kod")
            if kod and kod.isdigit():
                return int(kod)
    return None


def normalize_sjtsk_pair(a: float, b: float) -> tuple[float, float]:
    """Normalize a raw RÚIAN S-JTSK coordinate pair into EPSG:5514 (x=Easting, y=Northing).

    In EPSG:5514 (S-JTSK / Krovak East North), Czechia spans roughly:
      x (Easting)  in [-910_000, -420_000]
      y (Northing) in [-1_240_000, -930_000]
    """
    x, y = a, b
    if x > 0 and y > 0:
        x, y = -x, -y
    # If Northing came first (|x| > 920k and |y| < 920k), swap them
    if abs(x) > 920_000 and abs(y) < 920_000:
        x, y = y, x
    return x, y


def _parse_pos_pair(text: str) -> tuple[float, float] | None:
    parts = text.strip().split()
    if len(parts) < 2:
        return None
    return normalize_sjtsk_pair(float(parts[0]), float(parts[1]))


def _parse_pos_list(text: str) -> list[tuple[float, float]]:
    nums = [float(v) for v in text.strip().split()]
    if len(nums) < 6 or len(nums) % 2 != 0:
        return []
    return [normalize_sjtsk_pair(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]


def _extract_definicni_bod(elem: etree._Element) -> tuple[float, float] | None:
    for node in elem.iter():
        if _local(node.tag) == "DefinicniBod":
            for sub in node.iter():
                if _local(sub.tag) == "pos" and sub.text:
                    return _parse_pos_pair(sub.text)
    return None


def _extract_polygon_from_container(container: etree._Element) -> Polygon | MultiPolygon | None:
    polygons: list[Polygon] = []
    for node in container.iter():
        if _local(node.tag) == "Polygon":
            exterior_coords: list[tuple[float, float]] | None = None
            interiors: list[list[tuple[float, float]]] = []
            for child in node:
                cname = _local(child.tag)
                if cname == "exterior":
                    for sub in child.iter():
                        if _local(sub.tag) == "posList" and sub.text:
                            exterior_coords = _parse_pos_list(sub.text)
                            break
                elif cname == "interior":
                    for sub in child.iter():
                        if _local(sub.tag) == "posList" and sub.text:
                            ring = _parse_pos_list(sub.text)
                            if len(ring) >= 4:
                                interiors.append(ring)
            if exterior_coords and len(exterior_coords) >= 4:
                poly = Polygon(exterior_coords, interiors)
                if not poly.is_valid:
                    poly = poly.buffer(0)
                if not poly.is_empty:
                    polygons.append(poly)
    if not polygons:
        return None
    merged = unary_union(polygons)
    if isinstance(merged, (Polygon, MultiPolygon)):
        return merged
    return None


def _extract_boundary_geometry(elem: etree._Element) -> Polygon | MultiPolygon | None:
    """Prefer GeneralizovaneHranice* (e.g. level 5), falling back to OriginalniHranice."""
    orig_node: etree._Element | None = None
    for node in elem.iter():
        lname = _local(node.tag)
        if lname.startswith("GeneralizovaneHranice"):
            geom = _extract_polygon_from_container(node)
            if geom is not None:
                return geom
        elif lname == "OriginalniHranice" and orig_node is None:
            orig_node = node
    if orig_node is not None:
        return _extract_polygon_from_container(orig_node)
    return None


def _round_coords(obj: Any, decimals: int = 4) -> Any:
    if isinstance(obj, float):
        return round(obj, decimals)
    if isinstance(obj, list):
        return [_round_coords(item, decimals) for item in obj]
    if isinstance(obj, tuple):
        return [_round_coords(item, decimals) for item in obj]
    if isinstance(obj, dict):
        return {k: _round_coords(v, decimals) for k, v in obj.items()}
    return obj


def _find_latest_raw_zip() -> tuple[Path, str]:
    source_meta = DATA_RAW_DIR / "source.json"
    if source_meta.exists():
        meta = json.loads(source_meta.read_text(encoding="utf-8"))
        zip_path = DATA_RAW_DIR / meta["filename"]
        if zip_path.exists():
            return zip_path, meta.get("dataset_month", "unknown")

    candidates = sorted(DATA_RAW_DIR.glob("*ST_UKSG*.zip"), reverse=True)
    if not candidates:
        raise FileNotFoundError(
            f"No ST_UKSG zip archive found in {DATA_RAW_DIR}. Run `cz-toponymy fetch` first."
        )
    name = candidates[0].name
    ym = name[:6] if name[:6].isdigit() else "unknown"
    month_str = f"{ym[:4]}-{ym[4:6]}" if len(ym) == 6 else "unknown"
    return candidates[0], month_str


def parse_ruian_archive(zip_path: Path | None = None) -> dict[str, Any]:
    """Stream-parse RÚIAN ST_UKSG.xml.zip and emit normalized Parquet & GeoJSON artifacts."""
    if zip_path is None:
        zip_path, dataset_month = _find_latest_raw_zip()
    else:
        dataset_month = "unknown"

    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[parse] Streaming {zip_path.name} ...")

    state_geom: Polygon | MultiPolygon | None = None
    vusc_records: dict[int, tuple[str, Polygon | MultiPolygon | None]] = {}
    okres_to_vusc: dict[int, int] = {}
    obce: dict[int, RawPlace] = {}
    casti_obci: list[RawPlace] = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        xml_names = [n for n in zf.namelist() if n.lower().endswith(".xml")]
        if not xml_names:
            raise ValueError(f"Archive {zip_path} does not contain an XML file.")
        xml_name = xml_names[0]

        with zf.open(xml_name, "r") as xml_stream:
            context = etree.iterparse(xml_stream, events=("end",))
            for _, elem in context:
                lname = _local(elem.tag)
                if lname not in _CLEAR_ENTITIES:
                    continue

                # Skip foreign-key reference wrappers like <Obec><Kod>...</Kod></Obec>
                # which never carry a <Nazev> child.
                nazev = _child_text(elem, "Nazev")
                kod_str = _child_text(elem, "Kod")

                if nazev and kod_str and kod_str.isdigit():
                    kod = int(kod_str)
                    if lname == "Stat":
                        state_geom = _extract_boundary_geometry(elem)
                    elif lname == "Vusc":
                        geom = _extract_boundary_geometry(elem)
                        vusc_records[kod] = (nazev, geom)
                    elif lname == "Okres":
                        vusc_kod = _nested_kod(elem, "Vusc")
                        if vusc_kod is not None:
                            okres_to_vusc[kod] = vusc_kod
                    elif lname == "Obec":
                        okres_kod = _nested_kod(elem, "Okres")
                        pt = _extract_definicni_bod(elem)
                        obce[kod] = RawPlace(
                            code=kod,
                            name=nazev,
                            parent_code=okres_kod,
                            sjtsk_x=pt[0] if pt else None,
                            sjtsk_y=pt[1] if pt else None,
                        )
                    elif lname == "CastObce":
                        obec_kod = _nested_kod(elem, "Obec")
                        pt = _extract_definicni_bod(elem)
                        casti_obci.append(
                            RawPlace(
                                code=kod,
                                name=nazev,
                                parent_code=obec_kod,
                                sjtsk_x=pt[0] if pt else None,
                                sjtsk_y=pt[1] if pt else None,
                            )
                        )

                # Only clear top-level entity records (not tiny FK reference elements)
                if nazev or lname in {
                    "KatastralniUzemi",
                    "Zsj",
                    "Parcela",
                    "StavebniObjekt",
                    "AdresniMisto",
                    "Ulice",
                }:
                    elem.clear()
                    while elem.getprevious() is not None:
                        del elem.getparent()[0]

    # Basic assertions
    if len(vusc_records) != 14:
        raise AssertionError(f"Expected 14 VÚSC regions, found {len(vusc_records)}.")
    if not (6200 <= len(obce) <= 6450):
        raise AssertionError(f"Unexpected number of municipalities: {len(obce)}.")

    # Build spatial lookup for fallback VÚSC resolution (e.g., if Okres mapping is missing)
    vusc_polygons = {kod: geom for kod, (_, geom) in vusc_records.items() if geom is not None}

    def resolve_vusc(okres_kod: int | None, x: float | None, y: float | None) -> int:
        if okres_kod is not None and okres_kod in okres_to_vusc:
            return okres_to_vusc[okres_kod]
        if x is not None and y is not None:
            pt = Point(x, y)
            for vkod, poly in vusc_polygons.items():
                if poly.contains(pt):
                    return vkod
            # Nearest polygon fallback
            return min(vusc_polygons, key=lambda k: vusc_polygons[k].distance(pt))
        raise ValueError(f"Cannot resolve VÚSC for okres={okres_kod}, coords=({x}, {y})")

    transformer = Transformer.from_crs("EPSG:5514", "EPSG:4326", always_xy=True)

    rows: list[dict[str, Any]] = []
    obec_vusc: dict[int, int] = {}

    # 1. Add all municipalities
    for obec in obce.values():
        if obec.sjtsk_x is None or obec.sjtsk_y is None:
            continue
        vusc_kod = resolve_vusc(obec.parent_code, obec.sjtsk_x, obec.sjtsk_y)
        obec_vusc[obec.code] = vusc_kod
        lon, lat = transformer.transform(obec.sjtsk_x, obec.sjtsk_y)
        rows.append(
            {
                "code": obec.code,
                "name": obec.name,
                "kind": "municipality",
                "is_municipality": True,
                "municipality_code": obec.code,
                "municipality_name": obec.name,
                "vusc_code": vusc_kod,
                "sjtsk_x": obec.sjtsk_x,
                "sjtsk_y": obec.sjtsk_y,
                "lon": lon,
                "lat": lat,
            }
        )

    # 2. Add distinct parts of municipalities (excluding exact same-name parts as parent obec)
    seen_parts: set[tuple[int, str]] = {(o.code, o.name.strip()) for o in obce.values()}
    for part in casti_obci:
        if part.parent_code is None or part.parent_code not in obce:
            continue
        parent = obce[part.parent_code]
        dedup_key = (parent.code, part.name.strip())
        if dedup_key in seen_parts:
            continue
        seen_parts.add(dedup_key)

        sx = part.sjtsk_x if part.sjtsk_x is not None else parent.sjtsk_x
        sy = part.sjtsk_y if part.sjtsk_y is not None else parent.sjtsk_y
        if sx is None or sy is None:
            continue
        vusc_kod = obec_vusc.get(parent.code) or resolve_vusc(parent.parent_code, sx, sy)
        lon, lat = transformer.transform(sx, sy)
        rows.append(
            {
                "code": part.code,
                "name": part.name,
                "kind": "part",
                "is_municipality": False,
                "municipality_code": parent.code,
                "municipality_name": parent.name,
                "vusc_code": vusc_kod,
                "sjtsk_x": sx,
                "sjtsk_y": sy,
                "lon": lon,
                "lat": lat,
            }
        )

    df = pd.DataFrame(rows)

    # Sanity checks: Prague and Czechia bounding box
    prague = df[(df["municipality_code"] == 554782) & (df["is_municipality"])]
    if prague.empty:
        raise AssertionError("Prague (code 554782) missing from parsed municipalities.")
    p_lon, p_lat = float(prague.iloc[0]["lon"]), float(prague.iloc[0]["lat"])
    if not (14.2 <= p_lon <= 14.7 and 49.9 <= p_lat <= 50.2):
        raise AssertionError(f"Prague transformed to invalid coords: ({p_lon}, {p_lat})")

    bad_bbox = df[
        (df["lon"] < CZ_LON_MIN)
        | (df["lon"] > CZ_LON_MAX)
        | (df["lat"] < CZ_LAT_MIN)
        | (df["lat"] > CZ_LAT_MAX)
    ]
    if not bad_bbox.empty:
        raise AssertionError(
            f"{len(bad_bbox)} places fall outside Czechia WGS84 bounding box! "
            f"Sample: {bad_bbox[['name', 'lon', 'lat']].head(3).to_dict(orient='records')}"
        )

    df.sort_values(["is_municipality", "name", "code"], ascending=[False, True, True], inplace=True)
    df.reset_index(drop=True, inplace=True)
    df.to_parquet(DATA_PROCESSED_DIR / "places.parquet", index=False)

    # Export simplified GeoJSONs
    sjtsk_features = []
    wgs84_features = []
    for vkod in sorted(vusc_records):
        vname, geom = vusc_records[vkod]
        if geom is None:
            raise AssertionError(f"VÚSC {vkod} ({vname}) has no boundary geometry.")
        simp_sjtsk = geom.simplify(300.0, preserve_topology=True)
        sjtsk_features.append(
            {
                "type": "Feature",
                "properties": {"vusc_code": vkod, "name": vname},
                "geometry": mapping(simp_sjtsk),
            }
        )
        simp_web = geom.simplify(600.0, preserve_topology=True)
        geom_wgs = shapely_transform(transformer.transform, simp_web)
        wgs84_features.append(
            {
                "type": "Feature",
                "properties": {"vusc_code": vkod, "name": vname},
                "geometry": _round_coords(mapping(geom_wgs), 4),
            }
        )

    (DATA_PROCESSED_DIR / "regions_sjtsk.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": sjtsk_features}, ensure_ascii=False),
        encoding="utf-8",
    )
    (DATA_PROCESSED_DIR / "regions_wgs84.geojson").write_text(
        json.dumps(
            {"type": "FeatureCollection", "features": wgs84_features},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    if state_geom is None:
        state_geom = unary_union([g for _, g in vusc_records.values() if g is not None])
    simp_state = state_geom.simplify(300.0, preserve_topology=True)
    (DATA_PROCESSED_DIR / "state_sjtsk.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "properties": {"name": "Česká republika"},
                        "geometry": mapping(simp_state),
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    muni_count = int(df["is_municipality"].sum())
    parts_count = int((~df["is_municipality"]).sum())
    metadata = {
        "dataset_month": dataset_month,
        "parsed_at": datetime.now(UTC).isoformat(),
        "total_places": len(df),
        "municipalities_count": muni_count,
        "parts_count": parts_count,
        "regions_count": len(vusc_records),
        "regions": {str(k): v[0] for k, v in sorted(vusc_records.items())},
    }
    (DATA_PROCESSED_DIR / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(
        f"[parse] Done: {muni_count:,} municipalities + {parts_count:,} distinct parts "
        f"= {len(df):,} settlements across {len(vusc_records)} regions."
    )
    return metadata
