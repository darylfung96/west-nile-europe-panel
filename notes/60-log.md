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
