# West Nile virus programme — standing decisions

Crisp, scoped rules. Date-stamped where they were settled. Project files
(`MASTER-PLAN.md`, per-paper `PLAN.md`) remain the authoritative plans.

## Programme structure

- The programme is **three papers** (user decision 2026-10-09, superseding the
  2026-10-08 numbering in which nowcasting was Paper 2):
  1. **Paper 1 — data panel.** One harmonised, validated, openly licensed
     dataset: NUTS3 × week, 2011–2025, human cases + climate + water/wetland +
     land cover + population, with documented missingness. Target: *Scientific
     Data*. No prediction claims inside this paper.
  2. **Paper 2 — transferability.** Cross-country temporal/spatial transfer
     tests for WNV risk models, including evaluation against "as reported at
     the time" labels versus final labels. Target: *GeoHealth* / *One Health* /
     *BMC Infectious Diseases*.
  3. **Paper 3 — nowcasting.** Delay-aware correction of European WNV
     surveillance counts. Target: *Eurosurveillance*, extended version *PLOS
     Computational Biology*.

## Paper 1 scope

- NUTS3 (2021 definition) × week, EU/EEA + Western Balkans + Turkey,
  2011–2025. Crosswalk for NUTS 2013/2016 and GAUL codes.
- **Water features are in scope** (clinician request, 2026-10-09): seasonal
  surface-water dynamics from Copernicus HRL Water & Wetness, JRC Global
  Surface Water (seasonality, summer occurrence), CORINE wetlands and rice
  fields, plus terrain wetness (TWI). Framing rule: these are **stagnation
  proxies**, not stagnation measurements; urban catch basins, sewers and
  containers are invisible to satellite data and this limitation must be
  stated in the paper.
- Water products end in 2021 for year-specific values: use seasonal
  climatology, document which columns are climatological, upgrade in v2 when
  CLMS "Water Bodies" (2021/2024) lands.
- One hard gate: the **Italy × 2024 vertical slice** must join all sources
  cleanly before scaling to all countries.

## Data rules

- **Real data only** under `data/raw/`; `data/raw/` is immutable and never
  hand-edited. New harvests are new dated files.
- **Synthetic data only** in `papers/paper-2-transferability/sandbox/`, clearly
  labelled, never quoted as a finding.
- Generated tiers (`data/interim/`, `data/processed/`) are not versioned;
  `raw/` is.
- Provenance (source URL + retrieval date) is mandatory for every raw file.
- ECDC aggregate data is open via the Atlas REST API (NUTS3 × week CSV, human cases plus bird and equid counts, 2015–2020); no data request is needed, and case-level requests are suspended. The programme does not depend on a request.

## Novelty policy

- Claims are phrased "to our knowledge, at the time of writing" and backed by
  date-stamped search records (searches run 2026-09-30 and 2026-10-09:
  PubMed, Europe PMC full text + preprints, GitHub, web).
- Verified gaps: European NUTS3 delay-aware nowcasting (US precedents only);
  cross-country WNV transfer evaluation (none indexed); seasonal satellite
  water dynamics as European WNV features (closest work is Californian —
  Sambado et al. 2026, irrigation decoupling).
- Competitor watch: EYWA / NOA Greece (Greece-scoped XAI models); Farooq &
  Semenza panel "v2-revision" in the pipeline. Preprint as soon as results
  exist.

## Paper 2 bridge

- Optional **early bridge** (2026-10-09): adapt the transferability framework
  to the public Farooq & Semenza panel (NUTS3 × year, 2007–2024) from October
  2026, then re-run on our own panel when it lands (target December 2026).
- Licence of that public panel is unstated: use with full citation, do **not**
  redistribute their data; our own panel is the redistributed artifact.
- Strict-ordering decision (hold Paper 3 until Paper 2 submits vs take the
  bridge) is pending with the supervisor.
- Interim real data for the prototype: the public **Farooq & Semenza panel**
  (NUTS3 × year, 2007–2024) can be used immediately while the programme's own
  panel is built.
- Canonical home of the synthetic prototype is
  `papers/paper-2-transferability/sandbox/`; `docs/prototype/WNV_codes/` holds a
  pointer only — never keep a second copy.

## Evidence on record

- Revision magnitude, 2025 season: 26 affected regions on 7 Aug → 128 on
  27 Sep; 23 of 26 shared regions revised upward; Napoli 4 → 72 confirmed.
  Reproduced by `tests/test_vintages.py` from `data/raw/ecdc_weekly/`.
