# SCOPE — Paper 1 (the data panel)

**Status:** DRAFT for sign-off, drafted 2026-10-12. Derived from
`papers/paper-1-data-panel/PLAN.md` §2.
**Rule:** once signed, this is frozen. Anything not listed here goes to the v2
wishlist at the bottom, not into the build.

| Sign-off | Name | Date |
|---|---|---|
| Programme lead | | |
| Supervisor | | |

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
**2011–2025.** Weekly during the transmission season (ISO weeks 20–45), annual
resolution outside it. Rationale: 2011 is the start of consistent ECDC
reporting; 2025 is the last complete season. The 2026 season is being collected
live and lands in v2.

### 3. Spatial unit
**NUTS3 (2021 definition)** as the primary key. A documented crosswalk for
NUTS 2013 and 2016 is shipped with the dataset. Non-EU areas use **GAUL**
codes, as ECDC's `placeofinfection` field mixes NUTS and GAUL.

### 4. Layers in v1
Human cases + climate + water/wetland + land cover + population.

| Layer | Source | Resolution |
|---|---|---|
| Human cases | ECDC vintages (harvest + archive) | NUTS3 × week |
| Climate | ERA5-Land (Copernicus CDS) | weekly aggregates per NUTS3 |
| Water / wetland | Copernicus HRL Water & Wetness, JRC Global Surface Water, CORINE wetlands + rice | fractions and seasonality per NUTS3 |
| Land cover | CORINE | fractions per NUTS3 |
| Population | Eurostat + GISCO boundaries | annual per NUTS3 |

**Deferred to v2:** animal outbreaks (ADIS/WAHIS), mosquito occurrence
(VectorNet), genomic features.

### 5. Licence and outputs
- **Data:** CC-BY-4.0, released on Zenodo with a versioned DOI.
- **Code:** licence pending a team decision (see `MASTER-PLAN.md` §7).
- **Formats:** Parquet as master; CSV per year for usability; machine-readable
  data dictionary (JSON Schema) plus a human-readable codebook.
- **Attribution:** ECDC and every other source credited in the dataset's
  README and the paper.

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
2. Submit the ECDC data request (supervisor authorisation).
3. **Italy × 2024 vertical slice** — the hard gate before scaling. Start with
   the no-account sources (Eurostat, CORINE, existing vintages) while accounts
   are being registered.
4. Weekly vintage harvester — must start before the next transmission week.
