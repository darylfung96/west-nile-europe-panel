#!/usr/bin/env python3
"""Build the Italy climate layer: ERA5-Land daily statistics -> NUTS3 x ISO week.

Downloads five daily fields for one year from the Copernicus Climate Data Store
(cached under ``data/raw/era5/``, which is not versioned because it is large and
re-downloadable), aggregates them to the 107 Italian NUTS3 regions and to ISO
weeks, and writes two tables into ``data/interim/``:

    italy_<year>_weekly_climate.csv    region x week, the panel grain
    italy_<year>_climate_season.csv    region x season summary, for the join

Usage:
    .venv/bin/python scripts/build_italy_climate.py
    .venv/bin/python scripts/build_italy_climate.py --year 2024
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv import climate  # noqa: E402

GISCO_PATH = ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson"
CACHE_DIR = ROOT / "data/raw/era5"

WEEKLY_FIELDS = [
    "region",
    "iso_year",
    "iso_week",
    "week_start",
    "days",
    "t2m_mean",
    "t2m_max",
    "t2m_min",
    "d2m_mean",
    "rh_mean",
    "wind_mean",
    "precip_sum",
]
SEASON_FIELDS = [
    "region",
    "spring_t2m_mean",
    "spring_t2m_max",
    "spring_precip_sum",
    "jjas_t2m_mean",
    "jjas_t2m_max",
    "jjas_precip_sum",
    "spring_rh_mean",
    "jjas_rh_mean",
    "spring_wind_mean",
    "jjas_wind_mean",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Italy ERA5-Land climate layer.")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--country", default="IT")
    parser.add_argument(
        "--source",
        choices=["auto", "cds", "ee"],
        default="auto",
        help="cds = Copernicus download (authoritative, can queue for long); "
        "ee = Earth Engine daily aggregates (same product, fast); "
        "auto = cds when the downloads are already cached, else ee",
    )
    args = parser.parse_args()

    if not GISCO_PATH.exists():
        raise SystemExit(
            f"{GISCO_PATH.relative_to(ROOT)} missing — run scripts/build_italy_slice.py first"
        )
    regions = climate.load_regions_geojson(GISCO_PATH, args.country)
    print(f"1/3 regions: {len(regions)} NUTS3 in {args.country}")

    cached = all(
        (CACHE_DIR / f"{variable}_{statistic}_{args.year}.nc").exists()
        for variable, statistic in climate.WANTED
    )
    source = args.source
    if source == "auto":
        source = "cds" if cached else "ee"
        print(f"2/3 source: {source} ({'downloads cached' if cached else 'CDS queue not finished'})")
    else:
        print(f"2/3 source: {source}")

    season_path = ROOT / f"data/interim/italy_{args.year}_climate_season.csv"
    provenance = {
        "source": source,
        "dataset": climate.DATASET if source == "cds" else "ECMWF/ERA5_LAND/DAILY_AGGR (Earth Engine)",
        "year": args.year,
        "regions": len(regions),
        "generated": time.strftime("%Y-%m-%d %H:%M"),
    }
    if source == "cds":
        weekly = climate.build_weekly_table(regions, args.year, CACHE_DIR)
        print("3/3 weekly + season tables")
        weekly_path = ROOT / f"data/interim/italy_{args.year}_weekly_climate.csv"
        climate.write_csv(weekly, weekly_path, WEEKLY_FIELDS)
        weekly_path.with_suffix(".meta.json").write_text(
            json.dumps(dict(provenance, table="weekly"), indent=2)
        )
        climate.write_csv(climate.season_summary(weekly), season_path, SEASON_FIELDS)
        weeks = sorted({(row["iso_year"], row["iso_week"]) for row in weekly})
        print(f"  {len(regions)} regions x {len(weeks)} ISO weeks")
    else:
        print("3/3 weekly table + season summary (Earth Engine)")
        weekly_path = ROOT / f"data/interim/italy_{args.year}_weekly_climate.csv"
        weekly = climate.weekly_table_from_ee(regions, args.year)
        climate.write_csv(weekly, weekly_path, WEEKLY_FIELDS)
        season = climate.season_summary_from_ee(regions, args.year)
        climate.write_csv(season, season_path, SEASON_FIELDS)
        # Cross-check: the season summary rebuilt from the weekly table should
        # match the one computed on the raw window. A large gap means one of the
        # two aggregations is wrong, so it is reported rather than assumed.
        derived = {row["region"]: row for row in climate.season_summary(weekly)}
        for field in ("spring_t2m_mean", "jjas_t2m_mean", "jjas_precip_sum"):
            direct = {row["region"]: row.get(field) for row in season}
            gaps = [
                abs(direct[code] - derived[code][field])
                for code in direct
                if isinstance(direct[code], (int, float))
                and isinstance(derived.get(code, {}).get(field), (int, float))
            ]
            if gaps:
                print(f"  check {field}: mean |weekly - window| = {sum(gaps)/len(gaps):.3f}, max {max(gaps):.3f}")
    season_path.with_suffix(".meta.json").write_text(json.dumps(provenance, indent=2))
    print(f"  provenance: {season_path.with_suffix('.meta.json').name} ({provenance['source']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
