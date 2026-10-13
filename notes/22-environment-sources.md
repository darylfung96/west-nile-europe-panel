# 22 — Environment sources (climate, water, land, population)

These are the predictor families for Paper 1's panel. Access details verified
2026-10-12 and 2026-10-13; novelty position checked 2026-10-09.

## Land cover and terrain — CORINE + SRTM (Earth Engine)

Verified 2026-10-13. Both are EU/global rasters already hosted by Earth Engine, so
a region's composition is a **zonal histogram**: count CORINE pixels per class
inside the boundary, divide by the region's pixels.

- **CORINE Land Cover 2018** (`COPERNICUS/CORINE/V20/100m/2018`, 100 m, 44
  classes). Grouped into the covers the analysis reasons about: urban (111–142),
  agriculture (211–244), **irrigated (212–213)**, **rice paddies (213)**,
  wetland (411–412, 421–422), water (511–512, 521), forest (311–313, 324),
  grassland (321), sparse/bare (331–335). The groups are **nested**, not
  exclusive — agriculture contains irrigated, which contains rice.
- **Elevation** from `CGIAR/SRTM90_V4` (90 m, sampled at 250 m): mean, minimum
  and maximum per region. A DEM, not an analysis input — it stratifies.
- **Structural, not seasonal.** A land-cover map describes what a region is made
  of; it cannot leak the season being predicted, so it is computed once and
  reused every year. The dynamic counterpart is the surface-water layer below.
- **Earth Engine trap.** `reduceRegions` does **not** prefix a single band's
  output with the band name, while `reduceRegion` does: an unnamed combined
  reducer returns `mean`/`min`/`max`, and reading `elevation_mean` yields a
  silently empty column. Set output names explicitly with `.setOutputs([...])`,
  and fail loudly when a property is missing. (Two earlier traps, recorded in the
  log: `eq()` drops `system:time_start`, and `Image.reduceRegions()` rejects
  `bestEffort`/`maxPixels` in favour of `maxPixelsPerRegion`.)
- **Code:** [`../src/wnv/landcover.py`](../src/wnv/landcover.py),
  [`../scripts/build_italy_landcover.py`](../scripts/build_italy_landcover.py) —
  29 s for 107 regions including elevation.

## Vegetation — MODIS NDVI (Earth Engine)

Verified 2026-10-13. `MODIS/061/MOD13Q1`: 16-day composites at 250 m from 2000
onwards, so the same code runs for every year of the panel. DN × 1e-4 gives NDVI;
window means are taken for the same seasons as the climate features (April–May,
June–September) plus the growing-season peak. Chosen over Sentinel-2 because the
record has to stretch back to 2011 — greenness averaged over a season is a habitat
proxy, not a monitoring product.

Validation: the greenest summer regions are the forested Ligurian Apennines and
the Alpine provinces (Genova 0.82, Bolzano 0.81, Savona 0.80); the barest are the
dry Sardinian provinces (0.26–0.34) — the gradient the geography predicts.

## Population structure — Eurostat age bands

`demo_r_pjanaggr3` carries four age classes (`Y_LT15`, `Y15-64`, `Y_GE65`, `UNK`)
alongside `TOTAL`, so the elderly share is one extra request on the same table
rather than a new source. The five-year bands are *not* in this dataset: asking
for `Y65-69` returns an empty selection rather than an error, so the loader tests
the response. 2024: median 25.2 %, range 19.3–30.1 % (highest in Biella).

## Climate — ERA5-Land

Land-surface reanalysis, ~9 km (0.1° grid), 1940–present. Verified 2026-10-13.

- **Variables** (daily statistics of the hourly fields): 2 m temperature
  (mean/max/min), 2 m dewpoint temperature, total precipitation. Values arrive in
  kelvin and metres; the module converts to °C and mm. **Humidity is derived, not
  requested**: the dewpoint goes through the Magnus formula, computed day by day
  on the Earth Engine route so the average is an average of humidity rather than a
  humidity of averages. **Wind** is likewise derived: 10 m speed is the vector
  magnitude of the `u`/`v` components, again per day before averaging (2024 summer
  median 1.18 m/s).
- **Two routes to the same ECMWF product.** Copernicus CDS
  (`derived-era5-land-daily-statistics`, `cdsapi`) is the source of record —
  authoritative, and the only route that also exposes hourly fields for heat
  metrics. Earth Engine's `ECMWF/ERA5_LAND/DAILY_AGGR` is the same daily product
  and answers in seconds, so the Italy slice takes its season summary from there
  while the CDS download runs in the background; the provenance sidecar
  (`italy_<year>_climate_season.meta.json`) records which route produced a table.
