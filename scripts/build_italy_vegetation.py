#!/usr/bin/env python3
"""Build the Italy vegetation layer: MODIS NDVI -> one row per NUTS3 region.

Seasonal greenness for the same windows as the climate features (April-May,
June-September, plus the growing-season peak). Unlike land cover, this varies
year to year, so the table is year-stamped.

    data/interim/italy_<year>_vegetation.csv        region x season NDVI
    data/interim/italy_<year>_vegetation.meta.json  which asset produced it

Usage:
    .venv/bin/python scripts/build_italy_vegetation.py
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

from wnv import climate, vegetation  # noqa: E402

GISCO_PATH = ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson"
INTERIM = ROOT / "data/interim"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--country", default="IT")
    parser.add_argument("--chunk", type=int, default=20, help="regions per Earth Engine request")
    args = parser.parse_args()

    if not GISCO_PATH.exists():
        print(f"missing {GISCO_PATH} — run `make slice` once to fetch the boundaries", file=sys.stderr)
        return 1

    print(f"1/2 regions: NUTS3 in {args.country}")
    regions = climate.load_regions_geojson(GISCO_PATH, args.country)
    print(f"  {len(regions)} regions")

    print(f"2/2 NDVI from {vegetation.NDVI_ASSET} ({vegetation.NDVI_SCALE} m, 16-day composites)")
    stats = vegetation.ndvi_stats(regions, args.year, chunk=args.chunk)

    path = INTERIM / f"italy_{args.year}_vegetation.csv"
    fields = vegetation.fields()
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for code in sorted(stats):
            writer.writerow({field: stats[code].get(field, "") for field in fields})
    path.with_suffix(".meta.json").write_text(
        json.dumps(
            {
                "source": "Earth Engine",
                "dataset": vegetation.NDVI_ASSET,
                "year": args.year,
                "regions": len(stats),
                "generated": time.strftime("%Y-%m-%d %H:%M"),
            },
            indent=2,
        )
    )
    print(f"  wrote {path} ({len(stats)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
