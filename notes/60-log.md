# 60 — Log

Chronological, append-only. Format: `## [YYYY-MM-DD] type | title`
(types: `ingest`, `discovery`, `decision`, `housekeeping`, `lint`).
Tail: `grep "^## \[" notes/60-log.md | tail -5`.

## [2026-09-30] discovery | ECDC weekly reports are archivable and the revision is large
The weekly report application embeds its dataset in the page. The two 2025
captures showed a large upward revision; numbers in [20-wnv-europe](20-wnv-europe.md).

## [2026-09-30] discovery | Novelty position established
Structured searches (PubMed, Europe PMC full text + preprints, GitHub, web)
date-stamped. Gaps: no European NUTS3 delay-aware nowcasting; no cross-country
transfer evaluation for WNV.

## [2026-10-09] decision | Paper numbering settled
Paper 1 = data panel, Paper 2 = transferability, Paper 3 = nowcasting
(supersedes the earlier numbering with nowcasting as Paper 2).

## [2026-10-12] discovery | ECDC Atlas REST API is open
`atlas.ecdc.europa.eu/public/AtlasService/rest` exports NUTS3 × week CSV —
human cases plus bird and equid counts, 2015–2020 — with no account or request.
Demonstrated: 802 rows in one call. The planned ECDC data request is dropped.

## [2026-10-12] discovery | ECDC stores per-week snapshot datasets
~159 WNV datasets, one per week for 2015–2020, plus `CURRENT.WNF.WEEKLY` —
an official revision-history archive for Paper 3, and a coverage gap for
2011–2014.

## [2026-10-12] decision | Scope updated for the programme email and the open route
Paper 1 SCOPE now records the modelling target (probability of ≥1 locally
acquired case), the forecast-date safety rule, and 2015–2025 delivery with the
2011–2014 gap documented.

## [2026-10-12] decision | Paper 2 starts on real data
The public Farooq & Semenza panel (2007–2024) is the immediate real-data
substrate; Paper 1's panel later upgrades the features.

## [2026-10-12] housekeeping | Repository organised and duplicate consolidated
Data tiers (`raw` versioned, `interim`/`processed` regenerable), `src/wnv/`
package with parser and passing tests, `docs/architecture.md`. The stale
prototype copy at `docs/prototype/WNV_codes/` reduced to a pointer.

## [2026-10-12] decision | Memory is qmd + LLM wiki, per project
Each project keeps an agent-maintained wiki under `notes/`, indexed by a qmd
collection (`west-nile`), with the schema in the project `AGENTS.md`. The wiki
layer was built out on this date (index, entities, concepts, sources, log).

## [2026-10-12] decision | Paper 1 scope approved by the programme lead
`papers/paper-1-data-panel/SCOPE.md` approved by the programme lead on
2026-10-12. The five decisions (geography, time, spatial unit, v1 layers,
licence/outputs) plus the modelling target (≥1 locally acquired case) and the
forecast-date safety rule are now frozen. The supervisor's counter-signature
remains pending and does not block the build. Any in-scope additions go to the
v2 wishlist rather than into v1.

## [2026-10-13] ingest | 30 ECDC weekly vintages archived (2024–2026)
Harvested every reachable capture of the weekly report app: 9 vintages for 2024,
11 for 2025, 10 for 2026, plus the live capture of 12 October 2026 — 30 in
total, all parsed by `make extract`. Region counts grow within each season
(2024: 7→211, 2025: 0→157, 2026: 1→208 so far), which is the revision signal
Paper 3 needs. The parser is now layout-agnostic (columns named from their
contents, so all three page layouts since 2024 map to one schema) and treats an
empty early-season week as an empty vintage rather than an error. Tooling:
`scripts/harvest_ecdc_vintages.py` (`--mode live`, `--mode wayback`),
`make capture`, `make capture-archive`; 8/8 tests pass.

## [2026-10-13] discovery | All data-platform accounts live
Zenodo token verified (HTTP 200); CDS ERA5-Land licence accepted and a test
download succeeded; Earth Engine project `westnile` registered and verified with
a real zonal statistic over the Po Valley (JRC Global Surface Water: mean
seasonality 9.6 months, mean occurrence 77%). Environment is uv-managed
(Python 3.11); climate and standing-water layers are now reachable from the
project environment.

## [2026-10-13] discovery | Italy × 2024 vertical slice built — every join holds
`scripts/build_italy_slice.py` builds the first end-to-end panel slice: GISCO
NUTS3 boundaries + Eurostat population + JRC Global Surface Water zonal
statistics via Earth Engine + the 2024 ECDC outcome. 107/107 regions joined,
zero unmatched ECDC codes, 38 regions (36 %) affected; 75 s per rebuild. The
water layer recovers the known water bodies (Garda → Brescia 239 km², Po delta →
Ferrara 147 km²), 2,717 km² of summer water nationally. Two constraints surfaced:
the 2024 vintages carry no counts (binary outcome only) and JRC GSW ends December
2021 (summer water is a 2015–2021 climatology). Method: `notes/42-methods-panel.md`.

