#!/usr/bin/env python3
"""Build an Italy x season vertical slice: the first end-to-end join of the panel.

One country, one season, every source we intend to use at European scale:

  boundaries   GISCO NUTS3 polygons (1:1M, NUTS 2021)      data/raw/gisco/
  population   Eurostat demo_r_pjanaggr3 (1 Jan of season)   data/raw/eurostat/
  water        JRC Global Surface Water via Earth Engine     computed here
  outcome      ECDC annual table, or weekly vintages for 2024

The point is not the numbers yet -- it is to prove that the joins hold and to
see, source by source, where they fail. Everything is written to
``data/interim/`` (regenerable, not versioned) and described in the coverage
report next to it.

Two properties of the inputs shape the design:

* JRC Global Surface Water 1.4 ends in 2021 (454 monthly images, 1984-03 to
  2021-12), so summer water is a 2015-2021 July-September **climatology**, not a
  measurement of the target season. That is also the forecast-safe choice: no
  feature uses information from the season being predicted.
* The 2024 ECDC vintages carry no case counts, only affected/not, so the
  outcome is the paper's primary one: at least one human case in the season.

Usage:
    .venv/bin/python scripts/build_italy_slice.py --year 2022
    .venv/bin/python scripts/build_italy_slice.py --year 2024 --refresh
    .venv/bin/python scripts/build_italy_slice.py --water-scale 30
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"

GISCO_URL = (
    "https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/"
    "NUTS_RG_01M_2021_4326_LEVL_3.geojson"
)
GISCO_PATH = RAW / "gisco" / "NUTS_RG_01M_2021_4326_LEVL_3.geojson"
EUROSTAT_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    "demo_r_pjanaggr3?format=JSON&lang=EN&sex=T&age=TOTAL&time=2024"
)
EUROSTAT_PATH = RAW / "eurostat" / "demo_r_pjanaggr3_2024.json"
#: The same table also carries Y_LT15 / Y15-64 / Y_GE65: the elderly share is
#: the one age structure that matters for West Nile severity.
EUROSTAT_ELDERLY_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    "demo_r_pjanaggr3?format=JSON&lang=EN&sex=T&age=Y_GE65&time=2024"
)
EUROSTAT_ELDERLY_PATH = RAW / "eurostat" / "demo_r_pjanaggr3_2024_age65.json"

WATER_CACHE = INTERIM / "italy_2024_water.csv"
SLICE_PATH = INTERIM / "italy_2024_slice.csv"
COVERAGE_PATH = INTERIM / "italy_2024_coverage.md"

#: July-September years used for the summer-water climatology (GSW ends 2021).
WATER_WINDOW = (2015, 2021)

#: At 100 m the regional means agree with 30 m to within a few per cent at a
#: sixth of the cost -- checked on Italian regions before the full run.
WATER_SCALE = 100

WATER_FIELDS = [
    "code",
    "gsw_occurrence",
    "gsw_seasonality",
    "gsw_recurrence",
    "summer_wet_fraction",
    "summer_wet_months",
    "summer_water_std",
]

COUNTRY_NAMES = {"IT": "Italy"}


# --------------------------------------------------------------------------- io


def _ssl_context():
    """Prefer certifi: macOS's own bundle lags several 2025 intermediates.

    Without this, a fresh Eurostat or GISCO download fails with
    "[SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer certificate"
    while curl succeeds — the same trap the vintage harvester hit.
    """
    try:
        import ssl

        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return None


def fetch(url: str, path: Path) -> Path:
    """Download ``url`` to ``path`` if absent, then record its provenance."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"  downloading {url.rsplit('/', 1)[-1]} ...", flush=True)
        with urllib.request.urlopen(
            url, timeout=900, context=_ssl_context()
        ) as response, path.open("wb") as out:
            out.write(response.read())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = path.parent / "MANIFEST.md"
    text = manifest.read_text() if manifest.exists() else ""
    if f"`{path.name}`" not in text:
        with manifest.open("a") as fh:
            if not text:
                fh.write("# Retrieval manifest\n\nWritten by `scripts/build_italy_slice.py`.\n\n")
            fh.write(
                f"- `{path.name}` — {path.stat().st_size:,} bytes — "
                f"sha256 `{digest[:16]}…`\n  source: {url}\n"
            )
    return path


def sha_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- input layers


