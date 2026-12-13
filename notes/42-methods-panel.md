# 42 — Panel construction: keys, outcome, and the Italy × 2024 gate

How the NUTS3 panel is assembled, and the evidence that the joins hold.
Built by [`../scripts/build_italy_slice.py`](../scripts/build_italy_slice.py).
Source caveats live on the source pages ([21](21-ecdc-access.md),
[22](22-environment-sources.md)); this page holds the design and the result.

## Keys and grain

| Layer | Key | Grain | Italy availability |
|---|---|---|---|
| Regions | NUTS 2021 level 3 `NUTS_ID` | region | 107 |
| Population | Eurostat geo code | region-year | 107 |
| Water | Earth Engine zonal statistic | region | 107 |
| Outcome | ECDC `place_code` | region-season (cumulative) | 38 affected in 2024 |

## Features in the slice

| Column | Meaning |
|---|---|
| `gsw_occurrence`, `gsw_seasonality`, `gsw_recurrence` | long-term character: share of months with water, months per year, recurrence |
| `summer_wet_fraction` | share of the region under water in an average Jul–Sep month, 2015–2021 |
| `summer_wet_months` | within-summer persistence: how many of the 21 summer months held water |
| `summer_water_std` | between-year variability — permanent water barely moves, temporary water swings with the rain |
| `summer_water_km2` | mean summer water extent in km² |
| `elderly_fraction` | share of the population aged 65+ (Eurostat `Y_GE65`), the group that carries WNV severity |
| `longitude`, `latitude` | region centroid (largest ring, so island regions stand for their mainland) — points the region for distance-style features |
| `lc_*_fraction` | CORINE 2018 share of the region in agriculture, irrigated land, rice paddies, wetland, water, urban, forest (nested: agriculture ⊃ irrigated ⊃ rice) |
| `elevation_mean_m`, `elevation_min_m` | terrain from SRTM, which stratifies the lowland plains from the hills |
| `spring_ndvi_mean`, `jjas_ndvi_mean` | MODIS NDVI for the same windows — seasonal vegetation, not land cover |
| `spring_rh_mean`, `jjas_rh_mean` | relative humidity from the ERA5 dewpoint (Magnus formula) |
| `spring_wind_mean`, `jjas_wind_mean` | 10 m wind speed from the ERA5 u/v components (m/s) |
| `spring_t2m_mean`, `spring_precip_sum` | April–May temperature and rainfall — the early-season breeding window |

**Column check (2026-10-13).** `make check-slice` compares the slice against every
consumer that needs a column — the prototype's feature list, the water columns
proposed in the Paper 1 plan, the five v1 layers, and the delay study — and writes
`data/interim/italy_2024_schema_check.md`. Result: 21/21 integrity checks pass
(row count, blanks, ranges, nested land-cover groups, the weekly grain covering
every region and every day of the leap year, and no column empty everywhere in
either file), 29 required items present,
7 absent by a recorded decision, and **three water questions still open**: the
direct temporary-vs-permanent fractions (CLMS Water & Wetness, which
[22](22-environment-sources.md) lists as a scope source but the slice replaced with
GSW proxies — the substitution needs recording either way), terrain/distance
wetness (TWI, distance to permanent water), and counted history for 2021–2024.
| `jjas_t2m_mean`, `jjas_t2m_max`, `jjas_precip_sum` | June–September temperature and rainfall — the transmission window |

## Outcome definition

**Counts are not in this slice, and for 2024 they cannot be.** The 2024 vintages
carry four columns — a region list — with no case numbers, so the season outcome
is the binary flag plus the date the region first appeared. Case counts exist
elsewhere and reach the panel only when a season has them:

| Season | Source | Grain | Counts |
|---|---|---|---|
| 2016–2020 | ECDC Atlas archive | region × week, cumulative as of that week | confirmed + all cases |
| 2021–2023 | ECDC annual regional tables | region × season | confirmed + all cases |
| 2024 | weekly app vintages | region × season | none (binary only) |
| 2025 | weekly app vintages | region × season | confirmed + probable |