## [2026-10-13] discovery | Inter-annual water variability separates affected regions
Two EE bugs fixed in the slice builder (per-year time filtering lost
`system:time_start` after `eq()`; unsupported `bestEffort`/`maxPixels` args), and
the redundant persistence band was replaced by `summer_water_std`, the
between-year variability of summer water. That feature does work: the 38 affected
Italian regions have twice the inter-annual water variability of the 69
unaffected (median 0.0008 vs 0.0004), and the most unstable water sits in the
irrigated, riverine north (Gorizia, Venezia, Rovigo, Pavia — the rice paddies).
Consistent with the clinician's temporary-water hypothesis. One country-season is
not evidence; it sets the hypothesis for the multi-country analysis.

## [2026-10-13] housekeeping | Archive brought current; documentation de-duplicated
Live capture plus the Wayback backfill (which found no further weeks) bring the
archive to 31 captures / 25 distinct snapshots, current to today. Two properties
recorded: the report app is frozen outside the season (off-season captures repeat
the last table byte for byte, so they carry no information) and the live fetch
needed a certifi CA bundle because macOS's OpenSSL bundle predates ECDC's 2025
intermediate. Decision: capture runs on demand, not on a schedule.

Lint pass over the docs: archive inventory now lives only in `data/README.md`
(10-active, MASTER-PLAN §6 and README had each restated it); the README's
per-deliverable status column and per-paper link rows removed in favour of
pointers to MASTER-PLAN §6 and the wiki index; AGENTS.md no longer carries a test
count; docs/architecture.md now separates what runs today (Italy slice) from what
is planned. One fact, one home holds again.

## [2026-10-13] discovery | Climate layer joins the slice; Atlas schema mapped
ERA5-Land is now in the gate: the Italy slice carries spring (Apr–May) and summer
(Jun–Sep) temperature and rainfall per NUTS3, 107/107 regions, from Earth Engine's
daily aggregates of the same product while the Copernicus download clears its
queue. The signal is rainfall, not heat — affected regions had 293 vs 167 mm of
spring rain (summer 421 vs 275), temperature differs by nothing. First look only.

The Atlas REST API was mapped properly and two earlier notes corrected: only 117
of the 159 advertised WNV datasets carry data (weekly snapshots 2016-W41 →
2020-W49 plus a stale CURRENT holding 2020), each dated one being the picture as
of that week with the season's series behind it — the official revision archive.
The 2015–2016 era family and the yearly dataset are empty shells. The schema
changes by era, so the extractor reads measures and populations per dataset.

## [2026-10-13] ingest | Official Atlas archive harvested: 117 snapshots, 863,130 rows
The ECDC REST archive is on disk: both populations for all 117 usable weekly
datasets (2016-W41 → 2020-W49; the 2015–2016 family and the yearly dataset export
as empty shells). Tidy in `data/interim/atlas_long.csv`; raw CSVs (123 MB) stay
out of git with URLs, sha256 and row counts in the manifest, re-fetchable with
`make atlas`.

Verified semantics: each dated dataset carries its season's region × week series
cumulative as of that week (Lodi 10 → 16, Milano 3 → 13 through 2020-W34 → W49) —
the official counterpart of the Napoli 4 → 72 revision we captured from the app.
The 2020 snapshot sums to 333 human cases across 64 regions, matching the
published season. The `All seasons` population is a categorical memory ("Cases
reported during 2011–2016") and is the only source we hold that touches
2011–2014, where weekly datasets do not exist. Animal layers are thin and
country-dependent (2020: 42 regions with equid outbreaks, one with bird).

## [2026-10-13] ingest | Land cover and terrain in the slice (CORINE 2018 + SRTM)
The panel's land-cover group is built: CORINE 2018 fractions (agriculture,
irrigated, rice, wetland, water, urban, forest) and SRTM elevation per NUTS3, 29 s
for 107 regions, joined into the slice — 29 columns now, still zero unmatched
keys. Validation: rice lights up the Po paddy belt (Vercelli 39 %, Pavia 36 %,
Novara 34 %), inland water peaks on the lake provinces (Lecco 9.2 %, Varese
8.8 %, Como 8.4 %), urban on Monza/Milano/Napoli, elevation on Aosta (2,102 m mean,
4,658 m max) down to the Po delta at 0–1 m.

What it changes: the affected regions are the lowland agricultural plain —
agriculture 66 % vs 50 %, forest 23 % vs 33 %, mean elevation 242 m vs 485 m, and
half the lowlands affected against a quarter of the uplands. Rice is not
monotonic (the three most rice-heavy provinces were unaffected). The honest
reading is a confound, not a mechanism: terrain, land cover, rainfall and
population all point at the same plain, and one country-season cannot separate
them — which is the argument for the multi-country panel.

Trap recorded: `reduceRegions` does not prefix a single band's output with the
band name (`reduceRegion` does), so an unnamed combined reducer silently returned
an empty elevation column until output names were set explicitly.

## [2026-10-13] ingest | Panel feature groups closed: weekly climate, humidity, NDVI, elderly share
Four columns finished the season slice (34 columns, 107 regions, no blanks) and
built the weekly grain: elderly share (Eurostat Y_GE65 — median 25.2 %, and level
between affected and unaffected at 24.7 vs 25.4 %), relative humidity from the
ERA5 dewpoint (affected regions more humid in summer, 71.1 % vs 66.0 %), MODIS
NDVI (spring 0.60 vs 0.65, summer 0.65 vs 0.62), and the region × ISO-week
climate table — 5,671 rows, 53 s, from Earth Engine because the Copernicus
request is still sitting accepted in their queue hours later.