#: Authalic radius of the Earth (m); matches ellipsoidal areas to within ~0.1 %.
EARTH_RADIUS_M = 6_371_007.2


def ring_area_m2(ring: list) -> float:
    """Spherical area of a closed lon/lat ring (standard excess formula)."""
    total = 0.0
    for i in range(len(ring) - 1):
        lon1, lat1 = math.radians(ring[i][0]), math.radians(ring[i][1])
        lon2, lat2 = math.radians(ring[i + 1][0]), math.radians(ring[i + 1][1])
        total += (lon2 - lon1) * (2 + math.sin(lat1) + math.sin(lat2))
    return abs(total) * EARTH_RADIUS_M**2 / 2.0


def geometry_area_km2(geometry: dict) -> float:
    """Area of a GeoJSON Polygon or MultiPolygon, holes subtracted."""
    polygons = (
        geometry["coordinates"]
        if geometry["type"] == "MultiPolygon"
        else [geometry["coordinates"]]
    )
    total = 0.0
    for polygon in polygons:
        total += ring_area_m2(polygon[0])
        for hole in polygon[1:]:
            total -= ring_area_m2(hole)
    return total / 1e6


def ring_centroid(ring: list) -> tuple[float, float]:
    """Area-weighted centroid of one ring (shoelace formula), in degrees."""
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
    """Centroid of the largest ring: island regions stand for their mainland.

    A point feature, not a geometric exactness: it locates the region for
    distance-style features, where the largest polygon is the meaningful one.
    """
    polygons = (
        [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    )
    best: tuple[float, list] | None = None
    for polygon in polygons:
        outer = polygon[0]
        area = abs(
            sum(
                x0 * y1 - x1 * y0
                for (x0, y0), (x1, y1) in zip(outer, outer[1:] + outer[:1])
            )
        ) / 2
        if best is None or area > best[0]:
            best = (area, outer)
    longitude, latitude = ring_centroid(best[1])
    return longitude, latitude


def load_regions(country: str) -> list[dict]:
    """NUTS3 regions for one country: code, name, area, geometry.

    GISCO leaves ``AREA_KM2`` empty for Italian NUTS3, so the area is computed
    from the geometry (checked against published province areas: within 0.3 %).
    """
    data = json.loads(GISCO_PATH.read_text())
    regions = []
    for feature in data["features"]:
        props = feature["properties"]
        if props.get("CNTR_CODE") != country or props.get("LEVL_CODE") != 3:
            continue
        area = float(props.get("AREA_KM2") or 0.0) or geometry_area_km2(feature["geometry"])
        regions.append(
            {
                "code": props["NUTS_ID"],
                "name": props.get("NAME_LATN") or props.get("NUTS_NAME") or props["NUTS_ID"],
                "geometry": feature["geometry"],
                "area_km2": area,
            }
        )
    regions.sort(key=lambda r: r["code"])
    return regions


def load_population(path: Path | None = None) -> dict[str, int]:
    """Eurostat JSON-stat -> {geo code: population on 1 January of the slice."""
    data = json.loads((path or EUROSTAT_PATH).read_text())
    varying = [d for d, s in zip(data["id"], data["size"]) if s > 1]
    if varying != ["geo"]:
        raise SystemExit(f"unexpected Eurostat dimensions vary: {varying}")
    values = data["value"]
    out: dict[str, int] = {}
    for code, position in data["dimension"]["geo"]["category"]["index"].items():
        value = values.get(str(position))
        if value is not None:
            out[code] = int(value)
    return out


def load_outcome_annual(year: int, country: str) -> tuple[dict[str, dict], dict]:
    """Region-season outcome and counts from ECDC's annual regional table.

    The annual table lists only regions with at least one human case. Regions
    absent from it are filled with outcome 0 by the joiner, not here.
    """
    table = INTERIM / "ecdc_annual_long.csv"
    if not table.exists():
        raise SystemExit(f"missing {table}; run `make annual`")
    rows = list(csv.DictReader(table.open()))
    season_rows = [
        row
        for row in rows
        if row["season"] == str(year)
        and row["level"] == "nuts3"
        and row["region_code"].startswith(country)
    ]
    if not season_rows:
        raise SystemExit(f"no {year} annual rows for {country} in {table.name}")
    outcome = {
        row["region_code"]: {
            "affected": 1,
            "first_reported": row["first_case_date"],
            "region_name_ecdc": row["region_name"],
            "cases_total": row["cases_total"],
            "cases_confirmed": row["cases_confirmed"],
        }
        for row in season_rows
    }
    meta = {
        "label_source": "ECDC annual regional table",
        "last_vintage": f"{year} annual table",
        "vintages": 0,
        "union_codes": set(outcome),
        "final_codes": set(outcome),
        "counts_available": any(row["cases_total"] for row in season_rows),
    }
    return outcome, meta


def load_outcome_vintages(year: int, country: str) -> tuple[dict[str, dict], dict]:
    """Region-season outcome from the archived ECDC weekly vintages."""
    rows = list(csv.DictReader((INTERIM / "vintages_long.csv").open()))
    seasons = sorted({r["vintage_date"][:4] for r in rows})
    if str(year) not in seasons:
        raise SystemExit(f"no vintages for {year}; have {seasons}")
    season_rows = [r for r in rows if r["vintage_date"].startswith(str(year))]
    last_date = max(r["vintage_date"] for r in season_rows)
    country_rows = [r for r in season_rows if r["country"] == COUNTRY_NAMES[country]]

    final = {r["place_code"]: r for r in country_rows if r["vintage_date"] == last_date}
    first_seen: dict[str, str] = {}
    for row in sorted(country_rows, key=lambda r: r["vintage_date"]):
        first_seen.setdefault(row["place_code"], row["vintage_date"])

    outcome = {
        code: {
            "affected": 1,
            "first_reported": first_seen.get(code, ""),
            "region_name_ecdc": row["region"],
        }
        for code, row in final.items()
    }
    meta = {
        "label_source": "ECDC weekly report vintages",
        "last_vintage": last_date,
        "vintages": len({r["vintage_date"] for r in season_rows}),
        "union_codes": set(first_seen),
        "final_codes": set(final),
        "counts_available": any(r["confirmed_cases"] for r in season_rows),
    }
    return outcome, meta


def load_outcome(year: int, country: str) -> tuple[dict[str, dict], dict]:
    """Use the annual table when it has the season; otherwise the vintages."""
    table = INTERIM / "ecdc_annual_long.csv"
    if table.exists():
        seasons = {row["season"] for row in csv.DictReader(table.open())}
        if str(year) in seasons:
            return load_outcome_annual(year, country)
    return load_outcome_vintages(year, country)


# ------------------------------------------------------------------ water layer


def zonal_mean(image, regions: list[dict], scale: int, chunk: int) -> dict[str, dict]:
    """Mean of every band over every region, in chunks to stay inside EE's limit."""
    import ee

    out: dict[str, dict] = {}

    def reduce_batch(batch: list[dict]) -> None:
        collection = ee.FeatureCollection(
            [ee.Feature(ee.Geometry(r["geometry"]), {"code": r["code"]}) for r in batch]
        )
        try:
            payload = image.reduceRegions(
                collection=collection,
                reducer=ee.Reducer.mean(),
                scale=scale,
                tileScale=8,
                maxPixelsPerRegion=int(1e9),
            ).getInfo()
        except Exception as exc:
            # A 30-region request can time out on a large lowland region. Split
            # the batch and retry rather than losing the whole pass.
            if len(batch) == 1:
                raise
            print(f"    retrying {len(batch)} regions after: {str(exc)[:80]}", flush=True)
            middle = len(batch) // 2
            reduce_batch(batch[:middle])
            reduce_batch(batch[middle:])
            return
        for feature in payload["features"]:
            out[feature["properties"]["code"]] = feature["properties"]

    for start in range(0, len(regions), chunk):
        reduce_batch(regions[start : start + chunk])
        print(f"    {min(start + chunk, len(regions))}/{len(regions)} regions", flush=True)
    return out


def compute_water(regions: list[dict], scale: int, chunk: int) -> dict[str, dict]:
    """Zonal statistics of JRC Global Surface Water over each region."""
    import ee

    ee.Initialize()

    # long-term surface-water character (1984-2021 climatology in the product)
    annual = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select(
        ["occurrence", "seasonality", "recurrence"]
    )
    annual_stats = zonal_mean(annual, regions, scale, chunk)

    # summer water: July-September of the climatology window
    first, last = WATER_WINDOW
    summer_months = (
        ee.ImageCollection("JRC/GSW1_4/MonthlyHistory")
        .filterDate(f"{first}-01-01", f"{last + 1}-01-01")
        .filter(ee.Filter.calendarRange(7, 9, "month"))
        .map(
            lambda image: image.select("water")
            .eq(2)
            .rename("wet")
            # eq() drops system:time_start, which the per-year split below needs
            .copyProperties(image, ["system:time_start"])
        )
    )
    n_months = summer_months.size().getInfo()
    expected = (last - first + 1) * 3
    if n_months != expected:
        raise SystemExit(f"expected {expected} summer months, found {n_months}")
    per_year = [
        summer_months.filterDate(f"{y}-01-01", f"{y + 1}-01-01").max()
        for y in range(first, last + 1)
    ]
    years_present = [
        summer_months.filterDate(f"{y}-01-01", f"{y + 1}-01-01").size().getInfo()
        for y in range(first, last + 1)
    ]
    if any(count == 0 for count in years_present):
        raise SystemExit(f"summer window incomplete, months per year: {years_present}")
    seasonal = (
        summer_months.mean().rename("summer_wet_fraction")
        # within-summer persistence: how many of the 21 summer months held water
        .addBands(summer_months.sum().rename("summer_wet_months"))
        # between-year variability: permanent water barely moves, temporary water
        # swings with the rain -- the axis a climatology normally hides
        .addBands(
            ee.ImageCollection(per_year).reduce(ee.Reducer.stdDev()).rename("summer_water_std")
        )
    )
    seasonal_stats = zonal_mean(seasonal, regions, scale, chunk)
    print(f"  summer window: Jul-Sep {first}-{last} ({n_months} months), scale {scale} m")

    out: dict[str, dict] = {}
    for region in regions:
        code = region["code"]
        a, s = annual_stats.get(code, {}), seasonal_stats.get(code, {})
        out[code] = {
            "gsw_occurrence": a.get("occurrence"),
            "gsw_seasonality": a.get("seasonality"),
            "gsw_recurrence": a.get("recurrence"),
            "summer_wet_fraction": s.get("summer_wet_fraction"),
            "summer_wet_months": s.get("summer_wet_months"),
            "summer_water_std": s.get("summer_water_std"),
        }
    return out


def read_water_cache(path: Path | None = None) -> dict[str, dict] | None:
    path = path or WATER_CACHE
    if not path.exists():
        return None
    with path.open() as fh:
        rows = list(csv.DictReader(fh))
    wanted = [field for field in WATER_FIELDS if field != "code"]
    if not rows or any(not row.get(field) for row in rows for field in wanted):
        return None
    return {row["code"]: row for row in rows}


def write_water_cache(water: dict[str, dict], path: Path | None = None) -> None:
    path = path or WATER_CACHE
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=WATER_FIELDS)
        writer.writeheader()
        for code in sorted(water):
            writer.writerow({"code": code, **water[code]})


