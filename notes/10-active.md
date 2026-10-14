# Active — Paper 1 kickoff (as of 2026-10-13)

Current workstream state. **This is the single canonical list of next actions**; other documents point here rather than repeating it. Update or replace when the phase moves on.

## Where we are

- **Repository organised for execution** (2026-10-12): data tiers
  (`raw/` versioned, `interim/` and `processed/` regenerable), `src/wnv/` package,
  `scripts/`, `tests/`, `docs/architecture.md`, memory collection `west-nile`.
- **Working code**: `src/wnv/vintages.py` parses the archived ECDC weekly
  snapshots; `make test` passes 8/8 (including the revision reproduction);
  `make extract` rebuilds `data/interim/vintages_long.csv`.
- **Archive current to 13 October 2026** (2026-10-13): `scripts/harvest_ecdc_vintages.py`
  holds the live capture and the Wayback backfill (which found no further weeks);
  the parser handles every page layout since 2024, including empty early-season
  weeks. Capture is **on demand, not scheduled** (decision 2026-10-13) — off-season
  captures repeat a frozen table, so only in-season weeks add information. The live
  fetch needed a `certifi` CA bundle: macOS's bundle predates ECDC's 2025
  intermediate ([21-ecdc-access](21-ecdc-access.md)). Inventory: `data/README.md`.
- **Plans**: complete for all three papers; numbering settled 2026-10-09
  (Paper 1 panel, Paper 2 transferability, Paper 3 nowcasting).
- **Real data secured without a request** (2026-10-12): the ECDC Atlas REST API
  exports NUTS3 × week CSV; the weekly app covers 2021–2026; the public Farooq &
  Semenza panel (2007–2024) is usable immediately. The data request is dropped.
  The official archive is now **harvested**: 117 snapshots (2016-W41 → 2020-W49),
  863,130 rows, cumulative-within-season counts plus a categorical memory that
  reaches back to 2011 ([21-ecdc-access](21-ecdc-access.md)).
- **All three accounts live and verified** (2026-10-13): Zenodo (HTTP 200), CDS
  (ERA5-Land licence accepted; test download succeeded), Earth Engine (project
  `westnile`, registered; Global Surface Water zonal statistics return).
- **The Italy × 2024 slice is built** (2026-10-13): 107 NUTS3 regions joined to
  population and age structure, water, land cover and terrain, climate (season
  **and** ISO week) and vegetation, with **zero unmatched keys**; 38 regions
  (36 %) were affected in 2024. Columns, validation and the first-look signal:
  [42-methods-panel](42-methods-panel.md).
- **Scope approved** (2026-10-12): `papers/paper-1-data-panel/SCOPE.md` signed
  by the programme lead; supervisor's counter-signature pending and not blocking.
  The five decisions plus the modelling target and forecast-date rule are frozen.

## Next actions, in order

1. **Collect the supervisor's counter-signature** on `SCOPE.md` (approved by the programme lead 2026-10-12; does not block the build).
2. **Write the feasibility note** (1–2 pages) — the programme email's opening request: coverage by source and year, the 2011–2014 gap, what ECDC discards, the reporting-date structure, licensing, and the closest published studies. The answers already exist in `SCOPE.md`, the wiki and the log; this compiles them.
3. **Repeat the slice on a second country.** This is the real test that the joins are not an Italy-only accident: it exercises non-Italian codes and the boundary revisions [23-other-datasets](23-other-datasets.md) documents.
4. **Close the 2021–2023 hole — the biggest data gap left, and it sits inside the delivery window.** No source captured yet, for outcomes or counts: the Atlas ends in 2020, the app captures begin in 2024, and our own harvest found no earlier app archives. The route exists and is known: ECDC's regional tables (annual epidemiological reports plus the surveillance dashboard's downloads), the same source the published Farooq panel used for 2021–2024 ([23-other-datasets](23-other-datasets.md)). Counts for 2024 are absent from every source we hold, but the annual tables may carry them at region level — part of the same fetch. The binary outcome for 2024 is unaffected either way.
5. **Settle the three water questions** the column check raised (`make check-slice`; report: `data/interim/italy_2024_schema_check.md`) before the v1 column set freezes: the direct temporary-vs-permanent fractions, terrain/distance wetness, and whether the GSW-only substitution stands.
6. **Hand the collaborator the public panel**, after the feature-constructibility pass: drop `surveillance_intensity`, keep only constructible features, map the water placeholders to the real columns.
7. **Resolve the open decisions** — dataset publication status; animal/vector follow-on; collaborator outreach; journals; roles.

## Open decisions

| Decision | Owner | Status |
|---|---|---|
| Supervisor's counter-signature on the scope | Supervisor | Programme lead approved 2026-10-12; counter-signature pending |
| Dataset publication status (own descriptor vs supporting artifact) | Programme lead + supervisor | **Recommended: own descriptor** — fastest, lowest-risk win; makes the other papers' data credible and citable; costs no modelling time, since the forecasting work starts on the public panel. Pending sign-off |
| Animal/vector follow-on scope | Supervisor | Pending |
| Collaborator outreach (epidemiological, veterinary, entomological) | Zoi | Pending |
| Journal targets per paper | Supervisor | Pending |
| Roles and authorship order | Supervisor | Pending |

## Watch items

- CLMS "Water Bodies" (2021/2024) expected on CDSE around Q4 2026 — upgrades the year-specific water features from climatology to observations.
- Competitor watch lives in [05-standing-decisions](05-standing-decisions.md).