Counts arrive with the annual regional tables for 2021–2023 (verified 2026-11-11).
| 2026 | weekly app vintages | region × season | confirmed + probable + total |
| 2007–2024 | Farooq & Semenza public panel | region × **year** | `wnf_sum` (annual) |

The 2025 season shows how the counts behave: Italian confirmed cases climb
77 → 168 → 577 → 676 → 714 → 787 across the captures, with the region list
growing 15 → 64 — the Napoli 4 → 72 revision at country scale. When a counts
column is added it therefore needs a per-season source recorded beside it, the
same way the climate tables carry a provenance sidecar.

**Two independent corroborations of the 2024 outcome.** The public Farooq &
Semenza panel — built by a different team from ECDC's published tables, its own
pipeline and its own repairs — puts 66 Italian regions as ever invaded by 2024,
and **all 38 regions our captures mark affected in 2024 are in that set**, with
all 7 of their 2024 first invasions among our 38. Its 2016–2020 invasion years
agree with our Atlas archive in 67 of 85 testable cases, and every residual is
accounted for (code revisions their provenance file documents, or seasons where
ECDC itself listed a handful of regions). Details:
`data/interim/farooq_verification.md`.

`affected = 1` if the region appears in the season's **final weekly vintage**
(2024: the 30 December capture, from 9 archived snapshots). Regions that appear
mid-season and are dropped from the final table are listed in the coverage
report — an outcome built only from the last capture would miss them, so the
union across vintages is carried alongside as a check.

## The Italy × 2024 gate (2026-10-13)

Rebuilds in seconds from cached layers (the Earth Engine water pass costs about
two minutes when refreshed, the climate summary 20 s). Regenerable with
`python scripts/build_italy_slice.py`; coverage report at
`data/interim/italy_2024_coverage.md`.

| Check | Result |
|---|---|
| NUTS3 regions | 107 |
| … with population | 107 |
| … with water statistics | 107 |
| … with an elderly share | 107 |
| … with land cover | 107 (CORINE 2018 + SRTM) |
| … with vegetation | 107 (MODIS NDVI) |
| … with climate statistics | 107 (season summaries and the region × week table, both from Earth Engine; the CDS rebuild is a provenance swap) |
| … affected in 2024 | 38 (36 %) |
| ECDC codes unmatched to a boundary | **0** |
| Region names agree between GISCO and ECDC | verified by eye, see below |

**Water layer validation.** The ten Italian regions with most summer water are
Brescia (239 km²), Verona (177), Ferrara (147), Viterbo (131), Foggia (129),
Perugia (125), Como (103), Varese (102) — Lake Garda and Lake Iseo, the Po
delta, Lake Bolsena, the Foggia lagoons, Lake Trasimeno, Lake Como, Lake
Maggiore. European summer totals come to 2,717 km² for Italy, 0.91 % of its land,
and each named lake appears at its expected size.

**First look, not a finding.** Comparing the 38 affected against the 69
unaffected regions (medians): population density 212 vs 162 per km², summer
water 10.4 vs 8.0 km², **inter-annual water variability 0.0008 vs 0.0004 — twice
as unstable in affected regions** — and **spring rainfall 293 vs 167 mm**
(summer 421 vs 275 mm). Temperature separates nothing: spring 14.8 vs 14.6 °C,
summer 23.05 vs 23.12 °C.

The newer columns separate them less, and that is informative: **elderly share
is level** (24.7 % vs 25.4 %), **summer humidity is higher** in affected regions
(71.1 % vs 66.0 %) while spring NDVI is *lower* (0.60 vs 0.65) — consistent with
agricultural lowlands being greener later but less vegetated in April–May.

Land cover separates them more sharply than anything else so far:
**agriculture 66 % vs 50 %**, forest 23 % vs 33 %, **mean elevation 242 m vs
485 m**. Sorting by terrain alone: **51 % of the 43 lowland regions (< 300 m) were
affected against 25 % of the 64 upland ones.** Sparse habitats behave as
presence/absence rather than dose — rice paddies above 0.5 % of area in 24 % of
affected regions vs 4 % of unaffected — and rice is *not* monotonic: the three
most rice-heavy provinces (Vercelli 39 %, Novara 34 %, Biella 5 %) were all
unaffected, while Pavia (36 %), Milano (10 %), Ferrara (6 %) were. The most unstable summer water sits in
the irrigated and riverine north (Gorizia, Venezia, Rovigo, Pavia — the rice
paddies, Udine); the most stable is in urbanised or dry regions (Monza, Pescara,
Isernia). Long-term water *occurrence* runs the other way — 77.9 % vs 85.1 % —
and seasonality is nearly equal (9.1 vs 9.7 months).

