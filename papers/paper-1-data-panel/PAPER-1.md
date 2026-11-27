# A harmonised region-season panel of West Nile virus reports and environmental covariates for Europe, 2016–2026

**Authors:** to be completed

**Corresponding author:** to be completed

**Article type:** Data Descriptor

**Target journal:** *Scientific Data*

---

## Abstract

West Nile virus surveillance in Europe sits across separate systems for human cases, climate, water, land cover and population, each with its own geography, calendar and licence. Studies therefore rebuild private datasets, and their results cannot be compared directly. We describe a harmonised panel of 1,514 NUTS3 regions in 37 countries for 2016 to 2026, with one row per region per season and 16,654 rows. Case counts come from ECDC products: the Atlas for 2016–2020, annual regional tables for 2021–2023, and archived weekly reports for 2024–2026. Environmental columns come from ERA5-Land, the JRC Global Surface Water product, CORINE land cover and Eurostat. Of the 16,654 rows, 6,001 carry a numeric count, of which 801 are positive and 5,200 are zeros assigned from reporting coverage. Missingness is recorded rather than imputed: 8,667 rows outside a source's coverage, 184 rows in 2024 with cases but no count, and 195 rows in an unfinished 2026 season. A descriptive screen of 30 candidate features puts temperature first, with spring mean temperature correlating +0.351 with season cases. The panel, codebook and code are released under CC-BY-4.0.

---

## Background & Summary

West Nile virus arrived in Europe as a public health problem in a series of regional jumps. Each jump produced its own literature, and each study built its own dataset. The consequence is visible in any comparison of published risk maps: two papers can disagree about the same region and the same year without either being wrong, because they used different case definitions, different spatial units and different weather windows.

The information needed to settle such disagreements exists, but it is scattered. Human case numbers sit in three different ECDC products, with the product changing in 2021 and again in 2024. Climate comes from a reanalysis grid that must be aggregated to administrative boundaries. Water and land cover come from raster products that must be reduced to fractions per polygon. Population comes from a statistical office with its own region codes. None of these sources shares a key with the others, and none of them publishes a table at NUTS3 by season.

This paper documents a panel that performs that join once. It covers 1,514 NUTS3 regions in 37 countries for the seasons 2016 to 2026. Each row holds the case report, the population, the long-term water and wetland characteristics, the land cover fractions, the terrain, and the spring and summer weather for that region and that season. The 16,654 rows therefore support analyses of presence, of counts, and of the environment without any further merging by the user.

Two design choices shape the panel. The first is that zero and missing are different states. A region inside a reporting country that publishes no case receives a zero, because the country reported that season and did not list the region. A region in a country that did not report that season receives a blank, because a blank says nothing at all. The zero therefore rests on one assumption, that a reporting country lists every region with a case, and the codebook states it. The panel keeps the distinction in a dedicated column, so an analysis can choose between the 6,807 coverage zeros and the 8,667 uncovered rows.

The second choice is that every environmental column is a summary of a frozen source version. Weather is aggregated from ERA5-Land at the NUTS3 polygon. Water is taken from the JRC Global Surface Water climatology covering 2015–2021, so it describes the long-term water regime rather than the water in the season being analysed. Land cover is a CORINE snapshot. This makes the environmental columns reproducible and comparable across seasons, at the cost of ignoring year-to-year change in habitat, which the usage notes restate.

A reusable panel needs 3 parts: the table, the codebook and the script that rebuilds it. Without a codebook a reader guesses the units and the zero handling, so two users of the same file can reach two different answers. This descriptor therefore spends as much space on the missingness rules and the source vintages as on the columns themselves.

Weekly counts exist in the source products for 2016–2020 only, so a weekly analysis stops at 2020 while an annual analysis runs to 2025. The Atlas publishes NUTS3 by week counts for 2016–2020, so a weekly model can be built from those seasons. The annual tables for 2021–2023 publish season totals only, so a weekly model cannot be extended through them without a different source. A user who needs a continuous weekly series should treat 2020 as the last complete weekly season available.

