"""ERA5-Land daily statistics -> NUTS3 x week climate features.

Source: Copernicus Climate Data Store dataset
``derived-era5-land-daily-statistics`` (ERA5-Land reanalysis, ~9 km, daily
aggregates of the hourly fields). One request per (variable, statistic) pair;
the NetCDF that comes back carries the value on the native 0.1 degree grid.

The regional aggregation rasterises the NUTS3 polygons onto that grid and takes
a cosine-latitude weighted mean over the grid-cell centres inside each region.
Each region then has one value per day, aggregated to ISO weeks, and a summer /
spring summary for the season-level panel.

Kept here rather than in a script so the European build can reuse it unchanged.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

DATASET = "derived-era5-land-daily-statistics"

#: Italy bounding box as CDS wants it: north, west, south, east.
ITALY_AREA = [47.2, 6.5, 36.5, 18.8]

#: (requested variable, daily statistic) -> column name in the weekly table
WANTED: dict[tuple[str, str], str] = {
    ("2m_temperature", "daily_mean"): "t2m_mean",
    ("2m_temperature", "daily_maximum"): "t2m_max",
    ("2m_temperature", "daily_minimum"): "t2m_min",
    ("2m_dewpoint_temperature", "daily_mean"): "d2m_mean",
    ("total_precipitation", "daily_sum"): "precip_sum",
}

#: Columns that accumulate within a week rather than averaging.
SUM_COLUMNS = {"precip_sum"}

#: Season windows used for the season-level summary, as (label, first month, last month).
SEASON_WINDOWS = [("spring", 4, 5), ("jjas", 6, 9)]


def relative_humidity(temperature_c: float, dewpoint_c: float) -> float:
    """Relative humidity (%) from air temperature and dewpoint (Magnus formula).

    Mosquito survival and virus replication both depend on humidity, and ERA5
    gives dewpoint rather than humidity, so this is where the feature comes from.
    """
    import math

    if temperature_c is None or dewpoint_c is None:
        return None
    saturation = 17.625
    offset = 243.04
    ratio = (saturation * dewpoint_c) / (offset + dewpoint_c) - (saturation * temperature_c) / (
        offset + temperature_c
    )
    return max(0.0, min(100.0, 100.0 * math.exp(ratio)))


def _client():
    import cdsapi

    return cdsapi.Client(timeout=1800, quiet=True)


def download_daily(
    variable: str,
    statistic: str,
    year: int,
    area: list[float],
    out_path: Path,
    attempts: int = 8,
    wait_seconds: int = 300,
) -> Path:
    """Fetch one variable/statistic for a whole year, unless it is cached.

    CDS limits how many requests a user may hold in the queue at once and rejects
    the surplus with "Number queued requests for this dataset is temporarily
    limited", so a rejected attempt waits and tries again rather than failing.
    """
    import time

    if out_path.exists() and out_path.stat().st_size > 0:
        return out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    request = {
        "variable": [variable],
        "year": str(year),
        "month": [f"{m:02d}" for m in range(1, 13)],
        "day": [f"{d:02d}" for d in range(1, 32)],
        "daily_statistic": statistic,
        "time_zone": "utc+00:00",
        "frequency": "1_hourly",
        "area": area,
        "data_format": "netcdf",
    }
    for attempt in range(1, attempts + 1):
        print(f"  retrieving {variable} {statistic} (attempt {attempt}/{attempts})", flush=True)
        try:
            _client().retrieve(DATASET, request, str(out_path))
            return out_path
        except Exception as exc:  # noqa: BLE001 - cdsapi raises bare Exception
            message = str(exc)
            if out_path.exists() and out_path.stat().st_size > 0:
                return out_path
            if not any(
                word in message.lower() for word in ("limited", "rejected", "queue", "timeout", "timed out")
            ):
                raise
            print(f"    queue limited; waiting {wait_seconds}s before retrying", flush=True)
            time.sleep(wait_seconds)
    raise SystemExit(f"gave up on {variable} {statistic} after {attempts} attempts")


def region_labels(regions: list[dict], latitude, longitude):
    """Rasterise NUTS3 polygons onto the ERA5-Land grid.

    Returns ``(labels, codes, weights)``: an integer label grid (0 = outside),
    the region codes by label, and cosine-latitude weights for the same grid.
    Cells are assigned by their centre (``all_touched=False``), which is the
    conventional choice for gridded means.
    """
    import numpy as np
    import rasterio.features
    from rasterio.transform import from_origin
    from shapely.geometry import shape

    lat = np.asarray(latitude)
    lon = np.asarray(longitude)
    dlat = float(abs(np.diff(lat).mean()))
    dlon = float(abs(np.diff(lon).mean()))
    north, west = float(lat.max() + dlat / 2), float(lon.min() - dlon / 2)
    transform = from_origin(west, north, dlon, dlat)

    codes = [r["code"] for r in regions]
    shapes = [(shape(r["geometry"]), index) for index, r in enumerate(regions, start=1)]
    labels = rasterio.features.rasterize(
        shapes, out_shape=(lat.size, lon.size), transform=transform, fill=0, dtype="int32"
    )
    weights = np.repeat(np.cos(np.radians(lat)), lon.size).reshape(lat.size, lon.size)
    return labels, codes, weights


def _regional_mean(values, labels: np.ndarray, weights: np.ndarray, n_regions: int):
    """Weighted mean of a 2-D field over each label, ignoring unlabelled cells."""
    import numpy as np

    flat_labels = labels.ravel()
    inside = flat_labels > 0
    label = flat_labels[inside]
    weight = weights.ravel()[inside]
    field = np.asarray(values, dtype="float64").ravel()[inside]
    good = np.isfinite(field)
    label, weight, field = label[good], weight[good], field[good]
    totals = np.bincount(label, weights=field * weight, minlength=n_regions + 1)
    masses = np.bincount(label, weights=weight, minlength=n_regions + 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        means = np.where(masses > 0, totals / masses, np.nan)
    return means[1 : n_regions + 1]


def daily_series(path: Path, labels: np.ndarray, weights: np.ndarray, n_regions: int):
    """(dates, per-region daily values) for one downloaded NetCDF."""
    import numpy as np
    import xarray as xr

    dataset = xr.open_dataset(path, engine="h5netcdf")
    name = next(iter(dataset.data_vars))
    field = dataset[name]
    time_name = "valid_time" if "valid_time" in field.dims else "time"
    dates = [dt.date.fromisoformat(str(value)[:10]) for value in field[time_name].values]
    values = np.asarray(field.values, dtype="float64")
    if values.ndim == 4:  # (time, 1, lat, lon) shape used by some statistics
        values = values[:, 0]
    table = np.vstack(
        [_regional_mean(values[step], labels, weights, n_regions) for step in range(values.shape[0])]
    )
    dataset.close()
    unit = field.attrs.get("units", "")
    if unit == "K":  # Kelvin -> Celsius
        table = table - 273.15
    elif unit in {"m", "m of water equivalent"}:  # metres -> millimetres
        table = table * 1000.0
    return dates, table, name, unit


def build_weekly_table(
    regions: list[dict],
    year: int,
    cache_dir: Path,
    area: list[float] | None = None,
) -> list[dict]:
    """Full region x ISO-week climate table for one year."""
    import numpy as np
    import xarray as xr

    area = area or ITALY_AREA
    files: dict[str, Path] = {}
    for (variable, statistic), column in WANTED.items():
        path = cache_dir / f"{variable}_{statistic}_{year}.nc"
        files[column] = download_daily(variable, statistic, year, area, path)

    first = xr.open_dataset(next(iter(files.values())), engine="h5netcdf")
    labels, codes, weights = region_labels(regions, first.latitude.values, first.longitude.values)
    first.close()
    n_regions = len(codes)

    daily: dict[str, tuple[list[dt.date], np.ndarray]] = {}
    for column, path in files.items():
        dates, table, name, unit = daily_series(path, labels, weights, n_regions)
        print(f"  {column:10s} from {name} ({unit}), {len(dates)} days", flush=True)
        daily[column] = (dates, table)

    # every variable must share the same days
    reference_dates = next(iter(daily.values()))[0]
    for column, (dates, _) in daily.items():
        if dates != reference_dates:
            raise SystemExit(f"{column} has a different time axis than the first variable")

    rows: list[dict] = []
    for index, day in enumerate(reference_dates):
        iso_year, iso_week, _ = day.isocalendar()
        for position, code in enumerate(codes):
            row = {"region": code, "date": day.isoformat(), "iso_year": iso_year, "iso_week": iso_week}
            for column, (_, table) in daily.items():
                value = table[index, position]
                row[column] = "" if not np.isfinite(value) else round(float(value), 3)
            rows.append(row)

    # collapse days into ISO weeks
    weekly: dict[tuple[str, int, int], dict] = {}
    for row in rows:
        key = (row["region"], row["iso_year"], row["iso_week"])
        bucket = weekly.setdefault(key, {"region": row["region"], "iso_year": row["iso_year"],
                                         "iso_week": row["iso_week"], "days": 0})
        bucket["days"] += 1
        for column in WANTED.values():
            value = row[column]
            if value == "":
                continue
            bucket.setdefault(column, []).append(value)
    out = []
    for (region, iso_year, iso_week), bucket in sorted(weekly.items()):
        record = {
            "region": region,
            "iso_year": iso_year,
            "iso_week": iso_week,
            "week_start": dt.date.fromisocalendar(iso_year, iso_week, 1).isoformat(),
            "days": bucket["days"],
        }
        for column in WANTED.values():
            values = bucket.get(column, [])
            if not values:
                record[column] = ""
            elif column in SUM_COLUMNS:
                record[column] = round(sum(values), 2)
            else:
                record[column] = round(sum(values) / len(values), 3)
        out.append(record)
    return out


def season_summary(weekly_rows: list[dict]) -> list[dict]:
    """Per-region season features used by the season-level panel.

    Spring (April-May) rainfall is the classic early-season mosquito-breeding
    driver; the June-September window is the transmission period itself.
    """
    by_region: dict[str, dict] = {}
    for row in weekly_rows:
        # key by the week's Monday so the season window can use a real month
        by_region.setdefault(row["region"], {})[row["week_start"]] = row

    out = []
    for region, weeks in by_region.items():
        record = {"region": region}
        for label, first_month, last_month in SEASON_WINDOWS:
            months = {
                start: row
                for start, row in weeks.items()
                if first_month <= dt.date.fromisoformat(start).month <= last_month
            }
            for column in ("t2m_mean", "t2m_max", "precip_sum"):
                values = [row[column] for row in months.values() if row.get(column) != ""]
                if not values:
                    record[f"{label}_{column}"] = ""
                elif column in SUM_COLUMNS:
                    record[f"{label}_{column}"] = round(sum(values), 1)
                else:
                    record[f"{label}_{column}"] = round(sum(values) / len(values), 2)
            # Humidity: average the weekly values when the table carries them,
            # otherwise derive it from the mean dewpoint against mean temperature
            # (the row-level daily average is marginally more exact; the modern
            # difference is a few tenths of a point).
            humidity = [row["rh_mean"] for row in months.values() if row.get("rh_mean") not in ("", None)]
            temperature = record.get(f"{label}_t2m_mean")
            dewpoints = [row["d2m_mean"] for row in months.values() if row.get("d2m_mean") not in ("", None)]
            if humidity:
                record[f"{label}_rh_mean"] = round(sum(humidity) / len(humidity), 1)
            elif dewpoints and temperature != "":
                record[f"{label}_rh_mean"] = round(
                    relative_humidity(temperature, sum(dewpoints) / len(dewpoints)), 1
                )
            else:
                record[f"{label}_rh_mean"] = ""
        out.append(record)
    return out


def season_summary_from_ee(regions: list[dict], year: int, chunk: int = 20) -> list[dict]:
    """Season climate summaries from Earth Engine's ERA5-Land daily aggregates.

    The same ECMWF product as the CDS route (``ECMWF/ERA5_LAND/DAILY_AGGR``),
    used when the CDS queue is slow. Two windows (April-May, June-September),
    each as one multi-band image, so the whole country costs two regional
    reductions per chunk rather than one per week.
    """
    import ee

    ee.Initialize()
    collection = ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR").filterDate(
        f"{year}-01-01", f"{year + 1}-01-01"
    )
    windows = {"spring": ("04-01", "06-01"), "jjas": ("06-01", "10-01")}

    out: dict[str, dict] = {r["code"]: {"region": r["code"]} for r in regions}
    for label, (start, end) in windows.items():
        window = collection.filterDate(f"{year}-{start}", f"{year}-{end}")
        image = (
            window.select("temperature_2m").mean().subtract(273.15).rename(f"{label}_t2m_mean")
            .addBands(
                window.select("temperature_2m_max").mean().subtract(273.15).rename(f"{label}_t2m_max")
            )
            .addBands(
                window.select("total_precipitation_sum").sum().multiply(1000).rename(f"{label}_precip_sum")
            )
            .addBands(relative_humidity_collection(window).mean().rename(f"{label}_rh_mean"))
            .addBands(wind_speed_collection(window).mean().rename(f"{label}_wind_mean"))
        )
        for start_index in range(0, len(regions), chunk):
            batch = regions[start_index : start_index + chunk]
            features = [
                ee.Feature(ee.Geometry(r["geometry"]), {"code": r["code"]}) for r in batch
            ]
            payload = image.reduceRegions(
                collection=ee.FeatureCollection(features),
                reducer=ee.Reducer.mean(),
                scale=11132,  # ERA5-Land grid (0.1 degree)
                tileScale=8,
            ).getInfo()
            for feature in payload["features"]:
                properties = feature["properties"]
                code = properties.pop("code")
                out.setdefault(code, {"region": code}).update(
                    {k: round(float(v), 2) for k, v in properties.items() if v is not None}
                )
        print(f"    {label} window done ({len(regions)} regions)", flush=True)
    return list(out.values())


def relative_humidity_collection(collection: "ee.ImageCollection") -> "ee.ImageCollection":  # noqa: F821
    """Per-day relative humidity for a daily ERA5-Land collection, in percent.

    Computed day by day rather than from a window's mean temperature and
    dewpoint, so the average is the average of the humidity itself.
    """
    def per_day(image):
        import ee

        temperature = image.select("temperature_2m").subtract(273.15)
        dewpoint = image.select("dewpoint_temperature_2m").subtract(273.15)
        return ee.Image(0).expression(
            "100 * exp((17.625*td)/(243.04+td)) / exp((17.625*t)/(243.04+t))",
            {"t": temperature, "td": dewpoint},
        ).rename("rh")

    return collection.map(per_day)


def wind_speed_collection(collection: "ee.ImageCollection") -> "ee.ImageCollection":  # noqa: F821
    """Per-day 10 m wind speed (m/s) from the u/v components.

    ERA5 gives wind as two orthogonal components; speed is their vector
    magnitude, computed per day so a season mean is a mean of speeds.
    """
    def per_day(image):
        import ee

        u = image.select("u_component_of_wind_10m")
        v = image.select("v_component_of_wind_10m")
        return ee.Image(0).expression("sqrt(u*u + v*v)", {"u": u, "v": v}).rename("wind")

    return collection.map(per_day)


def weekly_table_from_ee(
    regions: list[dict], year: int, week_chunk: int = 13
) -> list[dict]:
    """Region x ISO week climate from Earth Engine's ERA5-Land daily aggregates.

    The weekly grain is what the nowcasting paper works at, so it is built even
    while the CDS download is still queued. Weeks are reduced in one server-side
    call per chunk rather than one call each — 53 round trips become four.
    """
    import ee

    ee.Initialize()
    collection = ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR").filterDate(
        f"{year}-01-01", f"{year + 1}-01-01"
    )

    week_starts: list[dt.date] = []
    day = dt.date(year, 1, 1)
    day -= dt.timedelta(days=day.weekday())
    while day < dt.date(year + 1, 1, 1):
        week_starts.append(day)
        day += dt.timedelta(days=7)

    def week_image(start: dt.date):
        window = collection.filterDate(start.isoformat(), (start + dt.timedelta(days=7)).isoformat())
        return (
            window.select("temperature_2m").mean().subtract(273.15).rename("t2m_mean")
            .addBands(window.select("temperature_2m_max").mean().subtract(273.15).rename("t2m_max"))
            .addBands(window.select("temperature_2m_min").mean().subtract(273.15).rename("t2m_min"))
            .addBands(window.select("dewpoint_temperature_2m").mean().subtract(273.15).rename("d2m_mean"))
            .addBands(relative_humidity_collection(window).mean().rename("rh_mean"))
            .addBands(wind_speed_collection(window).mean().rename("wind_mean"))
            .addBands(window.select("total_precipitation_sum").sum().multiply(1000).rename("precip_sum"))
            .set("week", start.isoformat())
        )

    region_features = ee.FeatureCollection(
        [ee.Feature(ee.Geometry(r["geometry"]), {"code": r["code"]}) for r in regions]
    )
    rows: list[dict] = []
    columns = ["t2m_mean", "t2m_max", "t2m_min", "d2m_mean", "rh_mean", "wind_mean", "precip_sum"]

    for start in range(0, len(week_starts), week_chunk):
        batch = week_starts[start : start + week_chunk]
        weeks = ee.ImageCollection([week_image(w) for w in batch])
        payload = (
            weeks.map(
                lambda image: image.reduceRegions(
                    collection=region_features,
                    reducer=ee.Reducer.mean(),
                    scale=11132,
                    tileScale=8,
                ).map(lambda feature: feature.set("week", image.get("week")))
            )
            .flatten()
            .getInfo()
        )
        for feature in payload["features"]:
            properties = feature["properties"]
            if all(properties.get(c) is None for c in columns):
                continue  # a week with no data (the turn of the year)
            monday = dt.date.fromisoformat(properties["week"])
            iso_year, iso_week, _ = monday.isocalendar()
            days = sum(
                1
                for offset in range(7)
                if (monday + dt.timedelta(days=offset)).year == year
            )
            rows.append(
                {
                    "region": properties["code"],
                    "iso_year": iso_year,
                    "iso_week": iso_week,
                    "week_start": monday.isoformat(),
                    "days": days,
                    **{
                        column: round(float(properties[column]), 3)
                        if properties.get(column) is not None
                        else ""
                        for column in columns
                    },
                }
            )
        print(
            f"    weeks {min(start + week_chunk, len(week_starts))}/{len(week_starts)} "
            f"({len(rows)} rows)",
            flush=True,
        )
    rows.sort(key=lambda r: (r["region"], r["week_start"]))
    return rows


def write_csv(rows: list[dict], path: Path, fields: list[str]) -> None:
    import csv

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})
    print(f"  wrote {path} ({len(rows)} rows)")


def load_regions_geojson(path: Path, country: str) -> list[dict]:
    """Minimal NUTS3 reader (code + geometry) so this module stands alone."""
    data = json.loads(path.read_text())
    regions = [
        {"code": f["properties"]["NUTS_ID"], "geometry": f["geometry"]}
        for f in data["features"]
        if f["properties"].get("CNTR_CODE") == country and f["properties"].get("LEVL_CODE") == 3
    ]
    regions.sort(key=lambda r: r["code"])
    return regions
