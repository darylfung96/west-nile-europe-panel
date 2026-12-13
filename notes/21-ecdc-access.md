# 21 — ECDC data access

Everything the programme knows about obtaining ECDC West Nile virus data.
Verified hands-on on **2026-10-12** unless stated otherwise.

## The open route: Atlas REST API (primary)

Base: `https://atlas.ecdc.europa.eu/public/AtlasService/rest` — no account, no
request. The Atlas web application calls exactly these endpoints.

| Endpoint | What it returns |
|---|---|
| `GetHealthTopics` | all topics; **West Nile virus infection = Id 60, Code `WNF`** |
| `GetDatasets` | all datasets; **`CURRENT.WNF.WEEKLY` = Id 138**, plus ~159 dated WNV datasets |
| `GetPopulationsForHealthTopicAndDataset?datasetId=138&healthtopicId=60` | `All seasons`, `Current season` |
| `GetIndicatorMeasuresForHealthTopicDatasetAndPopulation?datasetId=138&healthtopicId=60&measurePopulation=Current season` | the measures (see below) |
| `GetMeasuresResultsExportFile?healthTopicId=60&datasetId=138&measurePopulation=…&measureIds=…&measureTypes=I,Q&geoCodes=…&geoLevel=1&timeUnit=W&downloadTokenId=…` | **CSV export** |

**Measures available for WNV (2020-era datasets; the 2016–2017 snapshots use
different labels — see the vintage archive below):** `ALL.CONFIRMED.CUMULATIVE.COUNT`,
`ALL.COUNT`, `ALL.CUMULATIVE.COUNT`, `ALL.FIRSTCASEREPORTED`, `ALL.POPULATION`,
and — importantly — `BIRDS.CUMULATIVE.COUNT` and `EQUIDAE.CUMULATIVE.COUNT`
(the animal/One-Health data).

**Parameter quirks (learned the hard way):** `measurePopulation` takes the
**label string** (`Current season`, `All seasons`), not its index;
`measureIds` takes the numeric measure **Id** (e.g. 454983 for confirmed
cumulative); `geoLevel=1` is *Subnational unit (NUTS3/GAUL1)*, `2` is Country;
`timeUnit=W` is Week. CSV columns:
`HealthTopic, Population, Indicator, Unit, Time, RegionCode, RegionName, NumValue, TxtValue`.

**Demonstrated:** one call returned **802 rows** of confirmed human cases at
NUTS3 × week (e.g. `RO222 Buzau, 2020-W25`). The service is rate-sensitive —
transient 503s during rapid probing; the extractor must pace requests.

## The official vintage archive

`GetDatasets` advertises 159 WNV datasets, but only **117 carry data**: the
`<year>-W<week>.WNF.WEEKLY` family (**2016-W41 → 2020-W49**) plus
`CURRENT.WNF.WEEKLY` (Id 138). Each dated dataset is the picture **as of that
week** and carries the season's series back to its first reported week, so
consecutive snapshots measure the revision process — the official counterpart of
the weekly-app vintages. `CURRENT` is stale: it still holds the 2020 season.

**The other 42 are empty shells** — the 2015–2016 `*.WNF` family (2015-W26 →
2016-W40) and one yearly dataset: no measures, header-only export. Nothing to
extract, and **no 2011–2014 datasets exist**.

The schema changes with the era, so measures and populations are read per
dataset rather than assumed: the 2016 snapshots publish "Affected current and
past seasons" under `All seasons` and "Cases current season" / "Confirmed cases
current season" / "First case reported" under `Current season`, while the 2020
snapshots use the `ALL.*` codes listed above. Extractor:
[`../scripts/extract_atlas.py`](../scripts/extract_atlas.py); raw CSVs, the
per-dataset measure catalogue and the retrieval manifest live in
`data/raw/ecdc_atlas/` (234 CSVs, 123 MB, out of git — `make atlas` re-fetches).

### What the harvested archive contains (2026-10-13)

863,130 parsed rows from 234 exports, tidy in `data/interim/atlas_long.csv`:
`snapshot, snapshot_week, population, indicator, unit, time, region_code,
region_name, num_value, txt_value`.

- **Region × week grids, cumulative within a season.** "Confirmed human cases
  current season" carries one row per affected region per week from its first
  report onwards, the value being the count **as of that week**. In the final
  2020 snapshot Lodi climbs 10 → 16 and Milano 3 → 13 across 2020-W34 → W49 —
  the same revision behaviour our app vintages captured for Napoli in 2025.
- **Season totals check out.** The 2020-W49 snapshot sums to **333 human cases
  across 64 regions** (207 of them confirmed, 42 regions with equid outbreaks,
  185 outbreaks) — the low-season figure ECDC published for 2020, so the archive
  reproduces the official annual totals rather than something smaller.
