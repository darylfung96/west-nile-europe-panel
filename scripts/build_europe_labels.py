#!/usr/bin/env python3
"""Build the Europe-wide NUTS3 x season label inventory, 2016-2026.

This is the first step of the European panel. It deliberately stops before the
environment layers: first establish which regions and seasons have a trustworthy
label, which countries ECDC actually covers, and where counts are missing.

Outputs
-------
data/interim/europe/regions.csv              one row per NUTS3 region in GISCO 2021
data/interim/europe/labels.csv               one row per region x season, 2016-2026
data/interim/europe/reports/label_coverage.md coverage and caveats

Label sources, in order of preference
-------------------------------------
2016-2020  ECDC Atlas final weekly snapshot of the season (NUTS3 rows only)
2021-2023  ECDC annual regional tables (NUTS3 rows only)
2024-2026  archived ECDC weekly report vintages (NUTS3 place codes only)

A region absent from a source is a zero only when its country is covered by that
source. Countries outside ECDC reporting stay blank, not zero.

Usage:
    .venv/bin/python scripts/build_europe_labels.py
    .venv/bin/python scripts/build_europe_labels.py --skip-population
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import ssl
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
EUROPE = INTERIM / "europe"
GISCO_PATH = RAW / "gisco" / "NUTS_RG_01M_2021_4326_LEVL_3.geojson"
ATLAS_PATH = INTERIM / "atlas_long.csv"
ANNUAL_PATH = INTERIM / "ecdc_annual_long.csv"
VINTAGES_PATH = INTERIM / "vintages_long.csv"

POP_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    "demo_r_pjanaggr3?format=JSON&lang=EN&sex=T&age={age}&time={year}"
)
POP_DIR = RAW / "eurostat" / "europe_population"
ZERO_BASIS = {
    "total_and_confirmed": "published",
    "total_only": "published",
    "observed_zero": "inferred",
    "not_covered": "none",
    "incomplete_season": "none",
    "no_counts": "none",
}

YEARS = list(range(2016, 2027))

COUNTRY_NAMES = {
    "AL": "Albania", "AT": "Austria", "BE": "Belgium", "BG": "Bulgaria",
    "CH": "Switzerland", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany",
    "DK": "Denmark", "EE": "Estonia", "EL": "Greece", "ES": "Spain",
    "FI": "Finland", "FR": "France", "HR": "Croatia", "HU": "Hungary",
    "IE": "Ireland", "IS": "Iceland", "IT": "Italy", "LI": "Liechtenstein",
    "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "ME": "Montenegro",
    "MK": "North Macedonia", "MT": "Malta", "NL": "Netherlands", "NO": "Norway",
    "PL": "Poland", "PT": "Portugal", "RO": "Romania", "RS": "Serbia",
    "SE": "Sweden", "SI": "Slovenia", "SK": "Slovakia", "TR": "Türkiye",
    "UK": "United Kingdom",
}
NAME_TO_CODE = {v: k for k, v in COUNTRY_NAMES.items()}

EARTH_RADIUS_M = 6_371_007.2


def _ssl_context():
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return None


def fetch(url: str, path: Path) -> Path:
    if not path.exists() or path.stat().st_size == 0:
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"  downloading {url.rsplit('/', 1)[-1]} ...", flush=True)
        with urllib.request.urlopen(url, timeout=900, context=_ssl_context()) as response:
            path.write_bytes(response.read())
    return path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


# ------------------------------------------------------------------ geometry


def ring_area_m2(ring: list) -> float:
    total = 0.0
    for i in range(len(ring) - 1):
        lon1, lat1 = math.radians(ring[i][0]), math.radians(ring[i][1])
        lon2, lat2 = math.radians(ring[i + 1][0]), math.radians(ring[i + 1][1])
        total += (lon2 - lon1) * (2 + math.sin(lat1) + math.sin(lat2))
    return abs(total) * EARTH_RADIUS_M**2 / 2.0


def geometry_area_km2(geometry: dict) -> float:
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    total = 0.0
    for polygon in polygons:
        total += ring_area_m2(polygon[0])
        for hole in polygon[1:]:
            total -= ring_area_m2(hole)
    return total / 1e6


def ring_centroid(ring: list) -> tuple[float, float]:
    area = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        cross = x0 * y1 - x1 * y0
        area += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if area == 0:
        return ring[0][0], ring[0][1]
    return cx / (3 * area), cy / (3 * area)


def geometry_centroid(geometry: dict) -> tuple[float, float]:
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    best = max(
        polygons,
        key=lambda p: abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p[0], p[0][1:] + p[0][:1]))),
    )
    return ring_centroid(best[0])


def load_regions() -> list[dict]:
    data = json.loads(GISCO_PATH.read_text())
    regions = []
    for feature in data["features"]:
        props = feature["properties"]
        if props.get("LEVL_CODE") != 3:
            continue
        area = float(props.get("AREA_KM2") or 0.0) or geometry_area_km2(feature["geometry"])
        lon, lat = geometry_centroid(feature["geometry"])
        regions.append(
            {
                "code": props["NUTS_ID"],
                "name": props.get("NAME_LATN") or props.get("NUTS_NAME") or props["NUTS_ID"],
                "country": props["CNTR_CODE"],
                "country_name": COUNTRY_NAMES.get(props["CNTR_CODE"], props["CNTR_CODE"]),
                "area_km2": round(area, 2),
                "longitude": round(lon, 4),
                "latitude": round(lat, 4),
            }
        )
    return sorted(regions, key=lambda r: r["code"])


# --------------------------------------------------------------- population


def load_population(year: int, age: str) -> dict[str, int]:
    path = POP_DIR / f"demo_r_pjanaggr3_{year}_{age}.json"
    url = POP_URL.format(age=age, year=year)
    fetch(url, path)
    data = json.loads(path.read_text())
    varying = [d for d, s in zip(data["id"], data["size"]) if s > 1]
    if varying != ["geo"]:
        raise SystemExit(f"unexpected Eurostat dimensions for {year}/{age}: {varying}")
    values = data["value"]
    out = {}
    for code, position in data["dimension"]["geo"]["category"]["index"].items():
        value = values.get(str(position))
        if value is not None:
            out[code] = int(value)
    return out


# ------------------------------------------------------------------- labels


def parse_day_month(value: str, year: int) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    for fmt in ("%d/%m", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            parsed = time.strptime(value, fmt)
            if fmt == "%d/%m":
                return f"{year:04d}-{parsed.tm_mon:02d}-{parsed.tm_mday:02d}"
            return time.strftime("%Y-%m-%d", parsed)
        except ValueError:
            continue
    return ""


def atlas_labels(regions: list[dict]) -> tuple[list[dict], dict]:
    """Final Atlas snapshot per season, NUTS3 rows only."""
    nuts3 = {r["code"] for r in regions}
    rows = list(csv.DictReader(ATLAS_PATH.open()))
    rows = [r for r in rows if r["region_code"] in nuts3]
    snapshots_by_year = defaultdict(set)
    for r in rows:
        snapshots_by_year[r["snapshot"][:4]].add(r["snapshot"])

    out = []
    coverage = {}
    for year in range(2016, 2021):
        snaps = sorted(snapshots_by_year.get(str(year), []))
        if not snaps:
            continue
        final = snaps[-1]
        # Population rows tell us which countries the Atlas actually covers.
        covered = {
            r["region_code"][:2]
            for r in rows
            if r["snapshot"] == final and "population" in r["indicator"].lower()
        }
        coverage[year] = covered
        selected = [
            r for r in rows
            if r["snapshot"] == final
            and (
                (year == 2016 and r["indicator"] in ("Cases current season", "First case reported (day/month)"))
                or (
                    year >= 2017
                    and r["indicator"] in (
                        "Human cases",
                        "Confirmed human cases current season",
                        "First human case reported",
                    )
                )
            )
        ]
        by_region = defaultdict(list)
        for r in selected:
            by_region[r["region_code"]].append(r)
        for code, rs in by_region.items():
            latest = max(r["time"] for r in rs)
            at_latest = [r for r in rs if r["time"] == latest]
            cases = [r for r in at_latest if r["indicator"] in ("Cases current season", "Human cases")]
            confirmed = [
                r for r in at_latest
                if r["indicator"] in ("Confirmed human cases current season",)
            ]
            first = [
                r for r in at_latest
                if r["indicator"] in ("First case reported (day/month)", "First human case reported")
            ]
            total_value = int(float(cases[0]["num_value"])) if cases and cases[0]["num_value"] else 0
            confirmed_value = (
                int(float(confirmed[0]["num_value"]))
                if confirmed and confirmed[0]["num_value"]
                else None
            )
            first_value = parse_day_month(first[0]["txt_value"], year) if first else ""
            out.append(
                {
                    "code": code,
                    "season": year,
                    "affected": 1 if total_value > 0 else 0,
                    "affected_final": 1 if total_value > 0 else 0,
                    "cases_total": total_value,
                    "cases_confirmed": confirmed_value if confirmed_value is not None else "",
                    "first_reported": first_value,
                    "label_source": f"ECDC Atlas {final}",
                    "label_status": "observed",
                    "label_complete": 1,
                    "count_status": "total_and_confirmed",
                }
            )
    return out, coverage


def annual_labels(regions: list[dict]) -> tuple[list[dict], dict]:
    nuts3 = {r["code"] for r in regions}
    rows = [r for r in csv.DictReader(ANNUAL_PATH.open()) if r["level"] == "nuts3" and r["region_code"] in nuts3]
    coverage = defaultdict(set)
    for r in rows:
        coverage[int(r["season"])].add(r["region_code"][:2])
    out = []
    for r in rows:
        total = int(r["cases_total"]) if r["cases_total"] else 0
        confirmed = int(r["cases_confirmed"]) if r["cases_confirmed"] else ""
        out.append(
            {
                "code": r["region_code"],
                "season": int(r["season"]),
                "affected": 1 if total > 0 else 0,
                "affected_final": 1 if total > 0 else 0,
                "cases_total": total,
                "cases_confirmed": confirmed,
                "first_reported": r["first_case_date"],
                "label_source": f"ECDC annual {r['source']}",
                "label_status": "observed",
                "label_complete": 1,
                "count_status": "total_and_confirmed" if confirmed != "" else "total_only",
            }
        )
    return out, dict(coverage)


def vintage_labels(regions: list[dict]) -> tuple[list[dict], dict]:
    nuts3 = {r["code"] for r in regions}
    rows = [r for r in csv.DictReader(VINTAGES_PATH.open()) if r["place_code"] in nuts3]
    by_season = defaultdict(list)
    for r in rows:
        dt = date.fromisoformat(r["vintage_date"])
        season = dt.year if dt.month >= 7 else dt.year - 1
        if season in (2024, 2025, 2026):
            by_season[season].append(r)

    out = []
    coverage = {}
    for season in (2024, 2025, 2026):
        rs = by_season.get(season, [])
        coverage[season] = {r["place_code"][:2] for r in rs}
        by_code = defaultdict(list)
        for r in rs:
            by_code[r["place_code"]].append(r)
        for code, crs in by_code.items():
            crs.sort(key=lambda r: r["vintage_date"])
            first_seen = crs[0]["vintage_date"]
            last = crs[-1]
            total = ""
            confirmed = ""
            probable = ""
            for r in crs:
                if r["total_cases"].strip():
                    total = int(r["total_cases"])
                if r["confirmed_cases"].strip():
                    confirmed = int(r["confirmed_cases"])
                if r["probable_cases"].strip():
                    probable = int(r["probable_cases"])
            if total == "" and (confirmed != "" or probable != ""):
                total = (confirmed or 0) + (probable or 0)
            if season == 2026:
                complete = 0
                count_status = "incomplete_season"
            elif season == 2024:
                complete = 1
                count_status = "no_counts"
            else:
                complete = 1
                count_status = "total_and_confirmed" if confirmed != "" else "total_only"
            out.append(
                {
                    "code": code,
                    "season": season,
                    "affected": 1,
                    "affected_final": 1 if last["vintage_date"] == crs[-1]["vintage_date"] else 0,
                    "cases_total": total,
                    "cases_confirmed": confirmed,
                    "first_reported": first_seen,
                    "label_source": f"ECDC vintages through {last['vintage_date']}",
                    "label_status": "observed",
                    "label_complete": complete,
                    "count_status": count_status,
                }
            )
    return out, coverage


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-population", action="store_true", help="labels only; do not fetch Eurostat")
    args = parser.parse_args()
    started = time.time()

    if not GISCO_PATH.exists():
        print(f"missing {GISCO_PATH}; run the Italy slice once to fetch boundaries", file=sys.stderr)
        return 1
    for path in (ATLAS_PATH, ANNUAL_PATH, VINTAGES_PATH):
        if not path.exists():
            print(f"missing {path}", file=sys.stderr)
            return 1

    EUROPE.mkdir(parents=True, exist_ok=True)
    (EUROPE / "reports").mkdir(exist_ok=True)

    print("1/5 regions")
    regions = load_regions()
    print(f"  {len(regions)} NUTS3 regions in {len({r['country'] for r in regions})} countries")
    fields = ["code", "name", "country", "country_name", "area_km2", "longitude", "latitude"]
    with (EUROPE / "regions.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(regions)

    print("2/5 population")
    population = {}
    if not args.skip_population:
        for year in range(2016, 2026):
            total = load_population(year, "TOTAL")
            elderly = load_population(year, "Y_GE65")
            population[year] = {"total": total, "elderly": elderly}
            print(f"  {year}: {len(total)} total rows, {len(elderly)} 65+ rows", flush=True)
        # 2026 population is not published yet; reuse 2025 and record it.
        population[2026] = population[2025]
    else:
        print("  skipped")

    print("3/5 label sources")
    atlas, atlas_cov = atlas_labels(regions)
    annual, annual_cov = annual_labels(regions)
    vintages, vintage_cov = vintage_labels(regions)
    labels = {(r["code"], r["season"]): r for r in atlas + annual + vintages}
    print(f"  Atlas {len(atlas)} rows; annual {len(annual)}; vintages {len(vintages)}")

    print("4/5 complete region x season grid")
    rows = []
    for season in YEARS:
        if season <= 2020:
            covered = atlas_cov.get(season, set())
            default_source = "ECDC Atlas"
        elif season <= 2023:
            covered = annual_cov.get(season, set())
            default_source = "ECDC annual"
        else:
            covered = vintage_cov.get(season, set())
            default_source = "ECDC vintages"
        for region in regions:
            key = (region["code"], season)
            row = {
                "code": region["code"],
                "season": season,
                "country": region["country"],
                "affected": "",
                "affected_final": "",
                "cases_total": "",
                "cases_confirmed": "",
                "first_reported": "",
                "label_source": default_source,
                "label_status": "not_covered",
                "label_complete": 0,
                "count_status": "not_covered",
                "population": "",
                "elderly_fraction": "",
                "population_year": "",
            }
            if region["country"] in covered:
                row.update(
                    affected=0,
                    affected_final=0,
                    label_status="observed_zero",
                    label_complete=1 if season <= 2025 else 0,
                    count_status="observed_zero",
                )
            if key in labels:
                row.update(labels[key])
            if population:
                pop_year = season if season in population else 2025
                total = population[pop_year]["total"].get(region["code"])
                old = population[pop_year]["elderly"].get(region["code"])
                if total:
                    row["population"] = total
                    row["population_year"] = pop_year
                if total and old:
                    row["elderly_fraction"] = round(old / total, 4)
            rows.append(row)

    # A zero is only as strong as the frame it sits in. `zero_basis` records that
    # in one column so the caller can see whether an absent region was read as a
    # zero inside a covered country, or simply never covered.
    for row in rows:
        row["zero_basis"] = ZERO_BASIS[row["count_status"]]

    label_fields = [
        "code", "season", "country", "affected", "affected_final",
        "cases_total", "cases_confirmed", "first_reported",
        "label_source", "label_status", "label_complete", "count_status",
        "zero_basis",
        "population", "elderly_fraction", "population_year",
    ]
    with (EUROPE / "labels.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=label_fields)
        writer.writeheader()
        writer.writerows(rows)

    print("5/5 coverage report")
    by_season = defaultdict(list)
    for row in rows:
        by_season[row["season"]].append(row)
    report = [
        "# Europe NUTS3 label inventory, 2016–2026",
        "",
        f"Built by `scripts/build_europe_labels.py` in {time.time() - started:.0f} s. "
        f"Regions: **{len(regions)}** in **{len({r['country'] for r in regions})}** NUTS3 countries. "
        f"Rows: **{len(rows):,}**.",
        "",
        "<!-- prose-ok: coverage definition -->",
        "A blank outcome marks a country outside the source's coverage. Inside a "
        "covered country, an absent region is 0.",
        "",
        "| Season | Source | Covered countries | Observed regions | Affected | Counts |",
        "|---|---|---:|---:|---:|---|",
    ]
    for season in YEARS:
        rr = by_season[season]
        observed = [r for r in rr if r["label_status"] != "not_covered"]
        affected = sum(1 for r in observed if r["affected"] == 1)
        count_status = Counter(r["count_status"] for r in observed)
        covered_n = len({r["country"] for r in observed})
        source = rr[0]["label_source"] if rr else ""
        counts = ", ".join(f"{k}={v}" for k, v in sorted(count_status.items()))
        report.append(
            f"| {season} | {source} | {covered_n} | {len(observed):,} | {affected:,} | {counts} |"
        )
    report += [
        "",
        "## Known gaps",
        "",
        "- **2016–2020:** only NUTS3 codes that match GISCO 2021; GAUL/other codes are excluded.",
        "- **2021–2023:** only NUTS3 rows in the annual tables; GAUL1 and country-level rows are excluded.",
        "- **2024:** binary only; every captured count field is empty.",
        "- **2025:** `cases_total` is confirmed plus probable when ECDC omits a total.",
        "- **2026:** incomplete season; counts are as reported through the latest capture.",
        "- **Population 2026:** Eurostat has not published it; 2025 population is reused.",
        "",
        "## Files",
        "",
        f"- `data/interim/europe/regions.csv` — {len(regions):,} regions",
        f"- `data/interim/europe/labels.csv` — {len(rows):,} region-season rows",
        "",
        f"Inputs: `{GISCO_PATH.name}` sha256 `{sha(GISCO_PATH)}…`, "
        f"`{ATLAS_PATH.name}` sha256 `{sha(ATLAS_PATH)}…`, "
        f"`{ANNUAL_PATH.name}` sha256 `{sha(ANNUAL_PATH)}…`, "
        f"`{VINTAGES_PATH.name}` sha256 `{sha(VINTAGES_PATH)}…`.",
        "",
    ]
    (EUROPE / "reports" / "label_coverage.md").write_text("\n".join(report))
    print(f"  wrote data/interim/europe/labels.csv ({len(rows):,} rows)")
    print("  wrote data/interim/europe/reports/label_coverage.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
