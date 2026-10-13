# Data directory

Everything committed here is **real, public, published data**. No synthetic
material lives in this directory — synthetic prototypes sit in
`papers/paper-2-transferability/sandbox/` and are never quoted as findings.

## Tiers

| Tier | Contents | Versioned in git? |
|---|---|---|
| `raw/` | Immutable inputs exactly as retrieved (HTML snapshots, downloads). Never edited by hand. | **Yes** — small, irreplaceable |
| `interim/` | Derived tidy tables produced by scripts (parsed vintages, per-source tables). | No — regenerable |
| `processed/` | The harmonised analysis panel. Released with a DOI on Zenodo. | No — released separately |

Large re-downloadable inputs (ERA5-Land, CORINE rasters) are fetched by scripts
and kept out of git; see `.gitignore`.

## `raw/ecdc_weekly/` — archived ECDC weekly report vintages

Dated snapshots ("vintages") of the European Centre for Disease Prevention and
Control's weekly West Nile virus report. Each vintage lists, for every affected
small administrative region (NUTS3/GAUL code), the cumulative probable and
confirmed human cases reported so far that season. Comparing successive
vintages measures how much the official picture is revised upward after the
fact — the core evidence for Paper 3 (nowcasting), and the source of the
"as reported at the time" labels used by Paper 2 (transferability).

| File | What it is | As-of date |
|---|---|---|
| `vintage_2025-08-07.html` | Archived copy of the ECDC weekly report application, retrieved via the Internet Archive Wayback Machine (decompressed from the Wayback gzip capture — same bytes the browser received) | 7 August 2025 |
| `vintage_2025-09-27.html` | Archived copy, same source, stored as retrieved | 27 September 2025 |

**Provenance.** The `.html` files are Wayback Machine captures of ECDC's public
weekly report application (`wnv-weekly.ecdc.europa.eu`); the 7 August capture
arrived gzip-compressed from the archive and is stored decompressed. The
underlying data are ECDC surveillance figures, published openly; attribution to
ECDC is required under their reuse policy. Capture timestamps can be recovered
from the Internet Archive by searching the source URL.

**What the comparison shows** (measured 30 September 2026, reproduced by
`tests/test_vintages.py`):

- 26 regions reporting on 7 August 2025; 128 by 27 September 2025.
- 23 of the 26 shared regions were revised upward.
- Examples: Napoli 4 → 72 confirmed cases; Caserta 12 → 39; Milano 0/1 → 23;
  Larisa 5 → 42; Latina 43 → 207.

## Regenerating derived tables

```bash
make extract        # data/raw/ecdc_weekly/*.html -> data/interim/vintages_long.csv
```

The parser lives in `src/wnv/vintages.py` and is standard-library only.

## Planned harvesting (Paper 1, Phase 0–2)

Two routes, both open, no data request required:

1. **ECDC Atlas REST API (primary, 2015–2020).** Official NUTS3 × week export of
   human cases plus bird and equid outbreak counts
   (`atlas.ecdc.europa.eu/public/AtlasService/rest`). Pulled by an extractor
   script, paced to respect the service.
2. **Weekly report app (2021–2026).** Archived every week of the transmission
   season while the season runs, plus web-archive snapshots for past weeks; the
   monthly app (`wnv-monthly.ecdc.europa.eu`) adds the animal context.

Output conventions: `raw/ecdc_weekly/vintage_<as-of-date>.html` for app captures,
`raw/ecdc_atlas/<dataset>_<retrieved>.csv` for API exports, both parsed into
`interim/`.

## Rules for this directory

1. **Never edit raw files by hand.** New harvests are new dated files.
2. **Every file must be traceable** to a source URL and retrieval date.
3. **Keep generated data out**: write to `interim/` or `processed/`, never `raw/`.
4. **Synthetic data never goes here.**