The panel is intended for three uses. The first is descriptive epidemiology: how many regions reported cases, in which seasons, and with what counts. The second is feature screening: which environmental measures track the outcome closely enough to justify a model. The third is as a substrate for forecasting work, where the case columns supply the target and the environmental columns supply the covariates. We include a screen in this paper to demonstrate the third use, but we do not fit a model here, and nothing in the screen should be read as a prediction.

Two limits deserve statement at the outset. Case reports measure surveillance as much as they measure infection: a country that tests more finds more, and a country that reports at NUTS2 rather than NUTS3 cannot be represented at the panel's resolution. The panel therefore documents reporting behaviour alongside the environment, and the country intercepts that any model will need are a statement about reporting as much as about mosquitoes. The water columns are a second limit. They capture standing water in the landscape, from ponds and rice fields to river margins, and they do not capture catch basins, drains and small containers, which are the productive sites for *Culex pipiens* in cities. A region with perfect water columns can still have abundant urban breeding habitat that no satellite sees.

---

## Methods

### Scope and spatial unit

The panel covers EU/EEA member states, the Western Balkans and Turkey, and it follows the country set used in earlier European West Nile work. Overseas and outermost territories are excluded, because their epidemiology and their administrative geography differ from the mainland. The primary key is the NUTS3 code in the 2021 definition (Nomenclature of Territorial Units for Statistics, level 3), which gives 1,514 regions across 37 countries.

The region table has one row per region code and carries 4 fields: the name, the country, the area in square kilometres and a representative point. The point is the polygon centroid for inland regions and the centroid of the largest polygon for coastal ones, so a region with islands still receives one coordinate.

The 37 countries include states that the European Centre for Disease Prevention and Control (ECDC) does not report on the same schedule, among them the United Kingdom, the EFTA countries and several candidate countries. Figure 1 maps the result: 1,111 of the 1,514 regions carry at least one published count, and the shading shows how many seasons each one covers. The other 403 regions carry environmental data and a blank case column, which is the correct representation: the environment exists, the report does not.

Reported places that carry only a GAUL1 code (Global Administrative Unit Layers) or a country code cannot be placed at NUTS3, so the panel excludes them rather than mapping them. <!-- prose-ok: method definition -->
The coverage report lists, for each source, the codes it excludes.

### Case data, three eras

Case reporting changed twice inside the panel window, and the panel joins three products rather than pretending they are one.

For 2016–2020, counts come from the ECDC Atlas, which publishes NUTS3 by week tables through an open REST interface. The panel uses the final snapshot of that product, so late corrections are included. Animal outbreak counts are also available from the same interface; they are not part of this version.

For 2021–2023, counts come from the annual regional tables that replaced the Atlas for human cases. These tables report cases by region and season, without the weekly detail. The panel therefore stores a season total for these years.

For 2024–2026, counts come from archived weekly reports. The 2024 season sets the total column to blank for 184 regions, because cases were reported without a published count. The 2025 season publishes confirmed and probable cases separately for some countries, and the panel sums them where no total is given, which affects 158 rows. The 2026 season is still being collected, so its 195 affected rows carry the flag for an incomplete season.

A row for a northern Italian region in 2022 shows the shape of the table. It carries the case total, the population, 7 land-cover fractions, 7 water measures, 6 spring measures, 6 summer measures and 2 elevation values, and its status column says that the count is final. A row for the same region in 2024 carries the environment but no count, and the status column says why.

<!-- prose-ok: method definition -->
A region inside a covered country that lists no case receives a coverage zero, and the status column records it. A region in a country outside that season's coverage receives a blank, and the status column records which case applies. The build reports the coverage for every season, so a user can reconstruct the reporting footprint without reading the source products.

### Units and rounding

Shares are stored as fractions between 0 and 1, not percentages, and areas in square kilometres. Temperature is stored in degrees Celsius after conversion from the reanalysis unit, wind in metres per second, precipitation in millimetres and relative humidity in percent. Population is stored as persons, and the population_year column dates 15,150 of the 16,654 values. Rounding is applied only at the last step, to six decimal places for shares and to one decimal place for degrees, so the released values reproduce the build.

The season runs from ISO week 20 to week 45, the window ECDC uses for weekly reporting. The panel stores one season total per region and season, and the weekly tables behind 2016–2020 stay in the repository rather than in this release.

### Climate

