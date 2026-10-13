# Architecture

How this repository is organised, and why. Read together with
[`MASTER-PLAN.md`](../MASTER-PLAN.md) (the research programme) and
[`README.md`](../README.md) (entry point).

## Repository map

```
.
├── README.md, MASTER-PLAN.md     entry point and programme plan
├── docs/                         cross-cutting documentation (this file)
├── notes/                        durable decisions (indexed by the memory system)
├── papers/                       one folder per paper
│   ├── paper-1-data-panel/       PLAN.md
│   ├── paper-2-transferability/  PLAN.md + sandbox/ (synthetic prototype)
│   └── paper-3-nowcasting/       PLAN.md + supporting documents
├── data/
│   ├── raw/                      immutable inputs (versioned; the only data committed)
│   ├── interim/                  derived tidy tables (regenerable; not versioned)
│   └── processed/                the published panel (released via Zenodo; not versioned)
├── src/wnv/                      the Python package (importable, tested)
├── scripts/                      thin CLI entry points
├── tests/                        unittest suite (standard library)
├── config/                       (planned) source lists and scope settings
└── Makefile, pyproject.toml      entry points and packaging
```

## Data flow

```
Working today (Italy × 2024; see ../notes/42-methods-panel.md):

GISCO NUTS3 boundaries  ──> scripts/build_italy_slice.py  ──> raw/gisco  ──> interim
Eurostat population     ──> scripts/build_italy_slice.py  ──> raw/eurostat ──> interim
JRC Global Surface Water (Earth Engine) ──> scripts/build_italy_slice.py (computed zonal stats)
ECDC weekly app (2024–2026) ──> scripts/extract_vintages.py ──> raw/ecdc_weekly ──> interim

Planned for the European build:

ECDC Atlas REST API (2015–2020)  ──> scripts/extract_atlas.py     ──> raw → interim
ERA5-Land (Copernicus CDS)       ──> src/wnv/sources/era5.py      ──> raw (large; not committed)
CORINE, CLMS water               ──> src/wnv/sources/*.py         ──> raw
                                        │
                                        ▼  harmonise (NUTS crosswalk, zonal stats,
                                           weekly calendar, missingness metadata)
                                   data/processed/  ──> Zenodo release (Paper 1)
```

## Code layout rules

- `src/wnv/` holds all reusable logic. Modules are small and single-purpose:
  parsing, one source per module, harmonisation, validation.
- `scripts/` holds only entry points and argument handling; the logic lives in
  `src/wnv/` so it can be imported by notebooks and tests.
- `tests/` mirrors the module structure. The core parser and its tests are
  **standard-library only** so they run without installing anything.
- Heavy scientific dependencies (pandas, geopandas, xarray, cdsapi) are opt-in
  extras in `pyproject.toml`, not requirements for parsing or testing.

## Data principles

1. **`data/raw/` is immutable.** Files are never edited by hand; new harvests
   are added as new dated files. Corrections happen by re-running a script.
2. **Provenance is mandatory.** Every raw file traces to a source URL and a
   retrieval date, recorded in `data/README.md` and in the pipeline's
   provenance table.
3. **Generated tiers are disposable.** `interim/` and `processed/` are not
   versioned; they are rebuilt by scripts from `raw/`.
4. **Large re-downloadable inputs stay out of git** (ERA5, CORINE rasters);
   the scripts that fetch them are versioned instead.
5. **No synthetic data outside `sandbox/`.** Synthetic prototypes are labelled
   as such and never quoted as findings.

## Conventions

- One folder per paper under `papers/`; each has its own `PLAN.md`.
- Novelty claims are phrased "to our knowledge, at the time of writing" and
  backed by a date-stamped literature search record.
- Memory: durable decisions live in `notes/`, indexed by the local qmd memory
  system as the `west-nile` collection. See `notes/00-index.md`.

## Planned additions

| When | What |
|---|---|
| Paper 1, Phase 0 | `scripts/extract_atlas.py` (official API, 2015–2020 human + animal); `scripts/harvest_ecdc_vintages.py` (weekly app capture, 2021+, on demand); `config/sources.yml` |
| Paper 1, Phase 1–2 | `src/wnv/sources/{era5,corine,clms_water,eurostat}.py`; `src/wnv/harmonize/{nuts,zonal,calendar}.py` |
| Paper 1, Phase 4 | `src/wnv/validate/` cross-checks against ECDC reports and the Farooq & Semenza panel |
| Paper 2 | `src/wnv/models/` transferability experiments (adapted from `papers/paper-2-transferability/sandbox/`) |
| Paper 3 | `src/wnv/nowcast/` delay estimation and rolling-origin backtest |