- **CDS queue behaviour.** A year-long request for one country is *accepted* and
  then waits — observed at two hours on 2026-10-13, which is congestion on their
  side, not a fault: asking several at once is refused outright ("number of
  queued requests … is temporarily limited"). Fetch sequentially, as a resumable
  background job (files cache under `data/raw/era5/`, not versioned). Query the
  queue rather than guess:
  `curl -H "PRIVATE-TOKEN: $KEY" "https://cds.climate.copernicus.eu/api/retrieve/v1/jobs?limit=5"`
  (key from `~/.cdsapirc`). Re-running an identical request is served from the
  CDS cache, so an interrupted job costs nothing.
- **Aggregation.** Grid-cell centres inside each NUTS3 polygon, weighted by
  cosine latitude; then ISO weeks, plus spring (April–May) and summer
  (June–September) summaries for the season-level panel. Code:
  [`../src/wnv/climate.py`](../src/wnv/climate.py).

## Water — the stagnant-water features (clinician request, 2026-10-09)

| Feature | Source | Notes |
|---|---|---|
| Permanent vs **temporary water**, permanent vs temporary **wetness** | Copernicus HRL **Water & Wetness** | 10/20/100 m; reference years 2015, 2018, 2021; tolerant of both optical and radar input |
| **Seasonality** (months with water, 0–12), **summer occurrence**, recurrence, transition history | JRC **Global Surface Water v1.4** | 30 m, monthly 1984-03 → 2021-12 (454 images, verified 2026-10-13); Google Earth Engine (`JRC/GSW1_4/MonthlyHistory`, `.../GlobalSurfaceWater`) in project `westnile` |
| **Rice fields** (class 213) and inland/coastal **wetlands** | CORINE Land Cover | 100 m; rice is a major *Culex* breeding habitat in Mediterranean Europe |
| Terrain wetness potential (TWI) | Copernicus DEM → computed | 30 m |
| Small water bodies (ponds, basins) | OSM water features (optional) | vector, fine-scale |

**Two caveats that must appear in the paper.** (1) These are **stagnation
proxies**, not stagnation measurements, and satellites cannot see the urban
containers, catch basins, drains and sewers where *Culex pipiens* also breeds.
(2) Year-specific water products end in 2021, so 2022–2025 uses **seasonal
climatology** (e.g. "typical July standing water"), documented as such; upgrade
when CLMS "Water Bodies" (2021/2024) lands.

**Sampling check (2026-10-13).** Regional means of the water bands agree to
within a few per cent between 30 m and 100 m sampling, so the panel computes at
100 m; on Italy the layer recovers the expected water bodies (Garda/Iseo →
Brescia 239 km², the Po delta → Ferrara 147 km², Trasimeno → Perugia 125 km²)
for a national summer total of 2,717 km² (0.91 % of land).

**Novelty position:** static land cover is already used for European WNV
(*iScience* 2026); hydrology is used in California (Sambado et al. 2026, who show
irrigation decouples local water from rainfall). **Seasonal, satellite-derived
water dynamics as features in a European NUTS3 panel: not found.**

## Land cover and population

- **CORINE Land Cover** — wetlands, water bodies, rice, urban, agricultural,
  forest fractions per NUTS3.
- **Eurostat + GISCO** — the region key and its population, verified 2026-10-13:
  boundaries from `NUTS_RG_01M_2021_4326_LEVL_3.geojson` (GISCO v2, NUTS 2021,
  1:1M — 107 Italian NUTS3 regions), population from the JSON-stat API
  `demo_r_pjanaggr3?sex=T&age=TOTAL&time=2024`. **GISCO leaves `AREA_KM2` empty
  for Italy**, so region areas are computed geodesically from the geometry
  (within 0.3 % of published province areas). Still to add: share over 65, GDP
  per capita. No account needed.

## Interface with the synthetic prototype

The prototype's placeholder columns `surface_water_fraction` and
`wetland_fraction` map onto these real features; the panel supplies the richer
versions (temporary vs permanent, seasonality, summer occurrence, rice) so
models developed on the prototype re-run without renaming anything.

Scope decisions and the frozen v1 layer list:
[`../papers/paper-1-data-panel/SCOPE.md`](../papers/paper-1-data-panel/SCOPE.md) §4.
