# Paper 1 (Concept A) — The European WNV Data Panel

**Status:** Plan for execution. Target start: immediately.
**Deliverables:** one peer-reviewed data descriptor, one open dataset (Zenodo DOI), one public code repository.
**Estimated duration:** 8–10 calendar weeks at roughly half-time effort.
**Target journal:** *Scientific Data* (primary), *Data in Brief* / *GigaScience* (fallbacks).

---

## 0. Naming note (read this first — three papers share this repo)

| Name in this file | What it is | Where it lives |
|---|---|---|
| **Paper 1 (Concept A)** | The real-data panel: this document | `papers/paper-1-data-panel/PLAN.md` |
| **Paper 2 (Concept C)** | Transferability / emergence modelling | `papers/paper-2-transferability/PLAN.md` (code sandbox in `sandbox/`, currently synthetic — to be re-run on the real panel from this paper) |
| **Paper 3 (Concept B)** | Nowcasting / reporting-delay correction | `papers/paper-3-nowcasting/PLAN.md` |

Paper 1 is the substrate for Papers 2 and 3. Build it first.

---

## 1. Summary in one paragraph

Across Europe, information about West Nile virus exists in at least six separate public systems: human case counts (ECDC), animal outbreaks (EFSA/ADIS, WOAH), mosquito occurrence (VectorNet/GBIF), climate reanalysis (Copernicus), land and water characteristics (Copernicus, CORINE), and population statistics (Eurostat). Each uses different geographic units, time resolutions, formats, and licences, so no researcher can currently merge them without months of manual work — which is why every published European WNV modelling paper has rebuilt its own private, partial dataset. This project will build one harmonised, documented, openly licensed panel: one row per small administrative region (NUTS3) per week, 2015–2025 (2011–2014 only where a verifiable source exists), with all six families of variables, explicit missingness metadata, and a permanent DOI. The paper is a data descriptor: it documents what the dataset contains, proves it correct against published sources, and shows how to use it.

---

## 2. Five scope decisions to freeze before writing any code

1. **Geography.** EU/EEA plus Western Balkans plus Turkey (align with the 21-country set used by Farooq & Semenza, plus Cyprus, Greece, Portugal). Exclude overseas territories (French Guiana, Canaries — different epidemiology, different NUTS handling).
2. **Time.** 2015–2025 fully (2011–2025 targeted), weekly during the transmission season (weeks 20–45) and annual otherwise. Rationale: official regional data begins in 2015 (ECDC Atlas API, 2015–2020; weekly app, 2021–2026); 2025 is the last complete season; 2026 is collected live and goes into v2. 2011–2014 is included only where a verifiable published source exists, with the gap documented.
3. **Spatial unit.** NUTS3 (2021 definition) as the primary key, with a documented crosswalk for NUTS 2013 and 2016, plus GAUL codes for non-EU areas (Serbia, Kosovo, Albania, etc.) because ECDC's `placeofinfection` mixes NUTS and GAUL.
4. **Layers in v1.** Human cases + climate + water/wetland + land cover + population. Animal outbreaks and mosquito occurrence are **v2** unless track E finishes early (they exist but cost extra weeks; do not let them block v1).
5. **Licence and output format.** CC-BY-4.0; Parquet as master, CSV per year for usability; machine-readable data dictionary (JSON Schema) plus human-readable markdown codebook.

Write these five decisions into a one-page `SCOPE.md` and treat it as frozen. Every scope creep request goes into a `v2-wishlist.md` instead.

---

## 3. The doctor's question: can we know about stagnant water?

**Short answer: yes — several real, open datasets exist that approximate it, and this would be a genuine differentiator for the panel.** Two honest caveats up front:

- No satellite or map product measures "stagnation" directly. We approximate it with *temporary water frequency*, *seasonality of water presence*, *wetness*, *terrain wetness potential*, and *irrigated/rice land*.
- The most productive breeding sites for *Culex pipiens* in cities are **catch basins, sewers, drains, and small containers**, which are invisible from space at any resolution. So the water features capture the *landscape* component of breeding habitat, not the *peridomestic* component. This must be stated plainly in the paper, and it is exactly the kind of honest limitation reviewers reward.

### 3.1 Datasets that exist

