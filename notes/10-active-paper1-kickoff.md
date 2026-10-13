# Active — Paper 1 kickoff (as of 2026-10-12)

Current workstream state. Supersedes nothing; update or replace when the phase moves on.

## Where we are

- **Repository organised for execution** (2026-10-12): data tiers
  (`raw/` versioned, `interim/` and `processed/` regenerable), `src/wnv/` package,
  `scripts/`, `tests/`, `docs/architecture.md`, memory collection `west-nile`.
- **Working code**: `src/wnv/vintages.py` parses the archived ECDC weekly
  snapshots; `make test` passes 5/5 (including the Napoli 4 → 72 reproduction);
  `make extract` writes `data/interim/vintages_long.csv` (2 vintages, 154 rows).
- **Data on disk**: two 2025 vintages in `data/raw/ecdc_weekly/` (7 Aug, 27 Sep);
  the 7 Aug file was recovered from a gzip Wayback capture.
- **Plans**: complete for all three papers; numbering settled 2026-10-09
  (Paper 1 panel, Paper 2 transferability, Paper 3 nowcasting).
- **Real data secured without a request** (2026-10-12): the ECDC Atlas REST API
  exports NUTS3 × week CSV (human cases + bird/equid counts, 2015–2020); the
  weekly app covers 2021–2026; the public Farooq & Semenza panel (2007–2024)
  is usable immediately. The data request is dropped.
- **Prototype consolidated** (2026-10-12): canonical copy at
  `papers/paper-2-transferability/sandbox/`; `docs/prototype/WNV_codes/` is a
  pointer only (a stale duplicate was removed).

## Next actions, in order

1. **Freeze scope** — sign off `papers/paper-1-data-panel/SCOPE.md` (updated 2026-10-12 with the modelling target, forecast-date rule and source reality).
2. **Accounts + skeleton** — Copernicus CDS, Earth Engine, Zenodo; `config/sources.yml`.
3. **Build the Atlas API extractor** (2015–2020 human + animal) and keep the weekly capture running for 2021+ — the only time-critical item.
4. **Give the collaborator the public panel** for an immediate real-data run.
5. **Italy × 2024 vertical slice** — the dataset gate.
6. **Resolve open decisions**: dataset publication status; animal/vector follow-on; collaborators.

## Open decisions

| Decision | Owner | Status |
|---|---|---|
| Scope freeze (five decisions) | Programme lead | Pending |
| Dataset publication status (own descriptor vs supporting artifact) | Programme lead + supervisor | Pending |
| Animal/vector follow-on scope | Supervisor | Pending |
| Collaborator outreach (epidemiological, veterinary, entomological) | Zoi | Pending |
| Journal targets per paper | Supervisor | Pending |
| Roles and authorship order | Supervisor | Pending |

## Watch items

- EYWA / NOA (Greece) and the Farooq & Semenza "v2-revision" are the nearest competitors; preprint early once results exist.
- CLMS "Water Bodies" (2021/2024) expected on CDSE around Q4 2026 — upgrades the year-specific water features from climatology to observations.
