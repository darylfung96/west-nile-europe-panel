# 23 — Other datasets (published panels, animals, vectors)

## Published panels we can use or check against

**Farooq & Semenza panel** — **a survival dataset, not a case panel.**
Retrieved 2026-10-13 (release `v2-revision`, MIT licence, manuscript under review
at *The Lancet Regional Health – Europe*, Sept 2026) into
`data/raw/farooq_semenza/` with its codebook, README and provenance file.

The unit is region-year **at risk**: a region contributes one row per year *until
its first invasion*, then stops. So it holds **323 first invasions in 1,084 NUTS3
regions (NUTS 2021) across 21 countries, 2007–2024**, with diffusion metrics
(distance to the nearest invaded region, distance-decayed invasion pressure,
source-region intensity) and ISIMIP3a climate covariates — and it does **not**
hold a case series: `wnf_sum` is nonzero only in the invasion year, and `cases` is
the count in the *source* region, not the region's own. Reading it as a case panel
sums 18 years of Europe to 1,238 cases and is simply wrong.

Its **provenance file is the valuable part**: 81 region-years the authors added
because the ECDC NUTS3 extract lacked them — Croatia 28, Turkey 16, Hungary 15,
France 7, Italy 6 — each with the ECDC source and, where relevant, the older NUTS
code the region carried (`HU102 in NUTS 2013`). It is a map of where ECDC's own
region-level record breaks.

What we can use it for: first-invasion years as a **modelling** feature (not a
panel column — `SCOPE.md` keeps history features out), an independent climate
cross-check, and verification of our own outcome. Verification of the file itself:
`scripts/verify_farooq_panel.py` → `data/interim/farooq_verification.md`, 26
checks, 0 failures. It does **not** fill the 2021–2024 case-count gap.

**Fania et al. 2025** (*Scientific Data*) — standardised incidence ratios for
human WNV in **Italy, 2012–2024**, NUTS-3. Proof that the data-descriptor genre
publishes in this field, and an Italy-level cross-check.

## Animal outbreaks (One-Health)

- **ECDC Atlas API** — bird and equid outbreak counts, 2015–2020, same NUTS3 × week
  structure as the human counts; the measure names are in
  [21-ecdc-access](21-ecdc-access.md).
- **Monthly report app** — 2021 onward, with animal context.
- **WOAH WAHIS** — global animal outbreak events (equids, birds).
- **EFSA–ECDC joint monthly reports** — narrative + tables; the source of the
  ADIS animal picture.

These make the programme's "how much extra warning do animal observations give?"
follow-on feasible (deferred to v2 by scope decision).

## Vectors (mosquito occurrence)

**VectorNet** — validated mosquito occurrence records for Europe, published
through **GBIF** (Darwin Core Archive) and mapped by ECDC's disease-vectors
portal. Presence records only, with coordinate uncertainty to handle; assign to
NUTS3 by point-in-polygon. Deferred to v2, but it is the natural vector-side
layer for the One-Health extension.

## How these fit

| Need | Dataset |
|---|---|
| Real first-invasion history, 2006–2024 | Farooq & Semenza panel (`first_year` per region) |
| Official human + animal counts 2016 (from W41) – 2020 | ECDC Atlas API (its 2015 datasets are empty shells) |
| Human counts **2025–2026** | Weekly app captures (confirmed + probable; `total_cases` from 2026) |
| Human outcomes **and** counts 2021–2023 | **no source captured yet**, inside the delivery window — the Atlas ends 2020 and the app captures start 2024. Route: ECDC's regional tables (annual reports + dashboard downloads), the same source the published Farooq panel used for 2021–2024 ([21](21-ecdc-access.md)) |
| Human counts 2024 | absent from every source we hold — the captures carry no numeric columns, and the annual tables may yet supply region-level numbers (same fetch as 2021–2023) |
| Pre-2015 invasion years | Farooq & Semenza panel (first-invasion year per region, 2006–2024); Italy-level counts: Fania 2025 |
| Animals 2021+ | Monthly app, WAHIS, EFSA/ECDC reports |
| Vectors | VectorNet via GBIF |
