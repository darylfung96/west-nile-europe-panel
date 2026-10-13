# Active — Paper 1 kickoff (as of 2026-10-12)

Current workstream state. **This is the single canonical list of next actions**; other documents point here rather than repeating it. Update or replace when the phase moves on.

## Where we are

- **Repository organised for execution** (2026-10-12): data tiers
  (`raw/` versioned, `interim/` and `processed/` regenerable), `src/wnv/` package,
  `scripts/`, `tests/`, `docs/architecture.md`, memory collection `west-nile`.
- **Working code**: `src/wnv/vintages.py` parses the archived ECDC weekly
  snapshots; `make test` passes 8/8 (including the revision reproduction);
  `make extract` writes `data/interim/vintages_long.csv` (30 vintages, 3,102 rows).
- **Weekly capture built, archive pulled** (2026-10-13):
  `scripts/harvest_ecdc_vintages.py` captures the live report and recovers
  archived ones; **30 vintages** now cover the 2024, 2025 and 2026 seasons in
  `data/raw/ecdc_weekly/`, all parsed by `make extract`. The parser handles every
  page layout seen since 2024 — including empty early-season weeks.
- **Plans**: complete for all three papers; numbering settled 2026-10-09
  (Paper 1 panel, Paper 2 transferability, Paper 3 nowcasting).
- **Real data secured without a request** (2026-10-12): the ECDC Atlas REST API
  exports NUTS3 × week CSV (human cases + bird/equid counts, 2015–2020); the
  weekly app covers 2021–2026; the public Farooq & Semenza panel (2007–2024)
  is usable immediately. The data request is dropped.
- **All three accounts live and verified** (2026-10-13): Zenodo (HTTP 200), CDS
  (ERA5-Land licence accepted; test download succeeded), Earth Engine (project
  `westnile`, registered; Global Surface Water zonal statistics return).
- **Italy × 2024 vertical slice built** (2026-10-13): 107 NUTS3 regions joined to
  population, water and outcome with **zero unmatched keys**; 38 regions (36 %)
  affected in 2024. Method, validation and constraints:
  [42-methods-panel](42-methods-panel.md). The climate layer is the one source
  still outside the gate.
- **Scope approved** (2026-10-12): `papers/paper-1-data-panel/SCOPE.md` signed
  by the programme lead; supervisor's counter-signature pending and not blocking.
  The five decisions plus the modelling target and forecast-date rule are frozen.

## Next actions, in order

1. **Collect the supervisor's counter-signature** on `SCOPE.md` (approved by the programme lead 2026-10-12; does not block the build).
2. **Write the feasibility note** (1–2 pages) — the programme email's opening request: coverage by source and year, the 2011–2014 gap, what ECDC discards, the reporting-date structure, licensing, and the closest published studies. The answers already exist in `SCOPE.md`, the wiki and the log; this compiles them.
3. **Add the climate layer to the slice** — ERA5-Land weekly temperature and precipitation per NUTS3, the last source outside the gate ([42-methods-panel](42-methods-panel.md)); then repeat the slice on a second country to test non-Italian code matching (GAUL-style codes, border revisions).
4. **Schedule the weekly live capture** (`make capture`; the 2026 season is still running) and **build the Atlas API extractor** (2015–2020 human + animal) — the capture is the only time-critical piece.
5. **Hand the collaborator the public panel**, after the feature-constructibility pass: drop `surveillance_intensity`, keep only constructible features, map the water placeholders to the real columns.
6. **Resolve the open decisions** — dataset publication status; animal/vector follow-on; collaborator outreach; journals; roles.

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