Weather comes from ERA5-Land, aggregated from the native grid to each NUTS3 polygon. The panel stores spring means and totals for temperature, precipitation, relative humidity, wind speed and the normalised difference vegetation index, and the same set for summer. Aggregation takes the cosine-latitude weighted mean of the grid-cell centres inside the polygon, which matters for coastal and mountain regions where a cell can straddle a boundary.

The spring window is March to May, and the summer window is June to September. Both windows are fixed, so the same column means the same calendar period in every season and every country.

### Water and wetland

Water comes from the JRC Global Surface Water product, which maps surface water at 30 m resolution from 1984 onwards. The panel reduces it to 3 measures per region: the share where water was detected at least once, the share where water is present for most of the year, and the seasonal swing in extent. Another 4 columns describe the summer water area, its variation, and how much of the region is wet and for how long.

The wetland and rice fractions come from CORINE land cover, which supplies the share of each region under inland wetlands, rice fields and irrigated land. These columns say where water can stand for weeks, which is the habitat question that matters for mosquito amplification.

The product ends in 2021, so the water columns describe the long-term regime rather than the season being analysed. A region that gained a reservoir in 2023 still carries its 2015–2021 water profile. The panel states this in the codebook and repeats it in the usage notes.

### Land cover and terrain

CORINE supplies the share of each region under agriculture, forest, urban fabric, wetland, rice and irrigated land. The shares come from the 100 m raster. The 7 fractions overlap, because rice sits inside the irrigated class, so they do not sum to one. Terrain comes from the SRTM 90 m elevation model, reduced to a mean and a minimum per region.

Land cover is a snapshot rather than a time series. The panel therefore treats these columns as static characteristics of a region, which is also how the models that use them treat them.

### Population

Population and the share of residents aged 65 and over come from Eurostat, joined through the GISCO boundary file. Coverage is uneven: 1,504 of the 16,654 rows have no population value, and the population_year column states the year each value comes from.

### Harmonisation and the join

The build runs in 4 stages: case labels, the static water and land layers, the yearly climate, then the join onto the region table. Each of the 4 stages writes an intermediate table keyed by region code, and the final panel is a left join onto that table. Any region that cannot be expressed as NUTS3 2021 or GAUL is dropped before the join.

Every column carries a unit and a source in the codebook. The codebook is generated from the schema that ships with the release, so a column cannot appear in the panel without an entry.

---

## Data Records

The panel is distributed as Parquet for analysis and as one CSV per season for inspection, with a JSON Schema and a markdown codebook. The main table has 16,654 rows and 49 columns. Table 1 lists the files, and Table 2 groups the principal columns; the codebook lists all 49.

**Table 1. Files in the release.**

| File | Rows | Contents |
|---|---:|---|
| `panel_2016_2026.csv` | 16,654 | Main table, all regions and seasons |
| `cases_total_filled.csv` | 6,001 | Total cases with zeros filled, 2016–2023 and 2025 |
| `cases_total_filled_with_2026.csv` | 6,997 | Same, plus the incomplete 2026 season |
| `cases_complete.csv` | 801 | Positive counts only, for affected-area analysis |
| `cases_all.csv` | 996 | Every positive count, including unfinished 2026 |
| `labels.csv` | 16,654 | Case counts, population and source notes |
| `static/water.csv` | 1,514 | Long-term and summer water measures |
| `static/landcover.csv` | 1,514 | Land cover fractions and terrain |
| `environment/2016.csv` … `environment/2026.csv` | 1,514 each | Weather and greenness per season |
| `panel_2016_2026.parquet` | 16,654 | The same table for analysis, with column types preserved |
| `panel_schema.json` | — | Machine-readable schema for the 49 columns |
| `codebook.md` | — | Human-readable codebook, one entry per column |

Two files deserve a word. `cases_total_filled.csv` contains only rows whose target is known, which is why it has 6,001 rows: the nine seasons from 2016 to 2023 and 2025, inside the reporting footprint. `cases_complete.csv` contains the 801 positive rows, and it is the file to use when the question is how large an outbreak became rather than whether one occurred.

**Table 2. The main columns, grouped.**

