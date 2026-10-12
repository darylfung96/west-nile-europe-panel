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

## Next actions, in order

1. **Freeze scope** — sign off the five decisions (draft ready at `papers/paper-1-data-panel/SCOPE.md`, 2026-10-12). Blocks everything else.
2. **Accounts + skeleton** — Copernicus CDS, Earth Engine, Zenodo; `config/sources.yml`.
3. **Submit the ECDC data request** (one hour; runs in the background; could shortcut the human-case track).
4. **Build the Italy × 2024 vertical slice** end-to-end — the hard gate before scaling.
5. **Start the weekly vintage harvester** — every unharvested week of the season is lost permanently.
6. **Paper 2 bridge decision** — take the public-panel bridge (start now) or hold Paper 3 until Paper 2 submits; supervisor's call.

## Open decisions

| Decision | Owner | Status |
|---|---|---|
| Scope freeze (five decisions) | Programme lead | Pending |
| ECDC data-request authorisation | Supervisor | Pending |
| Bridge vs strict ordering | Supervisor | Pending |
| Journal targets per paper | Supervisor | Pending |
| Roles and authorship order | Supervisor | Pending |

## Watch items

- EYWA / NOA (Greece) and the Farooq & Semenza "v2-revision" are the nearest competitors; preprint early once results exist.
- CLMS "Water Bodies" (2021/2024) expected on CDSE around Q4 2026 — upgrades the year-specific water features from climatology to observations.
