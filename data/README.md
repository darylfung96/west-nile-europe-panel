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

**Coverage** (as of 13 October 2026): **30 vintages spanning three seasons**, all
parsed by `make extract`:

| Season | Vintages | Affected regions, first → last capture |
|---|---|---|
| 2024 | 9 (25 Jul – 30 Dec) | 7 → 211 |
| 2025 | 11 (5 Jul – 23 Dec) | 0 → 157 |
| 2026 | 10 (23 Jan – 12 Oct) | 1 → 208 (season ongoing) |

Each file is named by the report's as-of date (live captures use the capture
date, which is a close proxy). The 7 August 2025 capture arrived
gzip-compressed from the archive and is stored decompressed; the rest are stored
as retrieved.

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
```

The parser lives in `src/wnv/vintages.py` and is standard-library only.

## Harvesting

Two routes, both open — no data request is needed.

**Weekly report app (2021–2026, and every future season).** The capture tool is
`scripts/harvest_ecdc_vintages.py`:

```bash
python3 scripts/harvest_ecdc_vintages.py --mode live     # this week's snapshot
python3 scripts/harvest_ecdc_vintages.py --mode wayback  # recover past captures
make capture                                             # live capture + rebuild the table
```

Run the live capture **every week of the transmission season** — unarchived weeks
are lost permanently. The script never overwrites an existing vintage, skips
captures already on disk, and paces its archive requests.

**ECDC Atlas REST API (2015–2020 official).** NUTS3 × week human cases plus bird
and equid outbreak counts (`atlas.ecdc.europa.eu/public/AtlasService/rest`).
Extractor to be built (`scripts/extract_atlas.py`), exporting to
`raw/ecdc_atlas/`.

The parser (`src/wnv/vintages.py`) is layout-agnostic: it names columns from
their contents, so all three page layouts seen since 2024 map to one schema, and
an early-season week with no affected regions parses as an empty vintage rather
than an error.

## Rules for this directory

1. **Never edit raw files by hand.** New harvests are new dated files.
2. **Every file must be traceable** to a source URL and retrieval date.
3. **Keep generated data out**: write to `interim/` or `processed/`, never `raw/`.
4. **Synthetic data never goes here.**