| Group | Columns | Unit |
|---|---|---|
| Identity | `code`, `season`, `country`, `name` | NUTS3 code, season year, ISO country |
| Cases | `cases_total`, `cases_confirmed`, `affected`, `count_status` | cases per region-season, count |
| Coverage | `label_source`, `label_status`, `label_complete` | source product and completeness flag |
| Population | `population`, `elderly_fraction` | persons, share |
| Weather, spring | `spring_t2m_mean`, `spring_t2m_max`, `spring_precip_sum`, `spring_rh_mean`, `spring_wind_mean`, `spring_ndvi_mean` | °C, mm, %, m s⁻¹, index |
| Weather, summer | `jjas_t2m_mean`, `jjas_t2m_max`, `jjas_precip_sum`, `jjas_rh_mean`, `jjas_wind_mean`, `jjas_ndvi_mean` | °C, mm, %, m s⁻¹, index |
| Water | `gsw_occurrence`, `gsw_seasonality`, `gsw_recurrence`, `summer_wet_fraction`, `summer_wet_months`, `summer_water_std`, `summer_water_km2` | share, km², source units |
| Land | `lc_agriculture_fraction`, `lc_forest_fraction`, `lc_urban_fraction`, `lc_rice_fraction`, `lc_irrigated_fraction`, `lc_wetland_fraction` | share of region |
| Terrain | `elevation_mean_m`, `elevation_min_m` | metres |

The codebook gives the unit and the source for each of the 49 columns. The version released with this paper is v1.0. The 2026 season will be completed in v2, and animal outbreaks and mosquito occurrence are deferred to that version.

---

## Technical Validation

### Coverage by season

Coverage is the first thing a user must know, because the panel's case columns are only as complete as the reporting footprint. Table 3 gives that footprint for every season. The number of reporting countries moves between 7 and 16, and the number of observed regions between 365 and 996.

**Table 3. Case coverage by season.**

| Season | Countries reporting | Regions observed | Regions affected | Counts published |
|---|---:|---:|---:|---|
| 2016 | 8 | 373 | 56 | total and confirmed |
| 2017 | 7 | 365 | 56 | total and confirmed |
| 2018 | 10 | 392 | 127 | total and confirmed |
| 2019 | 12 | 784 | 80 | total and confirmed |
| 2020 | 8 | 749 | 59 | total and confirmed |
| 2021 | 7 | 716 | 40 | total and confirmed |
| 2022 | 11 | 854 | 99 | total and confirmed |
| 2023 | 9 | 811 | 126 | total and confirmed |
| 2024 | 16 | 990 | 184 | none |
| 2025 | 13 | 957 | 158 | total and confirmed |
| 2026 | 16 | 996 | 195 | incomplete |

Table 3 gives the counts behind the grid in Figure 2. The table shows why the panel keeps 3 states for rows without a count: 2024 covers 990 regions with no published counts and 2026 covers 996, so a user who filtered on non-missing counts would drop the 2 widest seasons.

### What is missing, and why

Table 4 partitions all 16,654 rows into seven states. The classes are mutually exclusive, which is the property that makes the partition useful.

**Table 4. The seven states of a row.**

| State | Rows | Meaning |
|---|---:|---|
| Country not reported | 8,667 | No report exists for that country and season |
| Coverage zero, counted season | 5,200 | The country reported and the region listed no case |
| Coverage zero, uncounted season | 1,607 | A zero from 2024 or 2026, outside the filled file |
| Total and confirmed | 777 | Positive count with both totals |
| Total only | 24 | Positive count without a confirmed breakdown |
| Reported, no count | 184 | Cases reported, no number published (2024) |
| Season incomplete | 195 | Count exists, season unfinished (2026) |

The 6,001 rows with a known count are the 5,200 zeros in counted seasons plus the 801 positives. The 801 positive rows are the sum of the two positive classes, and they are exactly the rows in `cases_complete.csv`. The 1,607 zeros from 2024 and 2026 stay in the main table and outside the filled file, because 2024 has reports without numbers and 2026 is unfinished.

### The descriptive screen

The panel exists to support modelling, so this section shows that the environmental columns carry signal. The screen computes Spearman rank correlations, a rank measure that runs from −1 to +1, between each of 30 candidate features and two outcomes: any case (binary) and season cases (count). Figure 3 shows the twelve strongest features. Nothing here is a model, and no correlation is adjusted for country or season.

