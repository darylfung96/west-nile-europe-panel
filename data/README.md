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

**Coverage** (as of 13 October 2026): **31 captures across three seasons**
(9 in 2024, 10 in 2025, 12 in 2026), all parsed by
`make extract`. They hold **25 distinct snapshots**: the report app is frozen
outside the transmission season, so off-season captures repeat the last table byte
for byte (`2025-12-23` = `2026-01-23` = `2026-03-03` = `2026-03-11`, and
`2024-12-25` = `2024-12-30`, `2025-10-04` = `2025-10-06`, `2026-10-12` =
`2026-10-13`). Only in-season captures carry new information.

| Season | Captures | Affected regions, first → last in-season capture |
|---|---|---|
| 2024 | 9 (25 Jul – 30 Dec) | 7 → 211 |
| 2025 | 10 (13 Jan – 23 Dec) | 0 → 157 |
| 2026 | 12 (23 Jan – 13 Oct) | 1 → 208 (season ongoing) |

`vintages_long.csv` therefore holds 30 dated tables and 3,310 rows — the
`2025-07-05` capture is the season's opening week shown as an empty table, so it
parses to zero rows rather than an error. Each file is named by the report's
as-of date (live captures use the capture date, a close proxy). The 7 August 2025
capture arrived gzip-compressed from the archive and is stored decompressed; the
rest are stored as retrieved.

**Provenance.** The `.html` files are captures of ECDC's public weekly report
application (`wnv-weekly.ecdc.europa.eu`) — live fetches for the current season,
Internet Archive captures for earlier weeks. The underlying data are ECDC
surveillance figures, published openly; attribution to ECDC is required under
their reuse policy.

**What the comparison shows** (measured 30 September 2026, reproduced by
`tests/test_vintages.py`):

- 26 regions reporting on 7 August 2025; 128 by 27 September 2025.
- 23 of the 26 shared regions were revised upward.
- Examples: Napoli 4 → 72 confirmed cases; Caserta 12 → 39; Milano 0/1 → 23;
  Larisa 5 → 42; Latina 43 → 207.

## Regenerating derived tables

```bash
make extract        # data/raw/ecdc_weekly/*.html -> data/interim/vintages_long.csv
make atlas          # data/raw/ecdc_atlas/*.csv   -> data/interim/atlas_long.csv
make annual         # data/raw/ecdc_annual/*.xlsx,*.csv -> data/interim/ecdc_annual_long.csv
make slice-year YEAR=2022  # Italy x another season, same 38-column schema
make farooq         # public panel -> data/interim/farooq_{invasions,region_history}.csv
make verify-farooq  # 26 checks on that panel -> data/interim/farooq_verification.md
```

The panel layers (`make landcover`, `make vegetation`, `make climate`) write the
per-source tables the slice joins; `make slice` assembles them.

The parsers live in `src/wnv/vintages.py` and `scripts/extract_atlas.py`, both
standard-library only.

## Harvesting

Two routes, both open — no data request is needed.

**Weekly report app (2021–2026, and every future season).** The capture tool is
`scripts/harvest_ecdc_vintages.py`:

```bash
.venv/bin/python scripts/harvest_ecdc_vintages.py --mode live   # today's snapshot
.venv/bin/python scripts/harvest_ecdc_vintages.py --mode wayback # backfill the gaps
make capture                                                     # live capture + rebuild the table
```

Capture is **on demand, not scheduled** (decision 2026-10-13): run the live
capture and then the Wayback backfill whenever the archive is to be brought up to
date. The script never overwrites an existing vintage, skips captures already on
disk, and paces its archive requests. The live fetch needs a current CA bundle —
macOS's own OpenSSL bundle lags ECDC's 2025 intermediate, so the script prefers
`certifi` ([`../notes/21-ecdc-access.md`](../notes/21-ecdc-access.md)).

**ECDC Atlas REST API (2016–2020 official).** The service
(`atlas.ecdc.europa.eu/public/AtlasService/rest`) advertises 159 WNV datasets but
only **117 carry data**: the weekly snapshots **2016-W41 → 2020-W49** plus a
`CURRENT` that still holds 2020. Each dated dataset is the picture *as of that
week* and carries that season's series behind it, so the set is ECDC's own
revision archive ([`../notes/21-ecdc-access.md`](../notes/21-ecdc-access.md)).
`make atlas` harvests both populations per dataset — 234 CSVs, 863,130 parsed
rows — with the export URLs, sha256 and row counts in `MANIFEST.md`.

The parser (`src/wnv/vintages.py`) is layout-agnostic: it names columns from
their contents, so all three page layouts seen since 2024 map to one schema, and
an early-season week with no affected regions parses as an empty vintage rather
than an error.

## Other raw inputs

| Directory | Contents | Provenance |
|---|---|---|
| `raw/gisco/` | NUTS 2021 level-3 boundaries, 1:1M (27 MB — kept out of git, re-downloadable) | `MANIFEST.md` (URL + sha256) |
| `raw/eurostat/` | Population on 1 January by NUTS3 (`demo_r_pjanaggr3`, JSON-stat) | `MANIFEST.md` |
| `raw/farooq_semenza/` | The public Farooq & Semenza diffusion panel (release `v2-revision`, MIT): 16,998 region-years, 1,084 NUTS3 regions, 323 first invasions, 2007–2024 — a **survival dataset**, rows stopping at each region's first invasion, plus its codebook, README and the 81 region-years of ECDC repairs it documents | `MANIFEST.md` (URL + sha256 + line counts for all four files) |
| `raw/ecdc_atlas/` | The 117 official weekly snapshots, each as two population exports (123 MB of CSV — kept out of git; re-fetchable with `make atlas`) | `MANIFEST.md` (one row per export: URL, sha256, size, rows) + `measures.json` (measures and populations per dataset) |
| `raw/ecdc_annual/` | ECDC's annual regional tables for 2021 (xlsx), 2022 (csv, Windows-1252) and 2023 (xlsx); 302 human-case region-season rows after parsing | `MANIFEST.md` (URL, sha256, totals, caveats) |

The first two were added by `scripts/build_italy_slice.py` for the Italy × 2024
slice ([`../notes/42-methods-panel.md`](../notes/42-methods-panel.md)).

## Rules for this directory

1. **Never edit raw files by hand.** New harvests are new dated files.
2. **Every file must be traceable** to a source URL and retrieval date.
3. **Keep generated data out**: write to `interim/` or `processed/`, never `raw/`.
4. **Synthetic data never goes here.**
