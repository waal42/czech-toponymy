"""Centralized filesystem paths for the Czech Toponymy pipeline."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
ASSETS_MAPS_DIR = ROOT_DIR / "assets" / "maps"
TEMPLATES_DIR = ROOT_DIR / "templates"
WEB_DIR = ROOT_DIR / "web"
WEB_DATA_DIR = WEB_DIR / "public" / "data"