Four results stand out. Spring mean temperature has the strongest correlation with season cases, at +0.351 on 801 rows. Summer mean temperature leads the binary outcome at +0.318 on 6,991 rows. Rice fraction reaches +0.290 for the binary outcome and +0.255 for the count, and irrigated fraction follows at +0.204 and +0.270. Minimum elevation is negative for both, at −0.186 and −0.232.

The within-country medians are smaller than the pooled values, and that gap is the honest part of the screen. Rice falls from +0.290 to +0.154 when the comparison stays inside a country, so the pooled value reflects differences between countries as well as differences within them. The screen therefore supports a decision about which features to carry forward, and it does not support a statement about causation.

Known gaps exist in 2 columns. Region NO0B1 lies outside the surface-water product, so 3 of its water columns are blank. Another 29 regions carry a blank mean elevation because the terrain product does not cover them. A user can therefore exclude both groups deliberately rather than discovering them through a failed join.

### Reproducibility

The screen rebuilds from the released files in under a minute: the correlation table stores the sample size for each outcome, the pooled correlation, the median correlation within countries and the number of countries that contribute, so a reader can rebuild any row of Figure 3 without re-running the environmental pipeline.

The build is deterministic given the frozen source vintages, so re-running it against the same vintages reproduces the panel. The tests check 3 things, the region count, the row count and the presence of the joined static columns, and they run with `make test`.

---

## Usage Notes

Three outcomes are available, and the choice should follow from the question. The binary outcome asks whether a region reported any case; it uses 6,991 observed rows, 985 with a case and 6,006 without. The count outcome asks how many cases a region reported; it uses the 801 positive rows. The incidence outcome divides cases by population; it needs a population denominator and should use the same footprint as the count outcome.

A worked example may help. Pavia in 2022 has a case total, a population, a rice fraction, a water profile and a spring temperature. A user comparing Pavia with a region in the same country reads the difference in rice and water as a difference in habitat, and the difference in population as a difference in how many people are exposed. A user comparing Pavia with a region in another country reads the case column with more caution, because the reporting system differs too.

Forecast safety is the main pitfall. The summer climate columns and the summer greenness columns are measured during the transmission season, so a model that uses them cannot be run before the season starts. The spring columns, the static habitat columns and the population columns are available earlier, and a pre-season model should use those. The screen in this paper does not make that distinction, and a reader who copies the leading feature into a forecasting model will leak the outcome season into the input.

An analysis usually runs in 4 steps, and the fourth needs only the static columns. Read the main table, filter on the status column to the footprint you want, choose one of the three outcomes, and join the static columns when you need habitat.

The build suggests 4 smaller cautions. The zeros are assigned from country coverage rather than published per region, so a country that failed to list a region would show it as a zero. The water columns are a 2015–2021 climatology, so they cannot represent a region whose water regime changed after 2021. Land cover is a snapshot, so it cannot represent land-use change either. Country coverage changes between seasons, so a time series that averages over regions will move when the footprint moves, and the footprint should be held fixed in any comparison across seasons.

The water columns also carry a limit that no column can fix. They measure water in the landscape, and the breeding sites that matter most in cities are catch basins, drains and containers, which are below the resolution of any satellite product used here. A region with a perfect water profile can still have abundant peridomestic breeding habitat.

---

## Code Availability

The build is a set of Python scripts run through a Makefile, with one target per layer. `make europe-labels` writes the case table, `make europe-static` the water and land layers, `make europe-env` the climate, `make europe-panel` the join and `make europe-audit` the coverage reports. The test suite checks the region count, the row count and the presence of the joined static columns, so a drift in any of the three fails the build. The repository contains the extractors, the aggregation code, the schema, the codebook generator and the tests. The drawing script for the three figures is included as `scripts/build_paper1_figures.py`, so the figures rebuild from the panel without manual edits.

The data will be released under CC-BY-4.0 at Zenodo, with the DOI minted at acceptance. The code licence is pending a team decision and will be stated in the repository before submission.

---

## Data availability