The weekly table exposed a real methodological seam, now measured rather than
hidden: ISO-week windows run about four days wider than calendar seasons, so
rebuilding the season summary from the weekly rows differs from the exact-window
summary by 0.10 °C (spring), 0.28 °C (summer) and 37 mm of summer rain. Both
grains are documented in 42.

Two traps: Eurostat's five-year age bands do not exist in this dataset (a bad age
code returns an empty selection, not an error), and the slice builder's fetch()
had the same stale-CA-bundle exposure the vintage harvester hit — now fixed with
a certifi-preferred context.

## [2026-10-13] ingest | Coordinates and wind; the synthetic-versus-panel diff answered
Two small columns closed the remaining structural gaps: region centroids
(shoelace centroid of the largest ring — island regions stand for their mainland)
and 10 m wind speed from the ERA5 u/v components. The slice is 38 columns over
107 regions, and the only blanks are `first_reported` / `region_name_ecdc` for the
69 unaffected regions, where the values do not exist by definition.

Diffing the slice against the synthetic prototype column by column closed the
question of coverage: every observational group the prototype had is now present
(temperature, rainfall, humidity, NDVI, wetland, surface water, agriculture,
urban, elevation, population, density, elderly). What is absent is absent by
decision or by source: `wnv_deaths` — the Atlas catalogue holds no death measure
at all, so severity needs another source; `surveillance_intensity`, dropped as a
reporting artefact; `climate_group` and `synthetic_environmental_score`, which
are artefacts of the generator; and the lag/anomaly/rolling-mean columns, which
are modelling features rather than panel columns. The water block is richer than
the prototype's two columns: seven GSW series plus CORINE water, wetland, rice and
irrigated fractions.

## [2026-10-13] discovery | Case counts: what exists, what does not, and the 2021–2024 hole
Answering "is there a case column" produced the counts matrix. The slice has no
`wnv_cases` and cannot for 2024: those vintages carry a region list and nothing
else, so the outcome is the binary flag plus the first-report date. Counts do
exist — the Atlas archive for 2016–2020 (region × week, cumulative, 132,759
counted rows), the app vintages for 2025 (confirmed + probable) and 2026 (plus
total), and the public Farooq & Semenza panel as `wnf_sum` for 2007–2024 at annual
grain. 2021–2023 have no source at all: the weekly app captures begin in 2024, so
the earlier belief that the app covers "2021–2026 with counts" was wrong and note
23 is corrected.

The 2025 season also demonstrates the revision process at country scale: Italian
confirmed cases climb 77 → 168 → 577 → 676 → 714 → 787 across the captures while
the region list grows 15 → 64.

## [2026-10-13] ingest | The public panel is a survival dataset, and it verifies our outcome
Downloaded the Farooq & Semenza panel (v2-revision, MIT licence) with its codebook,
README and provenance file. First reading alarmed me into thinking its case counts
were broken — 18 years of Europe summing to 1,238 cases — and the codebook resolved
it: the unit is region-year *at risk*, a region contributes rows only until its
first invasion, and `wnf_sum` is nonzero only in that invasion year (323 events).
`cases` is the source region's count, not the region's own. It is not a case panel
and cannot fill the 2021-2024 count gap; note 23 said otherwise and is corrected,
including its "licence unstated" claim, which is now MIT.