| Dataset | What it gives | Resolution | Coverage | Access |
|---|---|---|---|---|
| **Copernicus HRL "Water and Wetness"** | Four classes: permanent water, **temporary water**, permanent wetness, temporary wetness | 10 m / 20 m / 100 m | reference years 2015, 2018, 2021 (EU-wide) | Copernicus Land Monitoring Service / CDSE |
| **JRC Global Surface Water v1.4 (Pekel et al.)** | Monthly water presence 1984–2021; plus occurrence (0–100 %), **seasonality (0–12 months)**, recurrence, transitions | 30 m | global, monthly 1984–2021 | Google Earth Engine (`JRC/GSW1_4/MonthlyHistory`, `JRC/GSW1_4/GlobalSurfaceWater`), Global Surface Water Explorer, COG on S3 |
| **Copernicus "Water Bodies" group** | Water extent, ice extent, water level, lake water quality | 10 m | 2021, 2024 landing on CDSE (expected Q4 2026) | CDSE |
| **CORINE Land Cover** | Wetlands classes (inland + coastal), water bodies, **rice fields (class 213)**, irrigated land | 100 m | 1990–2018 (Europe) | Copernicus / EEA |
| **Copernicus DEM** | Elevation → Topographic Wetness Index (computed) | 30 m | Europe | Copernicus Data Space |
| **OpenStreetMap water features** | Ponds, basins, reservoirs, ditches as vectors (optional fine-scale proxy) | vector | live | OSM / Geofabrik extracts |
| **EU-Hydro / HydroLAKES** | Permanent water body networks and attributes | vector | Europe / global | Copernicus / HydroLAKES |

### 3.2 Proposed water feature columns (computed per NUTS3)

| Column | Source | Meaning |
|---|---|---|
| `water_perm_frac` | CLMS W&W | % of region that is permanent water |
| `water_temp_frac` | CLMS W&W | % of region that is **temporary water** ← the stagnation proxy |
| `wetness_perm_frac`, `wetness_temp_frac` | CLMS W&W | % of region with permanent / temporary wetness |
| `gsw_occ_mean` | JRC GSW | mean water occurrence 0–100 % |
| `gsw_seasonality_mean` | JRC GSW | mean number of months water is present (low values = seasonal, ephemeral, stagnation-prone) |
| `gsw_summer_occ` | JRC GSW monthly | mean July + August water occurrence across available years — **standing water during the transmission season** |
| `gsw_recurrence_mean` | JRC GSW | inter-annual return frequency (ephemeral vs stable) |
| `rice_frac` | CORINE 213 | % of region in rice fields (major *Culex* breeding habitat in Mediterranean Europe) |
| `wetland_frac` | CORINE | % of region in inland and coastal wetlands |
| `twi_mean`, `twi_sd` | Copernicus DEM | terrain wetness potential |
| `osm_water_density` | OSM | number of small water bodies per km² (optional) |
| `dist_to_water_m` | GSW / EU-Hydro | distance from the population-weighted centroid to the nearest permanent water |

Optional derived feature (state clearly as a proxy, not a measurement): `stagnation_potential` = f(temporary water fraction, summer occurrence, days above 25 °C). Include only if the validation in Phase 4 supports it.

### 3.3 Time-coverage problem and how we handle it

JRC GSW stops in 2021; CLMS W&W exists only for 2015/2018/2021. For the 2022–2025 weekly dynamics we therefore use water variables as **seasonal climatology** (e.g. "typical July standing water"), which is defensible and stable, and we flag in the codebook exactly which water variables are static-climatological versus year-specific. When CLMS "Water Bodies" 2021/2024 lands on CDSE, a v2 can upgrade these to year-specific.

### 3.4 Novelty status of the water idea (checked 9 October 2026)

- **Already done:** static land cover and wetlands as WNV predictors in Europe (*iScience* 2026, "Spatial role of land cover on West Nile virus disease in Europe"); rice-field mosquito management reviews (*J Environ Manage* 2024).
- **Done elsewhere, not in Europe:** hydrology and WNV in California's Central Valley, including irrigation decoupling (Sambado et al., 2026 preprint, *Culex tarsalis*, 21-year panel); agriculture–urban interfaces in the United States (*Biology Letters*).
- **Not found:** satellite-derived **seasonal** surface-water dynamics (temporary water, seasonality, summer occurrence) as features in a **European NUTS3-level** WNV panel. This is the differentiator — and Sambado et al. provides the scientific justification for why it matters (irrigation decouples local water from rainfall, so local water data is needed, not just precipitation).

Cite both and state the difference explicitly in the paper's Introduction.

---

## 4. Full data source list (all tracks)

### Track A — Human cases (the outcome variable)
- **A1 (proven):** ECDC Atlas REST API — official NUTS3 × week export of human cases plus bird and equid outbreak counts, 2015–2020, no request required. Extractor to be built (`scripts/extract_atlas.py`).
- **A2 (proven):** weekly report app `wnv-weekly.ecdc.europa.eu`, 2021–2026, NUTS3 cumulative counts per as-of date — already parsed (Napoli 4→72; 23 of 26 regions revised); weekly capture to run every week of the season.
- **A3:** 2011–2014 backfill from the published Farooq & Semenza panel (NUTS3 × year, 2007–2024, ECDC verification sheets) and any EU Open Data Portal files; documented as the weaker-provenance window.
- **A4:** monthly app `wnv-monthly.ecdc.europa.eu` (includes animal context per month).

### Track B — Climate (ERA5-Land via Copernicus CDS)
Weekly aggregates per NUTS3: `t_mean`, `t_min`, `t_max`, `precip_sum`, `soil_moisture`, `rh_mean`; plus seasonal anomalies (`spring_t_anomaly`, `winter_t_anomaly`).

### Track C — Water and land (the doctor's track)
As in §3.2.

