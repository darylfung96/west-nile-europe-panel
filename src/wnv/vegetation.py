"""Seasonal vegetation per region, from MODIS NDVI via Earth Engine.

Greenness is a proxy for the vegetation that feeds adult mosquitoes and shelters
them between blood meals, and unlike the land-cover layers it *does* vary by
season — so it belongs beside the climate features, not beside the static
structural ones. MOD13Q1 is a 16-day composite at 250 m, available from 2000
onwards, which is why it is used here rather than a finer Sentinel-2 series:
the same code has to run for every year of the panel.

The composite's DN is scaled by 1e-4 (NDVI is stored as a 16-bit integer), and
the quality band is left alone — composites with poor quality are few over Europe
and averaging over a season window dilutes them.
"""

from __future__ import annotations

NDVI_ASSET = "MODIS/061/MOD13Q1"
NDVI_SCALE = 250
NDVI_SCALE_FACTOR = 0.0001

#: Same windows as the climate features, so the table reads side by side.
WINDOWS = {"spring": ("04-01", "06-01"), "jjas": ("06-01", "10-01")}

#: NDVI above this is water or snow in this product, not vegetation.
NDVI_MAX_VALID = 0.9


def ndvi_stats(regions: list[dict], year: int, chunk: int = 20) -> dict[str, dict]:
    """Mean NDVI per region for each season window, plus the growing-season peak."""
    import ee

    ee.Initialize()
    collection = ee.ImageCollection(NDVI_ASSET).filterDate(
        f"{year}-01-01", f"{year + 1}-01-01"
    )
    out: dict[str, dict] = {}

    images = {}
    for label, (start, end) in WINDOWS.items():
        window = collection.filterDate(f"{year}-{start}", f"{year}-{end}")
        images[label] = window.select("NDVI").mean().multiply(NDVI_SCALE_FACTOR)
    images["peak"] = (
        collection.filterDate(f"{year}-04-01", f"{year}-10-01")
        .select("NDVI")
        .max()
        .multiply(NDVI_SCALE_FACTOR)
    )

    for label, image in images.items():
        for start_index in range(0, len(regions), chunk):
            batch = regions[start_index : start_index + chunk]
            payload = image.rename(f"ndvi_{label}").reduceRegions(
                collection=ee.FeatureCollection(
                    [ee.Feature(ee.Geometry(r["geometry"]), {"code": r["code"]}) for r in batch]
                ),
                reducer=ee.Reducer.mean().setOutputs([f"ndvi_{label}"]),
                scale=NDVI_SCALE,
                tileScale=8,
            ).getInfo()
            for feature in payload["features"]:
                properties = feature["properties"]
                code = properties.pop("code")
                value = properties.get(f"ndvi_{label}")
                if value is None:
                    # No composite for the window; leave the column blank rather
                    # than writing a plausible-looking zero.
                    continue
                out.setdefault(code, {"region": code})[f"{label}_ndvi_mean"] = round(
                    min(float(value), NDVI_MAX_VALID), 4
                )
        print(f"    ndvi {label} ({len(regions)} regions)", flush=True)
    return out


def fields() -> list[str]:
    return ["region", "spring_ndvi_mean", "jjas_ndvi_mean", "peak_ndvi_mean"]
