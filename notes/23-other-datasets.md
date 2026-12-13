# 23 — Other datasets (published panels, animals, vectors)

## Published panels we can use or check against

**Farooq & Semenza panel** — **a survival dataset, not a case panel.**
Retrieved 2026-10-13 (release `v2-revision`, MIT licence, manuscript under review
at *The Lancet Regional Health – Europe*, Sept 2026) into
`data/raw/farooq_semenza/` with its codebook, README and provenance file.

<!-- prose-ok: dataset summary -->
The unit is region-year **at risk**: a region contributes one row per year *until
its first invasion*, then stops. So it holds **323 first invasions in 1,084 NUTS3
regions (NUTS 2021) across 21 countries, 2007–2024**, with diffusion metrics
(distance to the nearest invaded region, distance-decayed invasion pressure,
source-region intensity) and ISIMIP3a climate covariates — and it does **not**
hold a case series: `wnf_sum` is nonzero only in the invasion year, and `cases` is
the count in the *source* region, not the region's own. Reading it as a case panel
sums 18 years of Europe to 1,238 cases and is simply wrong.

<!-- prose-ok: dataset summary -->
Its **provenance file is the valuable part**: 81 region-years the authors added
because the ECDC NUTS3 extract lacked them — Croatia 28, Turkey 16, Hungary 15,
France 7, Italy 6 — each with the ECDC source and, where relevant, the older NUTS
code the region carried (`HU102 in NUTS 2013`). It is a map of where ECDC's own
region-level record breaks.

<!-- prose-ok: dataset summary -->
What we can use it for: first-invasion years as a **modelling** feature (not a
panel column — `SCOPE.md` keeps history features out), an independent climate
cross-check, and verification of our own outcome. Verification of the file itself:
`scripts/verify_farooq_panel.py` → `data/interim/farooq_verification.md`, 26
checks, 0 failures. It does **not** fill the 2021–2024 case-count gap.

**Fania et al. 2025** (*Scientific Data*) — standardised incidence ratios for
human WNV in **Italy, 2012–2024**, NUTS-3. Proof that the data-descriptor genre
publishes in this field, and an Italy-level cross-check.

## Animal outbreaks (One-Health)

- **ECDC Atlas API** — bird and equid outbreak counts, 2016–2020, same NUTS3 × week
  structure as the human counts; the measure names are in
  [21-ecdc-access](21-ecdc-access.md).
- **Monthly report app** — 2021 onward, with animal context.
- **WOAH WAHIS** — global animal outbreak events (equids, birds).
- **EFSA–ECDC joint monthly reports** — narrative + tables; the source of the
  ADIS animal picture.

These make the programme's "how much extra warning do animal observations give?"
follow-on feasible (deferred to v2 by scope decision).

## Bird data options (deferred, 2026-11-03)

Bird data is **not** in the v1 panel. These are v2 One-Health options; none is
a direct NUTS3 × year count of migrating birds.

| Source | What it provides | Main limit | Role |
|---|---|---|---|
| **ECDC Atlas bird outbreaks** | NUTS3 × week bird outbreak counts, 2016–2020 | Not migration; short window | 2016–2020 sensitivity only |
| **EuroBirdPortal** | Weekly bird occurrence from national schemes | Observer effort; uneven country coverage | Best Europe-wide migration proxy |
| **eBird / GBIF** | Raw bird observations | Opportunistic; effort bias | Fallback or species-level check |
| **Movebank** | Tracked individual birds | Not regionally representative | Migration routes and timing |
| **BirdLife / EBBA2** | Breeding distribution atlas | Static; not migration | Context only |
| **EURING** | Ringing and recovery records | Sparse; species-specific | Migration paths |

<!-- prose-ok: bird data option -->
A region with 100 birdwatchers files more records than one with 5. If cases are
also reported more near cities, the bird series and the case series move
together without birds driving either. An all-species index absorbs that effort;
it does not measure competent hosts. A v2 pilot starts with 5–10 competent host
species, aggregates to NUTS3-week, and corrects for effort.

Scope decision: [05-standing-decisions](05-standing-decisions.md).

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
| Human outcomes **and** counts 2021–2023 | **held** — ECDC's annual tables, parsed into 302 region-season rows (NUTS3, plus GAUL1 for Serbia and one Cypriot country row); `make annual` rebuilds them ([21](21-ecdc-access.md)); verified 2026-10-25 |
| Human outcomes **and** counts 2015 | **area-level only** — ECDC's 2015 table lists areas and prefectures, not NUTS3, and has unassignable cases; not ingested |
| Human outcomes **and** counts 2011–2014 | **area-level only** — ECDC's historical tables exist but are not NUTS3-coded; no NUTS3 dataset |
| Human counts 2024 | absent from every source we hold — the captures carry no numeric columns, and no region-level 2024 table was found |
| Pre-2015 invasion years | Farooq & Semenza panel (first-invasion year per region, 2006–2024); Italy-level counts: Fania 2025 |
| Animals 2021+ | Monthly app, WAHIS, EFSA/ECDC reports |
| Vectors | VectorNet via GBIF |
