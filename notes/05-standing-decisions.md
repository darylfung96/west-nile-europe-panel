# West Nile virus programme — standing decisions

Crisp, scoped rules. Date-stamped where they were settled. Project files
(`MASTER-PLAN.md`, per-paper `PLAN.md`) remain the authoritative plans.

## Programme structure

- **Three papers, numbered as settled on 2026-10-09** (superseding the
  2026-10-08 numbering in which nowcasting was Paper 2): Paper 1 = data panel,
  Paper 2 = transferability, Paper 3 = nowcasting. The programme email calls the
  transferable-forecasting paper "the first paper": here it is Paper 2, because
  Paper 1 is the dataset it consumes.
- **Provisional title for Paper 2:** *Transferable forecasts of West Nile virus
  risk in Europe*.
- Content, targets and status of each paper: [30-papers](30-papers.md). Live
  open decisions: [10-active](10-active.md).

## Paper 1 scope

- NUTS3 (2021 definition) × week, EU/EEA + Western Balkans + Turkey,
  2015–2025 fully (2011–2014 only where a verifiable source exists).
  Crosswalk for NUTS 2013/2016 and GAUL codes.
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
- ECDC aggregate data is open (Atlas REST API) — the programme depends on no
  data request. Mechanics: [21-ecdc-access](21-ecdc-access.md).
- **Capture cadence (2026-10-13):** the weekly report archive is captured **on
  demand, not on a schedule**. Off-season captures repeat a frozen table, so only
  in-season weekly captures carry new information; the Wayback backfill recovers
  any week the Internet Archive holds. Inventory: `data/README.md`.

## Novelty policy

- Claims are phrased "to our knowledge, at the time of writing" and backed by
  date-stamped search records (searches run 2026-09-30 and 2026-10-09:
  PubMed, Europe PMC full text + preprints, GitHub, web).
- Verified gaps: European NUTS3 delay-aware nowcasting (US precedents only);
  cross-country WNV transfer evaluation (none indexed); seasonal satellite
  water dynamics as European WNV features (closest work is Californian —
  Sambado et al. 2026, irrigation decoupling).
- Competitor watch: keep the entries in [50-sources](50-sources.md) current;
  preprint as soon as results exist.

## Paper 2 real-data start

- **Real data starts now** (2026-10-12): the transferability framework runs on
  the public Farooq & Semenza panel (NUTS3 × year *at risk*, 2007–2024)
  immediately and re-runs on the programme's own panel when it lands (target
  December 2026).
- That panel is **MIT-licensed** (release `v2-revision`) and is **not a case
  panel** — its rows stop at each region's first invasion, so it supplies
  first-invasion history rather than annual counts. Cite it; keep our own panel
  the redistributed artifact ([23-other-datasets](23-other-datasets.md)).
- Sequencing follows the programme email: transferable forecasting first,
  delay-aware short-term forecasting as a follow-on, with prospective validation
  in the 2027 season (the only hard deadline).
- Canonical home of the synthetic prototype is
  `papers/paper-2-transferability/sandbox/`; `docs/prototype/WNV_codes/` holds a
  pointer only — never keep a second copy.

## Evidence

The measured revision evidence lives in [20-wnv-europe](20-wnv-europe.md);
the chronology of its discovery is in [60-log](60-log.md).