The shape of the signal is therefore **people, rain, and unstable seasonal water
— not permanent water, and not temperature** — which is the mechanism the
clinician predicted and the Californian work found (irrigation decoupling local
water from rainfall).

**The confound to keep in view.** Land cover shows that the affected set is
essentially the *lowland agricultural plain*: an irrigated, densely populated
flatland whose hills behind it are forested and unaffected. Elevation, land
cover, rainfall and population are all pointing at the same place, so the single
country-season cannot separate "irrigated habitat" from "lowland agriculture
with people in it" — or from "the plain where the mosquito species lives". The multi-country, multi-year panel exists to separate those 4 readings, which is
why land cover, water, climate and population stay as separate columns instead of
collapsing into one index.

## What the gate proved, and what it did not

Proved: every source joins on a key we already hold; the region key survives
between GISCO, Eurostat and ECDC without a code map; the water features are real
and interpretable; the climate layer joins too; the whole slice rebuilds in
seconds from cache.

Not yet tested: non-Italian `place_code`s (GAUL-style codes for non-EU countries,
border revisions) will need a map that Italy did not; animal/host layers are
absent; and climate currently proves the **season summary** only — the region ×
week table comes from the same module once the Copernicus download clears.

## Constraints the gate found

- **2024 vintages carry no case counts** — four columns only, so the outcome is
  binary there; counts start with the 2025 season ([21](21-ecdc-access.md)).
- **JRC Global Surface Water ends December 2021**, so summer water is a
  2015–2021 July–September climatology. Forecast-safe, but blind to drought-year
  variation ([22](22-environment-sources.md)).
- **GISCO leaves `AREA_KM2` empty for Italy**, so region areas are computed
  geodesically from the boundary geometry (validated against published province
  areas: within 0.3 %).
- **The slice's climate comes from Earth Engine, not from CDS.** Copernicus holds
  year-long requests in its queue for hours, so the slice uses Earth Engine's copy
  of the same ECMWF product (`ECMWF/ERA5_LAND/DAILY_AGGR`) and records the route in
  a provenance sidecar beside each table; the queue mechanics and how to check them
  live in [22](22-environment-sources.md).
- **Do not read the land-cover columns as independent inputs.** They are nested
  shares of one classification (see the column note above, and the grouping in
  [22](22-environment-sources.md)), so their coefficients cannot be interpreted
  separately; the same holds for reading a 2018 land-cover map as anything other
  than structural — which is what lets it be reused every year without leaking.
- **What the synthetic prototype carried and this panel does not**, each for a
  reason: `wnv_deaths` (**no death or fatality measure exists anywhere in the
  Atlas WNF catalogue** — severity needs another source), `surveillance_intensity`
  (dropped: it measures reporting, not risk — decision 2026-10-09),
  `climate_group` and `synthetic_environmental_score` (artefacts of the generator,
  not observations), and the lag / anomaly / rolling-mean columns (derived in
  modelling, out of scope for the published panel per `SCOPE.md`).
- **Two climate grains, measured apart.** The season summary uses exact calendar
  windows (April–May, June–September). The region × ISO-week table —
  `italy_<year>_weekly_climate.csv`, the nowcasting grain — carries temperature
  (mean, max, min), dewpoint, humidity, wind and rainfall per week, and aggregates
  by ISO week, whose Monday-based windows run about four days wider. Rebuilding the
  season summary *from the weekly rows* differs by 0.10 °C (spring temperature),
  0.28 °C (summer) and 37 mm of summer rain on average, all of it the window
  edge. Both are kept and the gap is measured, because a reviewer will ask which
  grain a feature came from.