# ------------------------------------------------------------------------ main


def rnd(value, digits: int = 2):
    if value is None or value == "":
        return ""
    return round(float(value), digits)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build an Italy x season vertical slice.")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--country", default="IT")
    parser.add_argument("--water-scale", type=int, default=WATER_SCALE)
    parser.add_argument("--chunk", type=int, default=20, help="regions per Earth Engine request")
    parser.add_argument("--refresh", action="store_true", help="recompute cached layers")
    args = parser.parse_args()

    started = time.time()
    print("1/5 sources")
    fetch(GISCO_URL, GISCO_PATH)
    population_url = EUROSTAT_URL.replace("time=2024", f"time={args.year}")
    population_path = RAW / "eurostat" / f"demo_r_pjanaggr3_{args.year}.json"
    elderly_url = EUROSTAT_ELDERLY_URL.replace("time=2024", f"time={args.year}")
    elderly_path = RAW / "eurostat" / f"demo_r_pjanaggr3_{args.year}_age65.json"
    fetch(population_url, population_path)
    fetch(elderly_url, elderly_path)

    print("2/5 regions and population")
    regions = load_regions(args.country)
    population = load_population(population_path)
    print(f"  {len(regions)} NUTS3 regions in {args.country}; population rows: {len(population)}")

    print("3/5 water features (Earth Engine)")
    water_cache = INTERIM / f"italy_{args.year}_water.csv"
    if not water_cache.exists() and WATER_CACHE.exists():
        water_cache = WATER_CACHE
        print(f"  reusing static water climatology {WATER_CACHE.name}")
    water = None if args.refresh else read_water_cache(water_cache)
    if water is None:
        water = compute_water(regions, args.water_scale, args.chunk)
        write_water_cache(water, water_cache)
    else:
        print("  using cached zonal statistics")

    print("4/5 outcome from the best ECDC source")
    outcome, meta = load_outcome(args.year, args.country)
    print(f"  {len(outcome)} affected regions from {meta['label_source']} ({meta['last_vintage']})")

    elderly = load_population(elderly_path)
    elderly_here = sum(1 for r in regions if r["code"] in elderly)
    print(f"  elderly: {elderly_here}/{len(regions)} regions (Eurostat returns the whole EU)")

    vegetation_path = INTERIM / f"italy_{args.year}_vegetation.csv"
    vegetation: dict[str, dict] = {}
    vegetation_meta: dict = {}
    if vegetation_path.exists():
        with vegetation_path.open() as handle:
            vegetation = {row["region"]: row for row in csv.DictReader(handle)}
        if vegetation_path.with_suffix(".meta.json").exists():
            vegetation_meta = json.loads(vegetation_path.with_suffix(".meta.json").read_text())
        print(f"  vegetation: {len(vegetation)} regions from {vegetation_path.name}")
    else:
        print("  vegetation: not built yet — run `make vegetation`")

    cover_path = INTERIM / f"italy_{args.year}_landcover.csv"
    if not cover_path.exists() and (INTERIM / "italy_2024_landcover.csv").exists():
        cover_path = INTERIM / "italy_2024_landcover.csv"
        print(f"  reusing static land cover {cover_path.name}")
    cover: dict[str, dict] = {}
    if cover_path.exists():
        with cover_path.open() as handle:
            cover = {row["region"]: row for row in csv.DictReader(handle)}
        cover_meta = json.loads(cover_path.with_suffix(".meta.json").read_text()) if cover_path.with_suffix(".meta.json").exists() else {}
        print(f"  land cover: {len(cover)} regions from {cover_path.name} "
              f"({cover_meta.get('landcover', 'source unrecorded').split('/')[-1]})")
    else:
        print("  land cover: not built yet — run `make landcover`")

    climate_path = INTERIM / f"italy_{args.year}_climate_season.csv"
    climate_meta: dict = {}
    climate: dict[str, dict] = {}
    if climate_path.exists():
        with climate_path.open() as handle:
            climate = {row["region"]: row for row in csv.DictReader(handle)}
        meta_path = climate_path.with_suffix(".meta.json")
        if meta_path.exists():
            climate_meta = json.loads(meta_path.read_text())
        print(f"  climate: {len(climate)} regions from {climate_path.name} "
              f"({climate_meta.get('source', 'source unrecorded')})")
    else:
        print("  climate: not built yet — run `make climate`")

    print("5/5 join + coverage report")
    fields = [
        "code",
        "name",
        "longitude",
        "latitude",
        "area_km2",
        "population",
        "population_density",
        "elderly_fraction",
        "gsw_occurrence",
        "gsw_seasonality",
        "gsw_recurrence",
        "summer_wet_fraction",
        "summer_wet_months",
        "summer_water_std",
        "summer_water_km2",
        "lc_agriculture_fraction",
        "lc_irrigated_fraction",
        "lc_rice_fraction",
        "lc_wetland_fraction",
        "lc_water_fraction",
        "lc_urban_fraction",
        "lc_forest_fraction",
        "elevation_mean_m",
        "elevation_min_m",
        "spring_t2m_mean",
        "spring_rh_mean",
        "spring_precip_sum",
        "jjas_t2m_mean",
        "jjas_t2m_max",
        "jjas_rh_mean",
        "spring_wind_mean",
        "jjas_wind_mean",
        "jjas_precip_sum",
        "spring_ndvi_mean",
        "jjas_ndvi_mean",
        "affected",
        "first_reported",
        "region_name_ecdc",
    ]
    cover_fields = [
        "lc_agriculture_fraction",
        "lc_irrigated_fraction",
        "lc_rice_fraction",
        "lc_wetland_fraction",
        "lc_water_fraction",
        "lc_urban_fraction",
        "lc_forest_fraction",
        "elevation_mean_m",
        "elevation_min_m",
    ]
    vegetation_fields = ["spring_ndvi_mean", "jjas_ndvi_mean"]
    climate_fields = [
        "spring_t2m_mean",
        "spring_precip_sum",
        "jjas_t2m_mean",
        "jjas_t2m_max",
        "jjas_precip_sum",
        "spring_rh_mean",
        "jjas_rh_mean",
        "spring_wind_mean",
        "jjas_wind_mean",
    ]
    rows = []
    for region in regions:
        code = region["code"]
        record = water.get(code, {})
        pop = population.get(code)
        area = region["area_km2"]
        longitude, latitude = geometry_centroid(region["geometry"])
        # mean summer water extent: share of the region under water in an
        # average July-September month, times the region's area
        fraction = record.get("summer_wet_fraction")
        water_km2 = (
            float(fraction) * area if fraction not in (None, "") else ""
        )
        rows.append(
            {
                "code": code,
                "name": region["name"],
                "longitude": rnd(longitude, 4),
                "latitude": rnd(latitude, 4),
                "area_km2": round(area, 2),
                "population": pop if pop is not None else "",
                "population_density": round(pop / area, 2) if pop and area else "",
                "gsw_occurrence": rnd(record.get("gsw_occurrence")),
                "gsw_seasonality": rnd(record.get("gsw_seasonality")),
                "gsw_recurrence": rnd(record.get("gsw_recurrence")),
                "summer_wet_fraction": rnd(record.get("summer_wet_fraction"), 4),
                "summer_wet_months": rnd(record.get("summer_wet_months")),
                "summer_water_std": rnd(record.get("summer_water_std"), 4),
                "summer_water_km2": rnd(water_km2),
                "elderly_fraction": round(elderly[code] / population[code], 4)
                if population.get(code) and elderly.get(code)
                else "",
                **{field: vegetation.get(code, {}).get(field, "") for field in vegetation_fields},
                **{field: cover.get(code, {}).get(field, "") for field in cover_fields},
                **{field: climate.get(code, {}).get(field, "") for field in climate_fields},
                "affected": outcome.get(code, {}).get("affected", 0),
                "first_reported": outcome.get(code, {}).get("first_reported", ""),
                "region_name_ecdc": outcome.get(code, {}).get("region_name_ecdc", ""),
            }
        )
    slice_path = INTERIM / f"italy_{args.year}_slice.csv"
    coverage_path = INTERIM / f"italy_{args.year}_coverage.md"
    with slice_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    affected = sum(r["affected"] for r in rows)
    with_water = sum(1 for r in rows if r["gsw_occurrence"] != "")
    unmatched = sorted(set(outcome) - {r["code"] for r in regions})
    missing_pop = sorted(r["code"] for r in regions if r["code"] not in population)
    union_only = sorted(meta["union_codes"] - meta["final_codes"])
    if meta["vintages"]:
        outcome_label = (
            f"ECDC weekly report vintages ({meta['vintages']} captures, "
            f"final {meta['last_vintage']})"
        )
        outcome_file = "data/interim/vintages_long.csv"
    else:
        outcome_label = f"ECDC annual regional table ({args.year})"
        outcome_file = "data/interim/ecdc_annual_long.csv"
    if meta["counts_available"]:
        outcome_caveat = (
            "The source also carries total and confirmed counts, so a count model "
            "can use this season; see the annual-table manifest for the snapshot caveats."
        )
    else:
        outcome_caveat = (
            "Counts are not in this source, so the season supports 'at least one "
            "human case' but not count models."
        )

    coverage = f"""# Italy × {args.year} vertical slice — coverage report

Built by `scripts/build_italy_slice.py` in {time.time() - started:.0f} s.
Regenerate with `python scripts/build_italy_slice.py --year {args.year}`; add
`--refresh` to recompute the Earth Engine layer.

## Sources

| Layer | Source | Fingerprint |
|---|---|---|
| Boundaries | GISCO NUTS 2021, 1:1M, level 3 (areas computed geodesically — GISCO leaves `AREA_KM2` empty for Italy) | `{GISCO_PATH.name}`, sha256 `{sha_digest(GISCO_PATH)[:16]}…` |
| Population | Eurostat `demo_r_pjanaggr3`, 1 Jan {args.year} | `{population_path.name}`, sha256 `{sha_digest(population_path)[:16]}…` |
| Water | JRC Global Surface Water `GSW1_4` via Earth Engine | annual bands + Jul–Sep {WATER_WINDOW[0]}–{WATER_WINDOW[1]} climatology, scale {args.water_scale} m |
| Vegetation | {vegetation_meta.get("dataset", "not built")}, Earth Engine | spring and Jun–Sep mean NDVI per region |
| Land cover | CORINE Land Cover 2018 (100 m) + CGIAR SRTM90 elevation, Earth Engine | fractions per region for agriculture, irrigated, rice, wetland, water, urban, forest |
| Climate | {climate_meta.get("dataset", "not built")} | spring (Apr–May) and summer (Jun–Sep) summaries, {len(climate)} regions |
| Outcome | {outcome_label} | `{outcome_file}` |

## Joins

| Check | Result |
|---|---|
| NUTS3 regions in the boundary file | **{len(regions)}** |
| … with a population figure | **{len(regions) - len(missing_pop)}** |
| … with water statistics | **{with_water}** |
| … with an elderly share | **{elderly_here}** |
| … with land cover | **{len(cover)}** |
| … with vegetation (NDVI) | **{len(vegetation)}** |
| … with climate statistics | **{len(climate)}** |
| … reported affected in {args.year} | **{affected}** ({affected / len(regions):.0%} of regions) |
| ECDC codes with no matching boundary | **{len(unmatched)}** |
| Boundary regions with no population row | **{len(missing_pop)}** |
| Case counts available for {args.year}? | {"yes — in the annual table, not this 38-column slice" if meta['counts_available'] else "**no** — the vintages carry only affected/not"} |

## Caveats baked into this slice

- **Summer water is a climatology, not a measurement.** JRC GSW 1.4 ends in
  December 2021, so the seasonal features describe Jul–Sep {WATER_WINDOW[0]}–{WATER_WINDOW[1]}.
  This is forecast-safe (nothing uses the predicted season) but it cannot capture
  year-to-year variation such as a drought summer — which is exactly the kind of
  variation that drives WNV. A dynamic water source (Sentinel-2, CLMS) is the
  upgrade path.
- **Coarse scale.** Zonal statistics run at {args.water_scale} m rather than the native 30 m;
  check on Italian regions showed regional means agreeing to within a few per cent.
- **Water in cities is invisible.** These bands see open surface water only —
  not containers, drains or sewers, which matter for urban *Culex* breeding.
- **Land cover is a 2018 snapshot and structural.** It says what a region is
  made of (CORINE v20.18, fixed classification), not what the forecast season
  looked like — which is why it can be reused every year without leaking.
  `lc_agriculture_fraction` **contains** `lc_irrigated_fraction`, which contains
  `lc_rice_fraction`; they are nested, not exclusive.
- **Climate is a season summary so far.** Spring and Jun–Sep aggregates are
  joined; the region × ISO-week climate table needs the Copernicus download,
  which CDS queues for a long time (it runs as a background job and the layer
  rebuilds from it via `--source cds` when it lands).
- **Outcome is binary for {args.year}.** {outcome_caveat}

"""
    if unmatched:
        coverage += (
            "## ECDC codes that do not match a current NUTS3 boundary\n\n"
            "These need a code map before the European build; likely causes are border\n"
            "revisions and GAUL-style codes for non-EU countries.\n\n"
        )
        for code in unmatched:
            entry = outcome[code]
            coverage += f"- `{code}` — {entry['region_name_ecdc']} (first reported {entry['first_reported']})\n"
        coverage += "\n"
    if union_only:
        coverage += (
            "## Regions reported during the season but absent from the final vintage\n\n"
            "Dropped from the table after the season, so an outcome built only from the\n"
            "final capture would miss them:\n\n" + ", ".join(f"`{c}`" for c in union_only) + "\n\n"
        )
    if missing_pop:
        coverage += "## Boundary regions without a population row\n\n" + ", ".join(
            f"`{c}`" for c in missing_pop
        ) + "\n"

    coverage_path.write_text(coverage)
    print(f"  wrote {slice_path.relative_to(ROOT)} ({len(rows)} rows)")
    print(f"  wrote {coverage_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
