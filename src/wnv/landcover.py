"""Land cover and terrain per region, from Earth Engine's EU rasters.

CORINE Land Cover is a fixed 100 m classification on a 44-class legend, so a
region's exposure to *habitat types* is a zonal histogram: count the pixels of
each class inside the boundary and divide by the region's pixels. The classes
that matter for West Nile virus are grouped rather than used raw — irrigated
land (212, 213) and rice paddies (213) are the temporary-water habitats the
clinician's hypothesis points at, wetlands (411–412, 421–422) and water (511–512,
521) are permanent water, and urban (111–142) stands in for the container and
sewer habitat that satellites cannot see.

Values are year-specific (CORINE v20.18) while the outcome is seasonal, so these
are *structural* features: they say what a region is made of, not what it looked
like in the forecast season. That is deliberate — a land-cover map cannot leak.
"""

from __future__ import annotations

CORINE_ASSET = "COPERNICUS/CORINE/V20/100m/2018"
DEM_ASSET = "CGIAR/SRTM90_V4"
CORINE_SCALE = 100  # native CORINE resolution
DEM_SCALE = 250  # the DEM is 90 m; 250 m is plenty for a regional mean

# CORINE class codes grouped into the land covers the analysis reasons about.
GROUPS: dict[str, list[int]] = {
    "urban": list(range(111, 143)),  # 111–142: fabric, industry, transport, green urban
    "agriculture": list(range(211, 245)),  # 211–244: arable, permanent crops, pasture
    "irrigated": [212, 213],  # permanently irrigated arable + rice
    "rice": [213],
    "forest": [311, 312, 313, 324],
    "grassland": [321],
    "wetland": [411, 412, 421, 422],  # inland marshes, peat bogs, salt marshes, salines
    "water": [511, 512, 521],  # water courses, water bodies, coastal lagoons
    # 331–335: beaches, bare rock, sparse vegetation, burnt areas, glaciers
    "sparse_bare": [331, 332, 333, 334, 335],
}

# Land-cover classes are nominal categories, so the "no data" pixel (which EE
# reports as a histogram key of 0 or -128 depending on the mask) is dropped
# rather than counted as a class.
_IGNORED_KEYS = {"0", "-128", "-32768", "None", ""}


def _feature_collection(regions: list[dict]) -> "ee.FeatureCollection":  # noqa: F821
    import ee

    return ee.FeatureCollection(
        [ee.Feature(ee.Geometry(r["geometry"]), {"code": r["code"]}) for r in regions]
    )


def landcover_fractions(regions: list[dict], chunk: int = 20, scale: int = CORINE_SCALE) -> dict[str, dict]:
    """Fraction of each region covered by each land-cover group."""
    import ee

    ee.Initialize()
    image = ee.Image(CORINE_ASSET).select("landcover")
    out: dict[str, dict] = {}

    def reduce_batch(batch: list[dict]) -> None:
        try:
            payload = image.reduceRegions(
                collection=_feature_collection(batch),
                reducer=ee.Reducer.frequencyHistogram(),
                scale=scale,
                tileScale=8,
            ).getInfo()
        except Exception as exc:
            if len(batch) == 1:
                raise
            print(f"    land cover retry {len(batch)} regions after: {str(exc)[:70]}", flush=True)
            middle = len(batch) // 2
            reduce_batch(batch[:middle])
            reduce_batch(batch[middle:])
            return
        for feature in payload["features"]:
            properties = feature["properties"]
            code = properties.pop("code")
            histogram = properties.get("histogram") or {}
            counts = {
                int(key): float(value)
                for key, value in histogram.items()
                if key not in _IGNORED_KEYS and value
            }
            total = sum(counts.values())
            row: dict = {"region": code, "lc_pixels": int(total)}
            for group, classes in GROUPS.items():
                share = sum(n for c, n in counts.items() if c in classes) / total if total else 0.0
                row[f"lc_{group}_fraction"] = round(share, 5)
            out[code] = row

    for start in range(0, len(regions), chunk):
        reduce_batch(regions[start : start + chunk])
        print(f"    land cover {min(start + chunk, len(regions))}/{len(regions)} regions", flush=True)
    return out


def elevation_stats(regions: list[dict], chunk: int = 20, scale: int = DEM_SCALE) -> dict[str, dict]:
    """Mean, minimum and maximum elevation per region, in metres."""
    import ee

    ee.Initialize()
    image = ee.Image(DEM_ASSET).select("elevation")
    # Output names are set explicitly: reduceRegions does NOT prefix a single
    # band's results with the band name (reduceRegion does), so an unnamed
    # combined reducer returns "mean"/"min"/"max" and the columns come out
    # empty without warning.
    reducer = ee.Reducer.mean().setOutputs(["elevation_mean"]).combine(
        reducer2=ee.Reducer.minMax().setOutputs(["elevation_min", "elevation_max"]),
        sharedInputs=True,
    )
    out: dict[str, dict] = {}

    def reduce_batch(batch: list[dict]) -> None:
        try:
            payload = image.reduceRegions(
                collection=_feature_collection(batch),
                reducer=reducer,
                scale=scale,
                tileScale=8,
            ).getInfo()
        except Exception as exc:
            if len(batch) == 1:
                raise
            print(f"    elevation retry {len(batch)} regions after: {str(exc)[:70]}", flush=True)
            middle = len(batch) // 2
            reduce_batch(batch[:middle])
            reduce_batch(batch[middle:])
            return
        for feature in payload["features"]:
            properties = feature["properties"]
            code = properties.pop("code")
            out[code] = {
                "region": code,
                "elevation_mean_m": round(properties["elevation_mean"], 1)
                if properties.get("elevation_mean") is not None
                else "",
                "elevation_min_m": round(properties["elevation_min"], 1)
                if properties.get("elevation_min") is not None
                else "",
                "elevation_max_m": round(properties["elevation_max"], 1)
                if properties.get("elevation_max") is not None
                else "",
            }
            missing = [k for k in ("elevation_mean", "elevation_min", "elevation_max") if properties.get(k) is None]
            if missing:
                print(f"    {code}: elevation blank ({missing}) — keeping row", flush=True)

    for start in range(0, len(regions), chunk):
        reduce_batch(regions[start : start + chunk])
        print(f"    elevation {min(start + chunk, len(regions))}/{len(regions)} regions", flush=True)
    return out


def fields() -> list[str]:
    """Column order for the land-cover table."""
    return (
        ["region", "lc_pixels"]
        + [f"lc_{group}_fraction" for group in GROUPS]
        + ["elevation_mean_m", "elevation_min_m", "elevation_max_m"]
    )