- **The `All seasons` population is a categorical memory, and it reaches back to
  2011.** "Human cases in current and past seasons" marks each region against
  labels like `Cases reported in 2018`, `Cases reported during 2011–2016`. This
  is the only ECDC source we have that touches **2011–2014**, whose weekly
  datasets do not exist: the historical *presence* of cases is recoverable even
  where the counts are not.
- **There are no death measures.** The catalogue — all 117 datasets, every
  measure — carries cases, first-report dates, populations and animal outbreaks,
  but nothing on fatalities, at any era. Severity is not available from this
  source at all, which is worth knowing before someone plans an analysis around
  it.
- **Animal layers are thin and country-dependent.** Equid outbreaks appear for
  42 regions in the 2020 snapshot, bird outbreaks for one; coverage varies by
  reporting country, so they are usable as context, not as a primary outcome.

## The current era: weekly and monthly report apps

- `wnv-weekly.ecdc.europa.eu` — 2021–2026 seasons. The page embeds its dataset
  as parallel JSON column arrays; parsed by
  [`../src/wnv/vintages.py`](../src/wnv/vintages.py), tested by
  [`../tests/test_vintages.py`](../tests/test_vintages.py) (8/8, including the
  revision reproduction). Columns vary by season: the 2024 captures carry only
  country, region, place code and newly affected (no numbers), the 2025 captures
  add probable and confirmed cases, and 2026 adds a total.
- `wnv-monthly.ecdc.europa.eu` — monthly, with animal-outbreak context.
- **Capture mechanics** (verified 2026-10-13): the page is served through a
  GlobalSign intermediate issued in 2025, so `urllib` with macOS's own bundle
  (`/private/etc/ssl/cert.pem`) fails — "self-signed certificate in certificate
  chain" — while `curl` succeeds; the harvester therefore prefers `certifi`.
  Outside the transmission season the app is **frozen**: captures between
  December and March repeat the previous season's last table byte for byte, so
  only in-season captures add information. Capture is on demand, not scheduled
  (`data/README.md`).

## Secondary routes

- **Hosted ArcGIS layers** (queryable, cumulative snapshots with no time field):
  `Hosted/Humaninfectionsrepo_from2013` (249 regions),
  `Hosted/Human_cases_reported_past_season` (119),
  `Hosted/Humaninfectionsreported_current_test` (154). Useful as cross-checks.
- **Locked:** the `/WNV/` feature services expose schema but refuse queries.
- **EU Open Data Portal** record for WNV is stale (last updated 2021).
- **The weekly app is an ArcGIS dashboard**: `gis.ecdc.europa.eu/public/rest/services/
  EVD_SeasonalOuputs/EVD_WNV_maplayer_Prod/MapServer`, layer 2 (`NUTS3 affected`,
  fields `LocationCode`, `NumberOfCases`, `NumberOfConfirmedCases`,
  `NumberOfProbableCases`). It holds the **current season only** — no season or week
  field — but it answers queries directly, so a live capture can read counts from the
  service instead of scraping the rendered page (found 2026-10-14).
- **The 2021–2023 tables, now fetched (2026-10-25)**: the 2021 xlsx, 2022 csv
  and 2023 xlsx are in `data/raw/ecdc_annual/`; `make annual` parses them into
  `data/interim/ecdc_annual_long.csv` (302 region-season rows: NUTS3, GAUL1 for
  Serbia, one country-level Cypriot row). The 2015 and 2011–2014 historical
  tables are area/prefecture-level, not NUTS3, so they are not ingested; no
  region-level 2024 table was found. Verified 2026-10-25: `make test` passes
  15/15 and `make annual` rebuilds 302 rows.

## What the data can and cannot support

- **Where outcomes and counts come from.** Outcomes: the Atlas for **2016–2020**,
  the annual tables for **2021–2023**, the app captures for **2024–2026**. Counts:
  the Atlas API runs **2016-W41 → 2020** (its 2015 datasets exist but are empty
  shells), the annual tables for **2021–2023**, the app captures from **2025**
  (2024 carries no numeric columns). 2015 and 2011–2014 are area-level only;
  2024 counts are absent.
- Region-level counts are **cumulative per season**, not tabulated by week of
  illness onset — so region-level work targets season totals, and week-level
  triangles are a country-level exercise (see [40-methods-nowcasting](40-methods-nowcasting.md)).
- ECDC **discards cases** missing `Imported`, `CaseClassification` or
  `PlaceOfInfection` (NUTS3/GAUL2) from its weekly map — a completeness caveat.
- **Request policy (ECDC, 2026):** third-party access to *case-based* data is
  **suspended** (legal review, Regulation (EU) 2022/2371); *aggregate* requests
  continue to be processed (form + `data.access@ecdc.europa.eu`; required credit:
  *"Data provided by ECDC based on data reported by EU/EEA Member States."*).
  The open API makes a request unnecessary for the quantities we need.

## Harvest routes in the repo

`raw/ecdc_atlas/` (API exports) and `raw/ecdc_weekly/` (app captures) →
`interim/`. See [`../data/README.md`](../data/README.md).