<!-- prose-ok: deposition statement, journal boilerplate -->
The panel, the codebook and the JSON schema will be deposited at Zenodo under CC-BY-4.0, with the DOI minted at acceptance.
The three figures and the five tables rebuild from the released files with the scripts in the repository. Source products remain under their own licences: ERA5-Land and CORINE under the Copernicus licence, the Global Surface Water product under CC-BY-4.0, and ECDC case data under the terms of the ECDC data policy.

## Author contributions

<!-- prose-ok: contribution statement, journal boilerplate -->
D.F. designed the panel, built the pipeline and wrote the manuscript. Co-author contributions to be added at submission.

## Competing interests

<!-- prose-ok: competing-interests statement -->
The authors declare no competing interests.

## References

1. European Centre for Disease Prevention and Control. West Nile virus infection — annual epidemiological reports, 2015–2023. ECDC (2024).
2. Muñoz-Sabater, J. et al. ERA5-Land: a state-of-the-art global reanalysis dataset for land applications. Earth Syst. Sci. Data 13, 4349–4383 (2021).
3. Pekel, J.-F., Cottam, A., Gorelick, N. & Belward, A. S. High-resolution mapping of global surface water and its long-term changes. Nature 540, 418–422 (2016).
4. Copernicus Land Monitoring Service. CORINE Land Cover 2018. European Environment Agency (2018).
5. Eurostat. Population on 1 January by age, sex and NUTS 3 region. Eurostat (2025).

## Provenance of numbers

Every number in this paper traces to a file in the repository. Table 5 lists the claims that carry a count and the file that produced each.

**Table 5. Claims and their sources.**

| Claim | Value | File | Column or check |
|---|---|---|---|
| Regions | 1,514 | `data/interim/europe/regions.csv` | row count |
| Countries | 37 | `data/interim/europe/regions.csv` | `country`, distinct |
| Seasons | 11 | `data/interim/europe/panel_2016_2026.csv` | `season`, distinct |
| Rows | 16,654 | `data/interim/europe/panel_2016_2026.csv` | row count |
| Known counts | 6,001 | `cases_total_filled.csv` | row count |
| Positive counts | 801 | `cases_complete.csv` | row count |
| Zero counts | 5,200 | `cases_total_filled.csv` | `cases_total == 0` |
| Not covered | 8,667 | `labels.csv` | `count_status == not_covered` |
| 2024 no counts | 184 | `labels.csv` | `count_status == no_counts` |
| 2026 incomplete | 195 | `labels.csv` | `count_status == incomplete_season` |
| Zeros outside counted seasons | 1,607 | `labels.csv` | `count_status == observed_zero` and season in 2024 or 2026 |
| Binary rows with a case | 985 | `labels.csv` | `affected == 1` and season ≤ 2025 |
| Coverage by season | Table 3 | `reports/label_coverage.md` | per-season counts |
| Screen, spring temperature | +0.351 | `results/correlations.csv` | `spearman_cases` |
| Screen, summer temperature | +0.318 | `results/correlations.csv` | `spearman_affected` |
| Screen, rice, binary | +0.290 | `results/correlations.csv` | `spearman_affected` |
| Screen, rice, within country | +0.154 | `results/correlations.csv` | `median_within_country_affected` |
| Screen, minimum elevation | −0.232 | `results/correlations.csv` | `spearman_cases` |

The check column names the exact comparison, so a reader can re-run it. Where a claim is a count of rows, the row count is the check; where it is a correlation, the column is the check.

---

## Figure captions

**Figure 1.** Seasons with a published case count, 2016–2026. Each NUTS3 region is shaded by the number of seasons in which it carries a numeric case count. Regions with no count are pale; regions counted in nine or more seasons are darkest. Of 1,514 regions, 1,111 carry at least one count.

**Figure 2.** Share of regions with a numeric case count, by country and season. Rows are the 20 countries with any coverage, ordered by mean coverage; columns are the eleven seasons. Colour gives the percentage of that country's regions with a published count. Seventeen further countries never publish a numeric count and are listed beneath the panel.

**Figure 3.** The first feature screen. Bars give Spearman correlations between each feature and two outcomes: any case (binary, blue) and season cases (count, orange). The twelve features with the largest absolute binary correlation are shown. Correlations are pooled across countries and seasons, so they screen features and do not test them.