Then verified it properly, in six groups: 26 checks, 0 failures.
Script scripts/verify_farooq_panel.py, report data/interim/farooq_verification.md.
Internal consistency (rows, events, event <=> wnf_sum, start/stop arithmetic, rows
stop at invasion, completeness); every NUTS3 code valid against our own GISCO
copy; their published README statistics recomputed exactly (median 80.1 km,
150/239/287 within 75/150/300 km, 9 beyond 500 km); our independent captures
against their history (all 38 Italian regions we saw affected in 2024 are in their
invaded set, all 7 of their 2024 invasions are in ours; 67 of 85 testable
2016-2020 invasions confirmed, every residual explained by NUTS code revisions
their provenance file documents or by seasons where ECDC listed a handful of a
country's regions); invasion-year counts identical to our Atlas totals in 50 of
56 cases; and annual temperature correlating r = 0.988 with our ERA5 values.

The exercise also produced a finding about the source both datasets share: ECDC's
Atlas REST archive publishes a narrower region list than ECDC's own tables in some
seasons (Austria 2017 listed 3 of 35 regions), uses GAUL codes for the Western
Balkans, and renumbered regions in NUTS 2021 — which is precisely why the public
panel needed an 81-row repair file.

## [2026-10-13] housekeeping | Consolidation pass over the day's memory writes
Step 5 of the memory policy: every rule and fact written today was grepped across
the indexed files and reduced to one full statement in its owner, with the rest as
pointers. Merged in `10-active` (two overlapping slice bullets, a stale 34-column
count, and a climate action that still said the weekly table was waiting on CDS);
corrected a wrong licence fact in `05-standing-decisions` (the public panel is MIT,
and it is a survival dataset, not a case panel); refreshed the stale competitor row
in `50-sources`; moved the CDS queue mechanics out of `42` into their source home
`22`; and stated the CORINE nesting once instead of three times.

## [2026-10-13] discovery | Column check: the slice carries the modelling contract, three water questions open
`scripts/check_slice_schema.py` (`make check-slice`) compares the Italy slice against
every consumer that needs a column. Integrity: 19/19 — including the weekly grain
covering all 107 regions and every day of the leap year (52 full ISO weeks of 2024
plus the two-day tail correctly labelled 2025-W01, which the first version of the
check got wrong, not the data). Of the required items, 29 are satisfied: every
Paper 2 feature maps to a real column, the two prototype placeholders included.
Seven are absent by recorded decision. Ten await a decision, but they are only
three questions: CLMS Water & Wetness for direct temporary-vs-permanent water (the
slice used GSW proxies, so either the product is added or the substitution is
recorded), terrain/distance wetness (TWI, distance to permanent water), and counted
history 2021–2024 — which sharpens rather than changes the known counts gap, since
the count-based lag features cannot be built for those seasons while the binary
history can. Report: `data/interim/italy_2024_schema_check.md`.

## [2026-10-13] discovery | The weekly table promised a column it never filled
Asking "are they all filled?" found `d2m_mean` empty in all 5,671 rows of the
weekly climate table: the CDS route fills it and the season summary even falls back
to it for humidity, but the Earth Engine route — the one that built the table —
never requested the band. Fixed by returning mean dewpoint (°C) on the EE route
too, so both routes now write the same columns; rebuilt the table (verified:
dewpoint never exceeds temperature, and re-deriving relative humidity from dewpoint
and temperature reproduces the stored humidity to 0.4 points on average). Added the
general invariant to `check_slice_schema.py` — no column may be empty everywhere in
either file — so this class of defect fails the check instead of hiding. Every other
blank in `data/interim/` is legitimate: 2024 vintages carry no counts, the public
panel has no invasion year for regions never invaded, and unaffected regions have
no first-report date.

## [2026-10-13] housekeeping | Three duplicate sentences found by the new scanner
The consolidation scan, now a tool (`~/pi-memory/scan-duplicates.py`), compares
sentences across pages after stripping markdown emphasis and link lists — two
things a phrase grep misses. It found the primary-outcome sentence restated in
`30-papers` (owner: `41-methods-transfer`), the animal-count measure names restated
in `23-other-datasets` (owner: `21-ecdc-access`), and the provisional Paper 2 title
restated in `05-standing-decisions` (owner: `30-papers`). Each is now a pointer.

## [2026-10-14] housekeeping | The geodesic-area fact had two homes
The embedding-based duplicate sweep (threshold calibrated on this wiki at 0.70,
because real duplicates score 0.72-0.82 while everything else tops out near 0.47)
caught the one duplication the word-based scans could not see: the same fact about
recovering region areas from the geometry, written in `22-environment-sources.md`
and `42-methods-panel.md` with almost no shared wording. The fact now lives in 42
(the methods page); 22 points to it.

## [2026-10-14] discovery | The 2021–2023 hole is real, inside the delivery window
Writing the manager update forced the coverage table to be checked line by line, and
one row had been taken on trust. The frozen scope assumed the weekly app covered
2021–2026; it does not. The Atlas dataset list ends at 2020 (its 2015 datasets exist
but are empty shells, verified against the live list), the app is a live dashboard
showing only the current season, and the Wayback search found no earlier app
snapshots — so **2021–2023 has neither outcomes nor counts**, three seasons in the
middle of the panel's own window. The route exists and is the one the published
Farooq & Semenza panel used for exactly those years: ECDC's regional tables (annual
epidemiological reports plus the surveillance dashboard's downloads), which reach
back to 2011. Capturing them is now the leading data action. Two smaller findings:
the live app is an ArcGIS dashboard over a queryable MapServer carrying the current
season's counts, and `21`'s "counts 2015–2020" was wrong on both ends.

## [2026-10-14] housekeeping | The coverage figure corrected an overstatement I had just written
Laying the years out as a figure made a claim visible that prose had hidden: I had
marked 2015 and 2024 case counts as "does not exist in any source" when ECDC's
annual regional tables should carry both. The figure now separates three things the
old table ran together — outcomes (region × season), counts (region × season), and
week-by-week detail (region × week). With that split, the only thing genuinely
absent from every source is weekly detail before 2016, and the open question is
whether the annual downloads include weekly detail for 2021 onwards. The same
correction was folded into the feasibility note, `23` and the active list.

## [2026-10-14] ingest | The meeting page now shows the data itself
`scripts/render_status_page.py` (`make status`) generates two sections of
`papers/paper-1-data-panel/status.html` straight from the project files: a map of
Italy's 107 NUTS3 regions with the 38 affected ones shaded (hovering names the
region and its first report date), and twelve real rows from the slice, formatted
for reading. Generated rather than typed, so the page cannot drift from the data —
the same reason `make check-slice` exists.

