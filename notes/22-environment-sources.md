# 22 — Environment sources (climate, water, land, population)

These are the predictor families for Paper 1's panel. Access details verified
2026-10-12; novelty position checked 2026-10-09.

## Climate — ERA5-Land (Copernicus CDS)

Hourly land-surface reanalysis, ~9 km, 1940–present: air temperature (mean/min/
max), precipitation, soil moisture, relative humidity. Aggregated to weekly
per-NUTS3 values. Requires a free CDS account and a one-time licence
acceptance; accessed with `cdsapi`.

## Water — the stagnant-water features (clinician request, 2026-10-09)

| Feature | Source | Notes |
|---|---|---|
| Permanent vs **temporary water**, permanent vs temporary **wetness** | Copernicus HRL **Water & Wetness** | 10/20/100 m; reference years 2015, 2018, 2021; tolerant of both optical and radar input |
| **Seasonality** (months with water, 0–12), **summer occurrence**, recurrence, transition history | JRC **Global Surface Water v1.4** | 30 m, monthly 1984–2021; available via Google Earth Engine (`JRC/GSW1_4/MonthlyHistory`, `.../GlobalSurfaceWater`) |
| **Rice fields** (class 213) and inland/coastal **wetlands** | CORINE Land Cover | 100 m; rice is a major *Culex* breeding habitat in Mediterranean Europe |
| Terrain wetness potential (TWI) | Copernicus DEM → computed | 30 m |
| Small water bodies (ponds, basins) | OSM water features (optional) | vector, fine-scale |

**Two caveats that must appear in the paper.** (1) These are **stagnation
proxies**, not stagnation measurements, and satellites cannot see the urban
containers, catch basins, drains and sewers where *Culex pipiens* also breeds.
(2) Year-specific water products end in 2021, so 2022–2025 uses **seasonal
climatology** (e.g. "typical July standing water"), documented as such; upgrade
when CLMS "Water Bodies" (2021/2024) lands.

**Novelty position:** static land cover is already used for European WNV
(*iScience* 2026); hydrology is used in California (Sambado et al. 2026, who show
irrigation decouples local water from rainfall). **Seasonal, satellite-derived
water dynamics as features in a European NUTS3 panel: not found.**

## Land cover and population

- **CORINE Land Cover** — wetlands, water bodies, rice, urban, agricultural,
  forest fractions per NUTS3.
- **Eurostat + GISCO** — population, population density, share over 65, GDP per
  capita, and the NUTS boundary geometries that define the spatial key. No
  account needed.

## Interface with the synthetic prototype

The prototype's placeholder columns `surface_water_fraction` and
`wetland_fraction` map onto these real features; the panel supplies the richer
versions (temporary vs permanent, seasonality, summer occurrence, rice) so
models developed on the prototype re-run without renaming anything.

Scope decisions and the frozen v1 layer list:
[`../papers/paper-1-data-panel/SCOPE.md`](../papers/paper-1-data-panel/SCOPE.md) §4.
