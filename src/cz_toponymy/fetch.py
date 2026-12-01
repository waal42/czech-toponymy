"""Automated downloader for official ČÚZK RÚIAN VFR ST_UKSG open data."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from cz_toponymy.paths import DATA_RAW_DIR

VFR_ARCHIVE_INDEX_URL = "https://services.cuzk.gov.cz/vfr/"
VDP_SOUCASNA_URL = "https://vdp.cuzk.gov.cz/vymenny_format/soucasna/"

USER_AGENT = "czech-toponymy-geoguessr/0.1 (+https://github.com/waal42/czech-toponymy)"


def _discover_from_vfr_archive(client: httpx.Client) -> tuple[str, str] | None:
    """Discover the latest ST_UKSG.xml.zip URL from services.cuzk.gov.cz/vfr/."""
    resp = client.get(VFR_ARCHIVE_INDEX_URL)
    if resp.status_code != 200:
        return None

    months = sorted(
        set(re.findall(r'href=["\']?(20\d{4})/?["\']?', resp.text)),
        reverse=True,
    )
    for ym in months[:6]:
        month_url = f"{VFR_ARCHIVE_INDEX_URL}{ym}/"
        direct_url = f"{month_url}ST_UKSG.xml.zip"
        head = client.head(direct_url)
        if head.status_code == 200:
            return ym, direct_url

        # Fallback: inspect the month directory listing for *_ST_UKSG.xml.zip
        dir_resp = client.get(month_url)
        if dir_resp.status_code == 200:
            matches = re.findall(
                r'href=["\']?([^"\']*ST_UKSG\.xml\.zip)["\']?',
                dir_resp.text,
                flags=re.IGNORECASE,
            )
            if matches:
                filename = matches[-1].lstrip("./")
                return ym, f"{month_url}{filename}"
    return None


def _discover_from_vdp_soucasna(client: httpx.Client) -> tuple[str, str] | None:
    """Fallback discovery probing recent month-end dates on vdp.cuzk.gov.cz."""
    today = datetime.now(UTC).date()
    # Probe last day of current month and previous 3 months
    year, month = today.year, today.month
    for _ in range(4):
        first_of_month = today.replace(year=year, month=month, day=1)
        last_of_prev = first_of_month - timedelta(days=1)
        for candidate_date in (first_of_month, last_of_prev):
            ymd = candidate_date.strftime("%Y%m%d")
            url = f"{VDP_SOUCASNA_URL}{ymd}_ST_UKSG.xml.zip"
            head = client.head(url)
            if head.status_code == 200:
                return candidate_date.strftime("%Y%m"), url
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return None


def fetch_latest_ruian(force: bool = False) -> Path:
    """Download the latest RÚIAN ST_UKSG.xml.zip archive into data/raw/."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    source_meta_path = DATA_RAW_DIR / "source.json"

    if not force and source_meta_path.exists():
        meta = json.loads(source_meta_path.read_text(encoding="utf-8"))
        cached = DATA_RAW_DIR / meta["filename"]
        if cached.exists() and cached.stat().st_size > 1_000_000:
            print(f"[fetch] Using cached RÚIAN archive: {cached.name} ({meta['dataset_month']})")
            return cached

    with httpx.Client(
        follow_redirects=True,
        timeout=httpx.Timeout(30.0, read=180.0),
        headers={"User-Agent": USER_AGENT},
    ) as client:
        discovered = _discover_from_vfr_archive(client)
        if discovered is None:
            discovered = _discover_from_vdp_soucasna(client)
        if discovered is None:
            raise RuntimeError(
                "Could not locate latest ST_UKSG.xml.zip on services.cuzk.gov.cz/vfr/ "
                "or vdp.cuzk.gov.cz/vymenny_format/soucasna/."
            )

        dataset_month, url = discovered
        filename = f"{dataset_month}_ST_UKSG.xml.zip"
        target_path = DATA_RAW_DIR / filename

        if not force and target_path.exists() and target_path.stat().st_size > 1_000_000:
            print(f"[fetch] Already downloaded: {target_path.name}")
        else:
            print(f"[fetch] Downloading {url} ...")
            part_path = target_path.with_suffix(".zip.part")
            total_bytes = 0
            with client.stream("GET", url) as resp:
                resp.raise_for_status()
                with part_path.open("wb") as fh:
                    for chunk in resp.iter_bytes(chunk_size=1024 * 256):
                        fh.write(chunk)
                        total_bytes += len(chunk)
            part_path.replace(target_path)
            mb = total_bytes / (1024 * 1024)
            print(f"[fetch] Saved {target_path.name} ({mb:.1f} MB)")

        meta = {
            "url": url,
            "dataset_month": f"{dataset_month[:4]}-{dataset_month[4:6]}",
            "dataset_ym": dataset_month,
            "filename": filename,
            "downloaded_at": datetime.now(UTC).isoformat(),
        }
        source_meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return target_path
