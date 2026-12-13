#!/usr/bin/env python3
"""Join the Europe labels, static layers and season environment into one panel.

One row per NUTS3 region x season. Missing environment files are allowed: their
columns stay blank, so the panel can be assembled while the slower Earth Engine
layers are still arriving.

    data/interim/europe/panel_2016_2026.csv
    data/interim/europe/cases_all.csv
    data/interim/europe/cases_complete.csv
    data/interim/europe/cases_total_filled.csv
    data/interim/europe/cases_total_filled_with_2026.csv
    data/interim/europe/reports/panel_coverage.md

Usage:
    .venv/bin/python scripts/build_europe_panel.py
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
EUROPE = INTERIM / "europe"
PANEL = EUROPE / "panel_2016_2026.csv"
CASES_ALL = EUROPE / "cases_all.csv"
CASES_COMPLETE = EUROPE / "cases_complete.csv"
CASES_FILLED = EUROPE / "cases_total_filled.csv"
CASES_FILLED_ALL = EUROPE / "cases_total_filled_with_2026.csv"

STATIC_FIELDS = [
    "region", "gsw_occurrence", "gsw_seasonality", "gsw_recurrence",
    "summer_wet_fraction", "summer_wet_months", "summer_water_std",
    "lc_agriculture_fraction", "lc_irrigated_fraction", "lc_rice_fraction",
    "lc_wetland_fraction", "lc_water_fraction", "lc_urban_fraction",
    "lc_forest_fraction", "elevation_mean_m", "elevation_min_m",
]
ENV_FIELDS = [
    "spring_t2m_mean", "spring_t2m_max", "spring_precip_sum", "spring_rh_mean",
    "spring_wind_mean", "jjas_t2m_mean", "jjas_t2m_max", "jjas_precip_sum",
    "jjas_rh_mean", "jjas_wind_mean", "spring_ndvi_mean", "jjas_ndvi_mean",
]
LABEL_FIELDS = [
    "affected", "affected_final", "cases_total", "cases_confirmed",
    "first_reported", "label_source", "label_status", "label_complete",
    "count_status", "zero_basis",
]
OUT_FIELDS = [
    "code", "name", "country", "country_name", "season",
    "longitude", "latitude", "area_km2",
    "population", "population_density", "elderly_fraction", "population_year",
    "gsw_occurrence", "gsw_seasonality", "gsw_recurrence",
    "summer_wet_fraction", "summer_wet_months", "summer_water_std",
    "summer_water_km2",
    "lc_agriculture_fraction", "lc_irrigated_fraction", "lc_rice_fraction",
    "lc_wetland_fraction", "lc_water_fraction", "lc_urban_fraction",
    "lc_forest_fraction", "elevation_mean_m", "elevation_min_m",
    "spring_t2m_mean", "spring_t2m_max", "spring_precip_sum", "spring_rh_mean",
    "spring_wind_mean", "jjas_t2m_mean", "jjas_t2m_max", "jjas_precip_sum",
    "jjas_rh_mean", "jjas_wind_mean", "spring_ndvi_mean", "jjas_ndvi_mean",
    "affected", "affected_final", "cases_total", "cases_confirmed",
    "first_reported", "label_source", "label_status", "label_complete",
    "count_status", "zero_basis",
]
FILLED_FIELDS = [field for field in OUT_FIELDS if field != "cases_total"] + ["cases_total"]


def read_csv(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, default=PANEL)
    args = parser.parse_args()
    started = time.time()
    (EUROPE / "reports").mkdir(parents=True, exist_ok=True)

    regions = {r["code"]: r for r in read_csv(EUROPE / "regions.csv")}
    labels = read_csv(EUROPE / "labels.csv")
    static = {r["region"]: r for r in read_csv(EUROPE / "static" / "water.csv")}
    land = {r["region"]: r for r in read_csv(EUROPE / "static" / "landcover.csv")}
    for code, row in land.items():
        static.setdefault(code, {"region": code}).update(row)

    env_by_year = {}
    for year in range(2016, 2027):
        path = EUROPE / "environment" / f"{year}.csv"
        if path.exists():
            env_by_year[year] = {r["region"]: r for r in read_csv(path)}

    rows = []
    for label in labels:
        code = label["code"]
        region = regions.get(code, {})
        season = int(label["season"])
        row = {
            "code": code,
            "name": region.get("name", ""),
            "country": region.get("country", code[:2]),
            "country_name": region.get("country_name", ""),
            "season": season,
            "longitude": region.get("longitude", ""),
            "latitude": region.get("latitude", ""),
            "area_km2": region.get("area_km2", ""),
        }
        row.update({field: label.get(field, "") for field in LABEL_FIELDS})
        row.update({field: static.get(code, {}).get(field, "") for field in STATIC_FIELDS if field != "region"})
        row.update({field: env_by_year.get(season, {}).get(code, {}).get(field, "") for field in ENV_FIELDS})

        pop = label.get("population", "")
        area = region.get("area_km2", "")
        row["population"] = pop
        row["population_density"] = round(float(pop) / float(area), 2) if pop and area else ""
        row["elderly_fraction"] = label.get("elderly_fraction", "")
        row["population_year"] = label.get("population_year", "")
        fraction = row.get("summer_wet_fraction", "")
        row["summer_water_km2"] = round(float(fraction) * float(area), 2) if fraction and area else ""
        rows.append(row)

    with args.panel.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    cases = [row for row in rows if row["cases_total"] != ""]
    complete = [row for row in cases if row["count_status"] != "incomplete_season"]
    for path, subset in ((CASES_ALL, cases), (CASES_COMPLETE, complete)):
        with path.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=OUT_FIELDS)
            writer.writeheader()
            writer.writerows(subset)

    def known_total(row: dict) -> str | None:
        if row["label_status"] == "observed_zero":
            return "0"
        if row["label_status"] == "observed" and row["cases_total"] != "":
            return row["cases_total"]
        return None

    filled = []
    for row in rows:
        if row["season"] == 2024:
            continue
        value = known_total(row)
        if value is None:
            continue
        copy = dict(row)
        copy["cases_total"] = value
        filled.append(copy)
    filled_primary = [row for row in filled if row["season"] != 2026]
    for path, subset in ((CASES_FILLED, filled_primary), (CASES_FILLED_ALL, filled)):
        with path.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=FILLED_FIELDS)
            writer.writeheader()
            writer.writerows(subset)

    # Coverage report, including which feature families are present.
    by_season = defaultdict(list)
    for row in rows:
        by_season[row["season"]].append(row)
    report = [
        "# Europe NUTS3 panel — assembly coverage",
        "",
        f"Built by `scripts/build_europe_panel.py` in {time.time() - started:.1f} s. "
        f"Rows: **{len(rows):,}**; regions: **{len(regions):,}**; seasons: **2016–2026**.",
        "",
        "| Season | Rows | Observed labels | Affected | Counts present | Water | Land cover | Environment |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for season in range(2016, 2027):
        rr = by_season.get(season, [])
        observed = [r for r in rr if r["label_status"] != "not_covered"]
        affected = sum(1 for r in observed if r["affected"] == "1")
        counts = sum(1 for r in rr if r["cases_total"] != "")
        water = sum(1 for r in rr if r["gsw_occurrence"] != "")
        land_n = sum(1 for r in rr if r.get("lc_agriculture_fraction", "") != "")
        env = sum(1 for r in rr if r.get("spring_t2m_mean", "") != "")
        report.append(
            f"| {season} | {len(rr):,} | {len(observed):,} | {affected:,} | {counts:,} | {water:,} | {land_n:,} | {env:,} |"
        )
    report += [
        "",
        "## Feature families",
        "",
        "- **Static:** long-term water, summer-water climatology, land cover, terrain.",
        "- **Season:** spring and full JJAS climate and NDVI; descriptive, not forecast-safe.",
        "- **Labels:** 2016–2020 Atlas final snapshots, 2021–2023 annual tables, 2024–2026 vintages.",
        "",
        "<!-- prose-ok: coverage legend -->",
        "A blank label marks a country outside the source's coverage. A blank "
        "environment cell marks a layer that has not been built yet.",
        "",
    ]
    (EUROPE / "reports" / "panel_coverage.md").write_text("\n".join(report))
    print(f"wrote {args.panel} ({len(rows):,} rows)")
    print(f"wrote {CASES_ALL} ({len(cases):,} rows)")
    print(f"wrote {CASES_COMPLETE} ({len(complete):,} rows)")
    print(f"wrote {CASES_FILLED} ({len(filled_primary):,} rows)")
    print(f"wrote {CASES_FILLED_ALL} ({len(filled):,} rows)")
    print("wrote data/interim/europe/reports/panel_coverage.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