## [2026-10-14] ingest | The meeting page carries the whole dataset, and the provenance
`make status` now embeds every row and column of the slice into
`papers/paper-1-data-panel/status.html` (107 × 38, ~110 KB of JSON), so the page is
a mirror of the dataset rather than an extract: a region menu shows all 38 values
beside their meanings, and a scrollable table lists all regions with a toggle for
all 38 columns. New section "How the data was obtained, and how it was combined"
states, in plain sentences, which organisation each layer came from and how it was
fetched, that the join key is the official region code, and which independent check
each layer had to pass before acceptance.

## [2026-10-20] housekeeping | Paper numbering left with its owner
`10-active.md` still records that all three plans are complete, but points at
`05-standing-decisions.md` for the numbering rather than restating the paper map
(verified 2026-10-20).

## [2026-10-24] housekeeping | Meeting page: source links, and the un-fetched route said plainly
The "How the data was obtained" table in `status.html` gained a Link column with
the nine endpoints and catalogues the layers actually came from (weekly app and
Atlas; four Earth Engine catalogues; CORINE and Eurostat; GISCO). A note beside it
answers what the coverage figure only implied: the striped cells are unfetched,
not unavailable — the API ends in 2020 and the captures start in 2024, so
2015 and 2021–2023 need ECDC's annual regional tables, while the 2024 counts
were missed because that season's captures carried no numeric columns. 2011–2014
has no official regional dataset at all (only the Atlas's grouped memory and the
panel's invasion years), so those cells are grey. The figure caption now lists
each unfetched block and links to the note, the weekly 2021–2023 cells say no
weekly source, and 2024 is question-marked because captures exist but weekly
detail is unconfirmed. The dataset section's headings now follow
the download rather than the theme: GISCO, Eurostat, JRC Global Surface Water,
CORINE, SRTM, ERA5-Land, MODIS and ECDC, each heading linking to its source, so
all 38 columns can be traced.
Verified 2026-10-24: all nine links resolve, the page renders with the new column,
the eight dataset headings link to their downloads, the 2011–2014 cells are grey,
the weekly 2021–2023 cells carry the no-source dash, 2024 is question-marked, and
the coverage caption matches the grid.

## [2026-10-25] housekeeping | Coverage labels: season vs week, and built years
The coverage figure now states its grain: "Human cases — outcome (one per season)",
"Human cases — counts (season total)" and "Human cases — weekly detail (region × week)",
and the note under it says the first two are one value per region per season while the
third is region by week. The environment rows stopped claiming every year was in hand:
climate, population and vegetation are green only for 2024, the year actually built, and
striped elsewhere because the sources cover any year; water and land cover stay green as
static inputs. Human-case wording now says "human" where it was ambiguous: the map heading
and hover text, the region filter, the source table and the `affected` and `first_reported`
meanings. Verified 2026-10-25: the grid renders the 2024-only environment builds and the
three grain labels, and the map filter and captions say human case.

## [2026-10-25] ingest | Meeting page: 2021–2023 moved to green
ECDC's 2021–2023 annual regional tables are downloaded and parsed (`make annual`);
the source, totals and boundary limits are in [21-ecdc-access](21-ecdc-access.md).
The page's 2021–2023 human-case cells now show held data.
Verified 2026-10-25: `make test` passes 15/15 and the page renders the new cells.

## [2026-10-26] ingest | Italy 2022 slice matches the 2024 38-column schema
Ran `make slice-year YEAR=2022`: 107 rows × 38 columns, 41 affected regions
(38%), population 59,030,133, climate and NDVI for 2022 from Earth Engine, and
the static water/land-cover layers reused. The header is identical to the 2024
slice and all 19 static columns match exactly; labels come from the 2022 annual
table, which also carries counts. Verified 2026-10-26: `make test` passes 19/19,
including the slice regression tests.

## [2026-10-30] ingest | Europe-wide label inventory started
Built `europe_regions.csv` (1,514 NUTS3 regions, 37 countries) and `europe_labels.csv` (16,654 region-season rows) from the Atlas, annual tables and weekly vintages. Coverage and gaps: [43-europe-panel](43-europe-panel.md). Static water/land-cover and season environment layers are running.

## [2026-11-02] ingest | Europe panel complete for 2016–2026
All 11 environment years are built (1,514 rows each), the panel has 16,654 region-season rows, and the first Spearman screen is in `data/interim/europe/results/correlations.md`. Full JJAS mean temperature leads the binary screen at +0.318; spring mean temperature leads the count screen at +0.348. Limits and next steps: [43-europe-panel](43-europe-panel.md). Verified 2026-11-02: `make test` passes 26/26, including a check of every environment year.

## [2026-11-02] ingest | Europe panel progress report
Added `notes/44-europe-panel-progress.md`, a manager-facing report covering the 37-country grid, generated CSVs, label and count coverage, why `cases_total` is blank, the 996/801 count rows, feature families and the first screen. Verified 2026-11-02 against `europe_labels.csv` status counts.

## [2026-11-02] housekeeping | Organize the Europe files
Moved the Europe outputs from the flat `data/interim/` prefix into `data/interim/europe/`: `panel_2016_2026.csv`, `cases_all.csv`, `cases_complete.csv`, `labels.csv`, `regions.csv`, `static/`, `environment/`, `reports/` and `results/`. Added a plain file guide at `data/interim/europe/README.md`; updated the builders, tests, report links and correlation paths. Verified 2026-11-02: `make test` passes 26/26 and the panel rebuild writes 16,654 / 996 / 801 rows.

## [2026-11-02] lint | 2025 probable cases counted
Fixed 11 rows where a 2025 region had `affected=1` but `cases_total=0`: the vintage source carried one probable case and zero confirmed, and the label builder had fallen back to confirmed alone. The builder now adds confirmed and probable when ECDC omits a total. This leaves 996 non-empty count rows and 801 complete rows; the count screen moves from +0.348 to +0.351 for spring mean temperature. Verified 2026-11-02: no zero `cases_total` rows remain, `make test` passes.

## [2026-11-02] ingest | Filled total-case table
Added `cases_total_filled.csv` with 6,001 rows: every known total case for 2016–2023 and 2025, with 5,200 true zeros written as 0 and 801 positive counts. It excludes 2024 (no counts) and 2026 (incomplete); `cases_total_filled_with_2026.csv` adds the 996 known 2026 totals. `cases_total` is the last column. Verified 2026-11-02: no blank target values; `make test` passes 27/27.

## [2026-11-02] discovery | Total-case Spearman screen
Ran `scripts/audit_europe_total_cases.py` on the 6,001-row filled table. Rice leads with +0.303, summer temperature +0.298, spring temperature +0.293; among 801 positive rows spring leads at +0.351. Summer water falls from +0.213 to -0.006 when zeros are removed, so its all-row signal is occurrence-driven. Output: `data/interim/europe/results/cases_total_spearman.csv`.

## [2026-11-03] ingest | Bird data options recorded
Recorded the bird-data options in [23-other-datasets](23-other-datasets.md) and kept them out of the v1 panel. ECDC bird outbreaks cover 2016–2020 only; EuroBirdPortal and eBird carry observer effort; neither is a clean NUTS3 × year migration count. A v2 pilot may use 5–10 competent host species from EuroBirdPortal with all-species richness as an effort control.

## [2026-11-10] housekeeping | Count-model plan revised after goldfish review
Nine reviewers ran over `papers/paper-2-transferability/PLAN-COUNT-MODEL.md`; reports sit beside it and consolidate in `consolidated_review_report.md` (12 blockers, 18 majors, 20 nits). The plan was rewritten rather than patched: headline set cut to 8 countries (1,413 rows, 1,750 cases), lag and collinearity statistics recomputed on training rows only, `log(pop)` free in Part A and offset in Part B, 2024 sourced from `panel_2016_2026.csv` (1,033 rows), 2025 deferred for want of a lag source, Model C demoted to one sensitivity row, and the build contract added (module layout, artefact schemas, six executable gates). Also fixed: `pyproject.toml` dropped `epinowcast` (an R package, which made the `models` extra unresolvable) and added matplotlib and python-docx; `make env` now installs `.[panel,models]`; `make hurdle` and its five stages exist. Verified 2026-11-10: 19 sample counts re-derived from the panel with 0 mismatches, `make test` passes 27/27.

## [2026-11-10] ingest | Count model built and first scored
Built the two-part count model in `src/wnv/models/` (features, frame, hurdle, metrics, importance, plus thin `scripts/*.py` entry points) and ran `make hurdle` end to end. Frame: 3,379 train / 1,665 test / 1,413 headline rows (8 countries) / 1,067 forecast rows for 2024, `data_hash 389d1eee90dbeaa4`. Headline test: Poisson deviance 3.576 against 8.923 for carry-forward and 4.727 for the best baseline; AUC 0.908; capture at 20% budget 0.940; calibration slope 1.153; Germany 2.7% of deviance. Carry-forward still wins log1p MAE (0.187 against 0.241), so gate G3 is partial and is recorded that way rather than redefined. Fitted dispersion 0.82 on the 418 positive rows; presence population elasticity 1.08 [0.74, 1.43]; summer temperature flips to -0.33 in Part B. XGBoost rejected at gate G5 (deviance 22.288, capture 0.003). Outputs: `data/interim/europe/results/count-model/` with a README; findings in `papers/paper-2-transferability/RESULTS-COUNT.md`. Verified 2026-11-10: `make hurdle` clean, `make test` passes 40/40.

## [2026-11-11] discovery | Three importance views disagree on land cover

Single-column permutation alone overstated land cover: shuffling agriculture by itself cost 0.092 AUC, but shuffling the whole land block together cost 0.016, because single-column shuffling invents impossible land mixes (83% farmland with 90% forest). The protocol sits on [42-methods-panel](42-methods-panel.md).

Three views now ship in `data/interim/europe/results/count-model/`: permutation per column, exact per-row contributions (`beta_j * (x_ij - mean_j)`, no sampling because both parts are linear on the link scale), and a joint block shuffle. Temperature leads as a block (0.164 AUC lost across 5 features); land moves predictions most (3.21 log-odds) but costs little accuracy, because the country intercepts absorb it.

Protocol: [41-methods-transfer](41-methods-transfer.md). Verified 2026-11-11: `make hurdle-importance` writes all three tables from one data hash, and `make test` passes 40/40.

## [2026-11-19] housekeeping | metrics table corrected in three places, and given provenance hashes

The G5 rejection was recorded with the wrong numbers in three files. `RESULTS-COUNT.md:126`, `PLAN-COUNT-MODEL.md:367` and the 2026-11-10 entry above all said XGBoost's deviance was 22.288 with capture 0.003. Those came from a run before the `base_margin` double-count was fixed, and the frozen table has held 3.2616 and 0.9363 since. The verdict does not change: XGBoost clears the 2% deviance clause (+8.8%) and fails the calibration-slope clause at 2.718 against a 0.8–1.2 band. Only the justification was stale, which is worse than a wrong verdict because it makes a correct decision look arbitrary.

The count-MAE row named `xgb` at 1.238 as the best baseline, while the hurdle's own 1.286 was the wrong comparison to begin with: XGBoost wins that metric at 1.1205. And the capture row carried one number, 0.695, for a quantity computed two ways — case-pooled (0.695) and mean of the two seasonal shares (0.7208). The CSV stores the second; both are now printed with their estimator named, because a sentence that mixes them is arithmetically wrong whichever way it is read.

The fix for the class of error, not just the instances: `hurdle_metrics.csv` now carries `data_hash` and `code_hash` on every row, the table is frozen to `tests/fixtures/hurdle_metrics_frozen.csv` (committed, since `data/interim/` is not), and manuscript numbers are written as `{{NUM:model=…|metric=…|view=…|year=…}}` tokens that `tests/test_numbers.py` resolves against the fixture. That test is a correspondence check: it reads each value at its own position, so swapping two models' deviance fails, where a "does this number appear somewhere" check would pass. Verified 2026-11-19: `make hurdle-score` reproduces all 235 metric rows unchanged and writes both hashes; `tests/test_metrics.py` (23 tests) and `tests/test_numbers.py` (13 tests) pass.

## [2026-11-19] housekeeping | Level bias reported, not recalibrated
The hurdle model predicts a mean of 0.7467 cases per region-season where 1.2385 occurred, a ratio
of 0.603. Recalibrating was tested and rejected (verified 2026-11-19). Three measurements decided
it. A scale fitted on 2016-2017 and applied to 2020-2021 is 0.3586; fitted on 2018-2019 and applied
to the shoulder seasons it is 1.3967; fitted on all but 2020-2021 it is 0.3846, so the candidates
bracket the identity and span a factor of 3.9. The COVID reporting trough in the 2020-2021 window
is what pulls the first estimate down: a model calibrated there learns to predict less. Rescaling
the test predictions by the true ratio, 1.6586, which is unavailable in practice, bounds the value
of a perfect fix: deviance falls from 3.5757 to 3.3076, a 7.5% relative gain, while log1p MAE rises
from 0.2412 to 0.2664 and count MAE from 1.2863 to 1.4811, and capture is unchanged at 0.9404
because a monotone rescale cannot reorder regions. The bias has a stated cause: training prevalence
is 0.1237 (418 of 3,379) against test prevalence 0.1465 (207 of 1,413), because the model learns
2016-2021 and is scored on the larger 2022-2023 seasons. The decision is to report the bias with
that cause and leave predictions unscaled. Full reasoning and both deviance values:
`papers/paper-1-data-panel/NUMBERS.md`.

## [2026-11-20] discovery | Adversarial review closed: seven Blockers fixed, nine findings deferred to a refit

Three read-only reviews ran against the frozen manuscript, one each for statistical validity,
epidemiological interpretation and novelty against the citation ledger, and together they produced
thirty-seven findings across seven Blockers, fifteen Majors and six Nits. Each was
re-checked against the source file before acceptance, which changed two severities and withdrew
one. Consolidated report with dispositions: `papers/paper-1-data-panel/review-report.md`.

Four of the verified defects were factual errors rather than judgement calls, because in each the
data contradicted a sentence. The forecast block is 2024, not
2026, and never scored. Every "observed zero" is a null `cases_total` with `affected=0`, never a
retrieved zero, so a zero is an inference from silence; the Abstract's status counts summed to
15,669 against a panel of 16,654 because 985 rows were omitted. The calibration slope regresses
counts on counts at country-season means, so the sentence calling it a presence slope was wrong and
its inference was backwards: on the presence scale XGBoost is 0.975 and the hurdle 0.641. And spring
is April-May in the code while three places printed March-May.

Of the thirty-seven, only the Germany one reversed a conclusion rather than a sentence, because
the other thirty-six were defects in description. The Germany result was published as a failure at 0.7076 capture.
Capture takes the top fifth of whatever pool it is given, so removing 802 German rows from 1,413
halves the budget while the case mass holds; at a fixed budget the hurdle leads every alternative at
0.9576. German rows sit at mean percentile 0.356, not at the bottom. "Third of three" was also
third of six. Both readings now appear in section 5.4, and the fixed-budget figures are stored in
`derived_numbers.csv` via `scripts/build_review_derived.py` so the number guard can check them.

Structural repairs: tables renumbered T1-T8 with the missing bootstrap table added as T4 and built
from `hurdle_ci.csv`; figures numbered by first appearance rather than by asset filename, which
needed the assembler to separate the marker id from the printed number; and the orphaned line after
the reference list was traced to `assemble_manuscript.py` cutting `APPENDICES.md` at a fixed line
count, which broke whenever the provenance sentence rewrapped; it now cuts at the heading.

Nine findings need a refit or a programme decision and stay open: a confirmed-only sensitivity fit,
AUC/Brier for all six models, dropping the collinear summer temperature from Part B, the population
offset, CRPS instead of raw deviance, four missing limitations, the 2020 variant, the data
availability statement, and a prospective pre-May feature set. All 142 tests pass and both prose
gates are clean.

## [2026-11-20] discovery | Refit pass closes the nine open review findings

All nine findings that needed more than a text edit are now closed, which empties the open-items table in the review report. Two model changes drive every
number that moved: the collinear summer term is out of Part B, and a ninth sensitivity variant
fits the confirmed count instead of the total.

Dropping summer mean temperature from the count part was the first change, because it correlates with spring temperature at
0.861 on the training rows, above the 0.85 screen the presence part already applies, and Part B
is fitted on 418 positives, which is the smallest sample in the paper. Part B goes from eight
features to seven, alpha from 0.8198 to 0.838, and deviance from 3.5757 to 3.5785. Because the
coefficient is gone, the mechanism claim that rested on it is withdrawn from section 6.

A ninth variant tests the case definition, which was the review's hardest question. Restricting the outcome and its lag to `cases_confirmed` gives 1,393 scored rows and
1,529 cases, and deviance falls to 3.3480 with log-scale error 0.2223, count error 1.1642 and
dispersion 0.7238, while capture holds at 0.9417. Eight of the nine variants leave capture in a
0.014 band. A smaller, better-documented panel therefore scores better on every rule, which is a
property of the `total_only` rows removed rather than evidence that the main fit is misspecified.

Two defects surfaced while refitting, both in bookkeeping rather than in statistics.
`content_hash` covered the feature values but not the design, so `free_pop_offset`,
`spearman_cut` and `confirmed_only` were reported as one experiment run three times; it is now
split into `content_hash` for the data and `design_hash` for the estimator and design matrix, and
the pair separates "same rows, different fit" from "different rows". Separately,
`build_derived_numbers.py` overwrote `derived_numbers.csv` wholesale and deleted the 41 rows the
review script owned, so both producers now merge on name.

The frozen metrics fixture was refreshed deliberately rather than casually.
`scripts/freeze_metrics.py` writes the fixture, appends a changelog entry with the row and value
counts, and supports `--check`; the diff was 74 values moved and 30 rows added. `make test` is
145 tests and passes, and every prose gate is clean.

Numbers that changed and are now quoted: mean predicted count 0.7467 to 0.8403, so the level bias
is 32% not 40%; oracle scale 1.6586 to 1.4738; the bootstrap has six of twenty contrasts
containing zero rather than seven, and two of the four XGBoost contrasts now exclude zero and
favour XGBoost; Spain's leave-one-out capture falls from 0.868 to 0.618; and the fixed-budget
margin over XGBoost narrows to 0.0035, which is inside the bootstrap interval, so the fixed and
proportional readings disagree about the model's rank rather than about its ranking quality.

## [2026-12-13] housekeeping | The three sections lose 1,853 words and the figures are redrawn

The Introduction, Results and Discussion ran to 6,482 words against a 4,500 recommendation. They now run
to 4,629, and the Abstract falls from 199 to 182 words.

The cuts remove restatement rather than evidence. Gone are the accuracy-and-F1 paragraph, the per-country
capture extremes and within-country AUC detail, the German percentile paragraph, the random-intercept
rationale, the boosted-model refit paragraph, the resampling paragraph and the closing limitations paragraph.
Their numbers stay in Tables 2 and S2, in the fixed-budget paragraph and in the limitations.

Three figure defects were fixed. The calibration caption had under-prediction below the identity line; it is
now above. The paired-difference panel coloured by the sign of the difference rather than by which model the
sign favours, so the capture contrasts read backwards; it is redrawn and the caption states the rule. The
coefficient figure's footer cited Table 7 instead of Supplementary Table S5.

The screening figure ranks the binary any-case outcome, which the caption now says; the negative summer-water
bar is the count association from the 801 published counts, plotted for reference. The Methods sentence that
called the screen a case-count correlation, and the claim that the pooled window differs in the third decimal,
were both wrong and are replaced.

The screen file was numbered S3 because a PIT panel sat at S2. That panel went with the distributional
analysis in comment 3A, the PIT file is removed, and the screen is now S2.

## [2026-12-13] housekeeping | The markdown source catches up with the submission

Twenty paragraphs were replaced and fourteen removed in MANUSCRIPT.md, the abstract swapped for the submission
version, and the screening definition corrected. Figure captions 5 and 8 in the assembly manifest carry the new
direction and colour rules.

The withdrawn PIT figure is retired from the source. Its caption entry is gone and the builder expects eight
figures, which is what the draft now holds.

Four tests moved with the text: the figure count, the abstract phrase, the collinearity pointer, and one regex
that now tolerates a wrapped line. The suite runs 204 tests and passes.

Verified 2026-12-13: the rebuilt file carries all twenty replacements and none of the fourteen removals.

The draft still runs longer than the submission, 16,222 words against 14,601, because the two were written as
separate artefacts rather than one generated from the other.
