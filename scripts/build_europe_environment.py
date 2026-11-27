#!/usr/bin/env python3
"""Build the Europe-wide NUTS3 season environment layers, one file per year.

    data/interim/europe/environment/<year>.csv

Columns are the same season features used by the Italy slice: spring and
June-September temperature, humidity, wind, rainfall, and NDVI. Full JJAS values
are descriptive; they are not forecast-safe inputs for a pre-season model.

Usage:
    .venv/bin/python scripts/build_europe_environment.py --years 2022
    .venv/bin/python scripts/build_europe_environment.py --years 2016-2026
    .venv/bin/python scripts/build_europe_environment.py --years 2022 --limit 5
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
ENVIRONMENT = INTERIM / "europe" / "environment"

FIELDS = [
    "region",
    "spring_t2m_mean",
    "spring_t2m_max",
    "spring_precip_sum",
    "spring_rh_mean",
    "spring_wind_mean",
    "jjas_t2m_mean",
    "jjas_t2m_max",
    "jjas_precip_sum",
    "jjas_rh_mean",
    "jjas_wind_mean",
    "spring_ndvi_mean",
    "jjas_ndvi_mean",
    "peak_ndvi_mean",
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
                "geometry": feature["geometry"],
            }
        )
    regions.sort(key=lambda r: r["code"])
    return regions[:limit] if limit else regions


def parse_years(value: str) -> list[int]:
    years = []
    for part in value.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            years.extend(range(int(a), int(b) + 1))
        elif part:
            years.append(int(part))
    return sorted(set(years))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", default="2016-2026")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--countries", default="")
    parser.add_argument("--chunk", type=int, default=30)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    countries = {c.strip().upper() for c in args.countries.split(",") if c.strip()} or None
    years = parse_years(args.years)
    regions = load_regions(args.limit, countries)
    print(f"{len(regions)} regions; years {years}", flush=True)

    ENVIRONMENT.mkdir(parents=True, exist_ok=True)
    for year in years:
        path = ENVIRONMENT / f"{year}.csv"
        if path.exists() and not args.refresh:
            print(f"{year}: cached {path.name}", flush=True)
            continue
        started = time.time()
        print(f"{year}: climate", flush=True)
        climate_rows = climate.season_summary_from_ee(regions, year, chunk=args.chunk)
        print(f"{year}: NDVI", flush=True)
        ndvi_rows = vegetation.ndvi_stats(regions, year, chunk=args.chunk)
        merged = {r["region"]: dict(r) for r in climate_rows}
        for code, row in ndvi_rows.items():
            merged.setdefault(code, {"region": code}).update(row)
        with path.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            for code in sorted(merged):
                writer.writerow({field: merged[code].get(field, "") for field in FIELDS})
        path.with_suffix(".meta.json").write_text(
            json.dumps(
                {
                    "source": "Earth Engine",
                    "climate": "ECMWF/ERA5_LAND/DAILY_AGGR",
                    "ndvi": vegetation.NDVI_ASSET,
                    "year": year,
                    "regions": len(merged),
                    "generated": time.strftime("%Y-%m-%d %H:%M"),
                },
                indent=2,
            )
        )
        print(f"{year}: wrote {path} ({len(merged)} rows) in {time.time() - started:.0f}s", flush=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