### Track D — Static and demographic (Eurostat + GISCO)
Population, population density, share over 65, GDP per capita, NUTS boundaries (GISCO).

### Track E — One-Health (v2, start only if time permits)
Animal outbreaks (WOAH WAHIS events; ECDC monthly tables), mosquito occurrence (VectorNet via GBIF), bird occurrence (GBIF/eBird).

---

## 5. Phase plan

| Phase | Weeks | Work | Milestone / gate |
|---|---|---|---|
| **0 — Decisions** | 0.5 | `SCOPE.md` (the five decisions), authorship, licence | Scope frozen |
| **1 — Infrastructure** | 0.5 | GitHub repo, Python env (geopandas, rioxarray, xarray, cdsapi, earthengine-api, pandas), accounts (CDS, GEE, CLMS, Eurostat), pipeline skeleton (Snakemake or Make) | Repo runs "hello world" end-to-end |
| **2 — Vertical slice** | 1–2 | **Italy × 2024 only**, all tracks: human cases + ERA5 + water + CORINE + population → one joined NUTS3-week table | **Gate:** pipeline proven on one country-year before scaling |
| **3 — Scale acquisition** | 2–4 | All countries, 2015–2025; Atlas API extractor and weekly capture running | M1: all raw sources on disk with provenance table |
| **4 — Harmonisation** | 2 | NUTS crosswalk, zonal statistics, weekly calendar, missingness and surveillance-activity metadata | M2: master table built; documented gaps |
| **5 — Validation** | 1 | Cross-check totals vs Farooq/Semenza panel, the three Hosted ArcGIS snapshots, ECDC annual reports, Fania 2025 (Italy SIR); reproduce one published result | M3: technical validation figures = paper's Table 1 + Fig 1 |
| **6 — Documentation** | 1 | Data dictionary (JSON Schema + markdown codebook), usage notebook, Zenodo deposit, DOI, CC-BY-4.0 | M4: dataset citable |
| **7 — Manuscript** | 1–2 | *Scientific Data* structure: Background & Summary, Methods, Data Records, Technical Validation, Usage Notes | Submitted; preprint posted |

---

## 6. Validation plan (technical validation section)

1. **Human cases:** compare panel totals against (a) ECDC annual reports, (b) Farooq/Semenza annual panel, (c) the three Hosted ArcGIS cumulative snapshots. Report agreement per country-year.
2. **Climate:** spot-check ERA5-Land weekly aggregates against ECA&D station data for three countries.
3. **Water:** sanity-check temporary-water fractions against known wetland regions (Po Valley, Camargue, Ebro Delta, Evros) — the places should light up.
4. **End-to-end:** reproduce one published quantitative result on the panel (e.g. Fania et al.'s SIR–mosquito-positivity correlation, or a simple seasonal case-vs-temperature association). This is what *Scientific Data* means by technical validation.

---

## 7. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| NUTS boundary changes 2013→2016→2021 silently break joins | High | Crosswalk table built in Phase 4 and published with the dataset; validation step 1 catches failures |
| ECDC vintage scraping breaks when the site changes | Medium | Harvester parses the embedded structure and fails loudly; all past snapshots already archived locally |
| Water products lack 2022–2025 year-specific data | Certain | Use seasonal climatology; document which columns are climatological; upgrade in v2 when CLMS Water Bodies lands |
| Scope creep from One-Health layers | High | v1 excludes animal/vector by decision; wishlist file |
| Someone publishes a similar European panel first | Low | Fania 2025 is Italy-only; Farooq/Semenza is annual and not a descriptor; preprint after Phase 5 |

---

## 8. Start here — the first five actions, in order

1. **Write `SCOPE.md`** with the five frozen decisions (§2). Half a day. Nothing else starts until this exists.
2. **Create the repository and accounts**: GitHub repo, Zenodo account, Copernicus CDS login, Google Earth Engine registration, Eurostat API test. One day.
3. **Build the Atlas API extractor and the weekly capture** — official 2015–2020 data on demand; 2021+ archived every week (the only time-critical item).
4. **Build the vertical slice: Italy × 2024**, all tracks joined into one NUTS3-week table. This is the single most informative piece of work: it forces every format, join, and calendar problem into the open while the scope is still small. Two weeks maximum; if it takes longer, the problem is in the design, not the data.
5. **Show the doctor the water features on Italy** — temporary-water fraction, summer occurrence, rice fraction mapped over the Po Valley against the 2024 case map. This is the demo that confirms the feature idea works and keeps the clinical stake in the project visible.

---

## 9. What this unlocks

- **Paper 2 (transferability):** the real panel replaces the synthetic data; `run_wnv_transferability_study.py` re-runs against it with NUTS3 keys and only constructible features.
- **Paper 3 (nowcasting):** the vintages archive and the region-week skeleton come from this pipeline.
- **Long-term:** a citable European WNV benchmark that later groups must use and cite — the position the Farooq/Semenza panel occupies informally, but with a DOI, weekly resolution, and documented provenance.
