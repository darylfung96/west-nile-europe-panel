# 23 — Other datasets (published panels, animals, vectors)

## Published panels we can use or check against

**Farooq & Semenza panel** — NUTS3 × year, **2007–2024**, 1,084 regions in 21
countries, with `wnf_sum` case counts, outbreak flags and climate covariates, a
codebook, and ECDC verification spreadsheets. Public on GitHub
(`Ziaf021/WNV_SpatialDiffusion_Climate_Europe`, file
`data/WNV_SurvivalDataset_withBalkans.csv`, ~4.5 MB). It is the **immediate
real-data substrate for Paper 2** while Paper 1's panel is built.
Caveats: licence unstated (use with citation, do not redistribute);
annual only; its author's "v2-revision" is in the pipeline (competitor watch:
[50-sources](50-sources.md)).

**Fania et al. 2025** (*Scientific Data*) — standardised incidence ratios for
human WNV in **Italy, 2012–2024**, NUTS-3. Proof that the data-descriptor genre
publishes in this field, and an Italy-level cross-check.

## Animal outbreaks (One-Health)

- **ECDC Atlas API** — `BIRDS.CUMULATIVE.COUNT` and `EQUIDAE.CUMULATIVE.COUNT`
  measures, 2015–2020, same NUTS3 × week structure as the human counts (see
  [21-ecdc-access](21-ecdc-access.md)).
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
| Real features **now**, annual | Farooq & Semenza panel |
| Official human + animal counts 2015–2020 | ECDC Atlas API |
| Human counts **2025–2026** | Weekly app captures (confirmed + probable; `total_cases` from 2026) |
| Human counts 2021–2024 | Farooq & Semenza panel, **annual only** — the app captures start in 2024 and the 2024 vintages carry no counts at all |
| Pre-2015 human counts | Farooq & Semenza panel (annual); Italy-level: Fania 2025 |
| Animals 2021+ | Monthly app, WAHIS, EFSA/ECDC reports |
| Vectors | VectorNet via GBIF |
