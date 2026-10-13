#!/usr/bin/env python3
"""Build the Italy land-cover layer: CORINE + a DEM -> one row per NUTS3 region.

Land cover and terrain are structural features — they describe what a region is
made of, not what it looked like in the season being predicted — so they are
computed once and reused for every year. Writes

    data/interim/italy_<year>_landcover.csv        region x land-cover fractions
    data/interim/italy_<year>_landcover.meta.json  which assets produced them

and the slice builder joins the table on the region code.

Usage:
    .venv/bin/python scripts/build_italy_landcover.py
    .venv/bin/python scripts/build_italy_landcover.py --chunk 10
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

from wnv import landcover  # noqa: E402

GISCO_PATH = ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson"
INTERIM = ROOT / "data/interim"


def load_regions(country: str) -> list[dict]:
    """NUTS3 boundaries for one country, straight from the GISCO file."""
    with GISCO_PATH.open() as handle:
        payload = json.load(handle)
    regions = []
    for feature in payload["features"]:
        properties = feature["properties"]
        if not str(properties.get("NUTS_ID", "")).startswith(country):
            continue
        regions.append({"code": properties["NUTS_ID"], "geometry": feature["geometry"]})
    return sorted(regions, key=lambda r: r["code"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2024, help="label for the output tables")
    parser.add_argument("--country", default="IT")
    parser.add_argument("--chunk", type=int, default=20, help="regions per Earth Engine request")
    args = parser.parse_args()

    if not GISCO_PATH.exists():
        print(f"missing {GISCO_PATH} — run `make slice` once to fetch the boundaries", file=sys.stderr)
        return 1

    print(f"1/3 regions: NUTS3 in {args.country}")
    regions = load_regions(args.country)
    print(f"  {len(regions)} regions")

    print(f"2/3 CORINE {landcover.CORINE_ASSET.split('/')[-1]} land cover (100 m)")
    cover = landcover.landcover_fractions(regions, chunk=args.chunk)

    print(f"3/3 elevation from {landcover.DEM_ASSET} (sampled at {landcover.DEM_SCALE} m)")
    terrain = landcover.elevation_stats(regions, chunk=args.chunk)
    for code, values in terrain.items():
        cover.setdefault(code, {"region": code}).update(values)

    path = INTERIM / f"italy_{args.year}_landcover.csv"
    fields = landcover.fields()
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for code in sorted(cover):
            row = {field: cover[code].get(field, "") for field in fields}
            writer.writerow(row)
    meta_path = path.with_suffix(".meta.json")
    meta_path.write_text(
        json.dumps(
            {
                "source": "Earth Engine",
                "landcover": landcover.CORINE_ASSET,
                "elevation": landcover.DEM_ASSET,
                "year": args.year,
                "regions": len(cover),
                "generated": time.strftime("%Y-%m-%d %H:%M"),
            },
            indent=2,
        )
    )
    print(f"  wrote {path} ({len(cover)} rows)")
    print(f"  provenance: {meta_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
