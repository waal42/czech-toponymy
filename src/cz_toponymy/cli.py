"""Command-line interface for the Czech Toponymy pipeline."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cz-toponymy",
        description="Czech Toponymy open-data pipeline and GeoGuessr map generator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_fetch = sub.add_parser("fetch", help="Download the latest ČÚZK RÚIAN ST_UKSG archive.")
    p_fetch.add_argument("--force", action="store_true", help="Re-download even if cached.")

    sub.add_parser("parse", help="Parse RÚIAN XML archive into Parquet and GeoJSON.")
    sub.add_parser("match", help="Compute pattern statistics from config/patterns.yaml.")
    sub.add_parser("render", help="Render Dark Slate static PNG maps into assets/maps/.")
    sub.add_parser("docs", help="Generate README.md (EN) and README.cs.md (CZ).")
    sub.add_parser("export-web", help="Export compact JSON/GeoJSON data for web/.")

    p_all = sub.add_parser("all", help="Run the full pipeline end-to-end.")
    p_all.add_argument("--force-fetch", action="store_true", help="Force re-downloading RÚIAN.")

    args = parser.parse_args(argv)

    if args.command == "fetch":
        from cz_toponymy.fetch import fetch_latest_ruian

        fetch_latest_ruian(force=args.force)
    elif args.command == "parse":
        from cz_toponymy.parse_ruian import parse_ruian_archive

        parse_ruian_archive()
    elif args.command == "match":
        from cz_toponymy.matcher import compute_all_stats

        compute_all_stats()
    elif args.command == "render":
        from cz_toponymy.render import render_all_maps

        render_all_maps()
    elif args.command == "docs":
        from cz_toponymy.docs import build_readmes

        build_readmes()
    elif args.command == "export-web":
        from cz_toponymy.export_web import export_web_data

        export_web_data()
    elif args.command == "all":
        from cz_toponymy.docs import build_readmes
        from cz_toponymy.export_web import export_web_data
        from cz_toponymy.fetch import fetch_latest_ruian
        from cz_toponymy.matcher import compute_all_stats
        from cz_toponymy.parse_ruian import parse_ruian_archive
        from cz_toponymy.render import render_all_maps

        fetch_latest_ruian(force=args.force_fetch)
        parse_ruian_archive()
        compute_all_stats()
        render_all_maps()
        build_readmes()
        export_web_data()

    return 0


if __name__ == "__main__":
    sys.exit(main())
