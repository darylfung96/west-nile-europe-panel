# SCOPE — Paper 1 (the data panel)

**Status:** APPROVED by the programme lead on 2026-10-12; supervisor's
counter-signature pending (it does not block the build). The decisions below are
treated as frozen from this date. Derived from
`papers/paper-1-data-panel/PLAN.md` §2.
**Rule:** once frozen, anything not listed here goes to the v2 wishlist at the
bottom, not into the build.

| Sign-off | Name | Date |
|---|---|---|
| Programme lead | *(name to complete)* | **2026-10-12 — approved** |
| Supervisor | | pending |

---

## The five decisions

### 1. Geography
EU/EEA plus the Western Balkans plus Turkey — aligned with the country set used
by Farooq & Semenza (AL, AT, BG, CY, CZ, DE, EL, ES, FR, HR, HU, IT, ME, MK,
NL, PT, RO, RS, SI, SK, TR), plus any EU/EEA members missing from that list.
**Excluded:** overseas and outermost territories (French Guiana, Canary
Islands, Azores/Madeira if NUTS-incompatible) — different epidemiology and
breaks the region key.

### 2. Time
**2011–2025 targeted; 2015–2025 delivered** (see the source-reality note below). Weekly during the transmission season (ISO weeks 20–45), annual
resolution outside it. Rationale: 2011 is the start of consistent ECDC
reporting; 2025 is the last complete season. The 2026 season is being collected
live and lands in v2.

**Source reality (verified 2026-10-12).** Official regional data begins in 2015.
The ECDC Atlas open API provides NUTS3 × week human cases, plus bird and equid
outbreak counts, for **2015–2020**; the weekly report application covers
**2021–2026** (live capture plus archives). No official regional dataset was
found for **2011–2014**. Proposed refinement: v1 covers **2015–2025**
completely, includes 2011–2014 only where a verifiable source exists (for
example the published Farooq & Semenza panel, 2007–2024), and documents the gap
explicitly.

### 3. Spatial unit
**NUTS3 (2021 definition)** as the primary key. A documented crosswalk for
NUTS 2013 and 2016 is shipped with the dataset. Non-EU areas use **GAUL**
codes, as ECDC's `placeofinfection` field mixes NUTS and GAUL.

### 4. Layers in v1
Human cases + climate + water/wetland + land cover + population.

| Layer | Source | Resolution |
|---|---|---|
| Human cases | ECDC Atlas open API (2015–2020); weekly report app, archived (2021–2026) | NUTS3 × week |
| Climate | ERA5-Land (Copernicus CDS) | weekly aggregates per NUTS3 |
| Water / wetland | Copernicus HRL Water & Wetness, JRC Global Surface Water, CORINE wetlands + rice | fractions and seasonality per NUTS3 |
| Land cover | CORINE | fractions per NUTS3 |
| Population | Eurostat + GISCO boundaries | annual per NUTS3 |

**Deferred to v2:** animal outbreaks and mosquito occurrence. Note that bird and
equid outbreak counts turned out to be available from the same open Atlas API
(2015–2020) and the monthly report app (2021+), so this is a scheduling
deferral, not a data-availability one. Genomic features are also deferred.

**Interface with the synthetic prototype.** The prototype's placeholder columns
`surface_water_fraction` and `wetland_fraction` correspond to the water features
below; the panel will provide the real, richer versions (temporary vs permanent
water, seasonality, summer occurrence, rice fraction) so that models developed
on the prototype can be re-run against real inputs without renaming anything.

### 5. Licence and outputs
- **Data:** CC-BY-4.0, released on Zenodo with a versioned DOI.
- **Code:** licence pending a team decision (see `MASTER-PLAN.md` §7).
- **Formats:** Parquet as master; CSV per year for usability; machine-readable
  data dictionary (JSON Schema) plus a human-readable codebook.
- **Attribution:** ECDC and every other source credited in the dataset's
  README and the paper.

---

## Modelling target this panel must serve

(from the programme discussion, 2026-10-12)

The first modelling paper predicts, for each region and forthcoming season, the
**probability of at least one reported local human case** (secondary outcome:
seasonal case counts). Consequences for the data:

1. Locally acquired versus imported cases must be distinguishable, and cases
   missing that classification documented — ECDC discards such cases from its
   weekly map.
2. Case dates must be retained (date of onset, date of notification, date used
   for statistics), not collapsed to a season label — the reporting-delay follow-
   on study depends on them.
3. Every derived feature must be **forecast-date safe**: reproducible from
   information available before the target season. No within-season or future
   information may leak into pre-season features.

## Data access route (verified 2026-10-12)

- **ECDC aggregate data is openly available** through the Atlas REST API
  (`atlas.ecdc.europa.eu/public/AtlasService/rest`): CSV export at NUTS3 × week,
  human cases plus bird and equid outbreak counts. No request needed.
- **Case-level third-party requests are suspended** (legal review, Regulation
  (EU) 2022/2371); aggregate requests continue but are no longer on the
  critical path.
- Consequence: the published dataset depends only on open sources.

---

## What each decision locks (consequences)

- Decisions 1–3 fix the join key. Any region that cannot be expressed as
  NUTS3-2021 (with a crosswalk) or GAUL is dropped, and the dropped list is
  published.
- Decision 4 fixes the build order: human → climate → water → land → population.
  Deferred layers must not block v1.
- Decision 5 fixes the release pipeline: anything not CC-BY-compatible cannot
  enter the dataset.

## Out of scope for v1 (wishlist — do not build)

1. Animal outbreaks, mosquito occurrence, avian/bird data (v2, One-Health).
2. Genomic or sequence features (belongs to the modelling papers, not the panel).
3. Year-specific water observations for 2022–2025 — the products end in 2021;
   v1 uses seasonal climatology and documents it. Upgrade when CLMS "Water
   Bodies" (2021/2024) lands.
4. The 2026 season (collected live into v2).
5. Any derived modelling output (lags, history features) beyond the documented
   columns in the Paper 1 plan.

## After sign-off — immediate sequence

1. Account setup: Copernicus CDS, Google Earth Engine, Zenodo (and CLMS if required).
2. Build the **Atlas API extractor** (official 2015–2020 human + animal counts) and keep the 2021+ weekly capture running.
3. **Italy × 2024 vertical slice** — the hard gate before scaling. Start with
   the no-account sources (Eurostat, CORINE, existing vintages) while accounts
   are being registered.
4. Weekly vintage capture — must start before the next transmission week.
