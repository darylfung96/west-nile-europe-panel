#!/usr/bin/env python3
"""Build the static Europe-wide NUTS3 layers: water, land cover, terrain.

One row per region, reused by every season. This is deliberately separate from
the Italy slice builder because the European run is a single 1,514-region pass,
not one country at a time.

    data/interim/europe/static/water.csv      JRC GSW 2015-2021 summer climatology
    data/interim/europe/static/landcover.csv  CORINE 2018 + SRTM90

Usage:
    .venv/bin/python scripts/build_europe_static.py --layer water
    .venv/bin/python scripts/build_europe_static.py --layer landcover
    .venv/bin/python scripts/build_europe_static.py --limit 5   # smoke test
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from wnv import landcover  # noqa: E402
from build_italy_slice import compute_water  # noqa: E402

GISCO_PATH = ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson"
INTERIM = ROOT / "data/interim"
STATIC = INTERIM / "europe" / "static"
WATER_PATH = STATIC / "water.csv"
LANDCOVER_PATH = STATIC / "landcover.csv"

WATER_FIELDS = [
    "region",
    "gsw_occurrence",
    "gsw_seasonality",
    "gsw_recurrence",
    "summer_wet_fraction",
    "summer_wet_months",
    "summer_water_std",
]


def load_regions(limit: int | None = None, countries: set[str] | None = None) -> list[dict]:
    data = json.loads(GISCO_PATH.read_text())
    regions = []
    for feature in data["features"]:
        props = feature["properties"]
        if props.get("LEVL_CODE") != 3:
            continue
        if countries and props.get("CNTR_CODE") not in countries:
            continue
        regions.append(
            {
                "code": props["NUTS_ID"],
                "name": props.get("NAME_LATN") or props.get("NUTS_NAME") or props["NUTS_ID"],
                "country": props["CNTR_CODE"],
                "geometry": feature["geometry"],
            }
        )
    regions.sort(key=lambda r: r["code"])
    return regions[:limit] if limit else regions


def write_csv(rows: dict[str, dict], path: Path, fields: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for code in sorted(rows):
            record = {"region": code, **rows[code]}
            writer.writerow({field: record.get(field, "") for field in fields})
    path.with_suffix(".meta.json").write_text(
        json.dumps(
            {
                "source": "Earth Engine",
                "regions": len(rows),
                "generated": time.strftime("%Y-%m-%d %H:%M"),
            },
            indent=2,
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layer", choices=["water", "landcover", "all"], default="all")
    parser.add_argument("--limit", type=int, default=None, help="first N regions, for a smoke test")
    parser.add_argument("--countries", default="", help="comma-separated ISO2 codes, e.g. IT,FR,DE")
    parser.add_argument("--chunk", type=int, default=20)
    parser.add_argument("--scale", type=int, default=300, help="water/land-cover analysis scale (m); 300 for the Europe-wide pass")
    args = parser.parse_args()
    STATIC.mkdir(parents=True, exist_ok=True)

    countries = {c.strip().upper() for c in args.countries.split(",") if c.strip()} or None
    regions = load_regions(args.limit, countries)
    print(f"{len(regions)} NUTS3 regions", flush=True)
    started = time.time()

    if args.layer in ("water", "all"):
        print("water: JRC GSW 1.4 annual + Jul-Sep 2015-2021", flush=True)
        water = compute_water(regions, args.scale, args.chunk)
        write_csv(water, WATER_PATH, WATER_FIELDS)
        print(f"  wrote {WATER_PATH} ({len(water)} rows) in {time.time() - started:.0f}s", flush=True)

    if args.layer in ("landcover", "all"):
        print("land cover: CORINE 2018 + SRTM90", flush=True)
        cover = landcover.landcover_fractions(regions, chunk=args.chunk, scale=100)
        terrain = landcover.elevation_stats(regions, chunk=args.chunk, scale=250)
        for code, values in terrain.items():
            cover.setdefault(code, {"region": code}).update(values)
        write_csv(cover, LANDCOVER_PATH, landcover.fields())
        print(f"  wrote {LANDCOVER_PATH} ({len(cover)} rows) in {time.time() - started:.0f}s", flush=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
