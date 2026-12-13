# West Nile virus programme — standing decisions

<!-- prose-ok: standing decision preamble -->
Crisp, scoped rules. Each rule carries the date it was settled. Project files
(`MASTER-PLAN.md`, per-paper `PLAN.md`) remain the authoritative plans.

## Programme structure

- **One manuscript, settled 2026-11-19** (superseding the three-paper structure
  of 2026-10-09). The manager asked for a single submission-ready paper carrying
  the data panel, the hurdle regression, the XGBoost comparator and the transfer
  test, with 80–90 citations and a named journal. Plan and file boundary:
  `papers/paper-1-data-panel/` and `.plan-pipeline/20261119-090108-plan-all-these-thoroughly-first/plan.md`.
- The nowcasting system stays out of this manuscript: it needs the 2027 season to
  be evaluated prospectively (confirmed 2026-11-19).
- Target journal: *Epidemics*, confirmed 2026-11-19; the note comparing it with
  *Eurosurveillance* and *Scientific Data* is `JOURNAL.md`.
- The dataset keeps its own citable release (Zenodo DOI) but no longer waits for
  a separate descriptor paper. `PAPER-1.md` is kept and marked superseded, so a
  standalone descriptor remains one cut away if the merged paper is rejected for
  scope.
- Co-authorship is deliberately open: the title page ships with a placeholder
  block and the order is settled before submission (2026-11-19).
- Content, targets and status: [30-papers](30-papers.md). Live open decisions:
  [10-active](10-active.md).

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
- **Bird data stays out of the v1 panel (user decision 2026-11-03).** Bird
  outbreak counts cover 2016–2020 only; EuroBirdPortal and eBird carry observer
  effort; neither is a clean NUTS3 × year migration count. A v2 pilot may test
  5–10 competent host species from EuroBirdPortal, with all-species richness as
  an effort control; Movebank is for routes, not regional counts. No bird column
  will enter `panel_2016_2026.csv`. This is a scope choice, not a claim that bird
  data is unavailable. Options: [23-other-datasets](23-other-datasets.md).
- One hard gate: the **Italy × 2024 vertical slice** must join all sources
  cleanly before scaling to all countries.

## Model specification, settled 2026-11-20

- **Part B carries seven features and no summer temperature.** Summer mean
  temperature correlates with spring temperature at 0.861 on the training rows,
  above the 0.85 screen the presence part already applies, and Part B is fitted
  on 418 positives. The earlier season is kept; the concurrent one is dropped.
  `src/wnv/models/features.py` holds the list, and the fit is alpha 0.838.
- **The population offset stays fixed, and the free variant is reported beside
  it.** Freeing it estimates the elasticity at 0.357 rather than 1.0, so the
  offset is not supported, but no interval is stored and the variant's predicted
  level is not stored, so the paper reports the coefficient and the fit change
  and claims nothing more.
- **Recalibration is rejected.** The level bias is reported rather than
  corrected, because a scale fitted on the predicted years learns from them.
  Oracle rescale figures (1.4738, deviance 3.4152) exist to bound a perfect fix,
  not to be applied.
- **A zero in the panel is an inference, never a retrieved count.** All 6,807
  `observed_zero` rows have a null `cases_total` and `affected = 0`. The paper
  says so wherever a zero is used.
- **Two calibration slopes are reported.** One on the count scale and one on
  the presence scale, because they point in opposite directions and a reader who
  took the first for the second would invert the conclusion.
- **The frozen metrics fixture moves only through
  `scripts/freeze_metrics.py`,** which records the reason and the value diff in
  `tests/fixtures/hurdle_metrics_CHANGELOG.md`. Editing it by hand is not the
  route.
- **Every number in the paper traces to a generated artefact** (inferred
  from the review round, 2026-11-20). The chain is
  `build_derived_numbers.py` and `build_review_derived.py` into
  `derived_numbers.csv`, then the tables, appendices, reference list and
  assembled manuscript. `tests/test_numbers.py` fails on a quoted value that no
  generated file stores, which is what caught ten unsourced figures in the
  review round. Report and dispositions:
  `papers/paper-1-data-panel/review-report.md`.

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
