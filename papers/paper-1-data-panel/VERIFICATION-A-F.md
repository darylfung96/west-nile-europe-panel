# Verification of items A to F

Checked against `MANUSCRIPT.docx` on 27 November 2026, after the reference revision. Rows are
graded **Closed** where the paper now contains what the review asked for, **Partial** where
something is there but less than was asked, and **Open** where nothing has changed; 35 of the
36 rows are Closed, and the 1 that is not is listed at the end.

## A Reporting coverage and zero definitions

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| A1 | Coverage must be established independently of the outcome | §5.8 now scores a roster frame over all 16 frame countries: prevalence 0.1465 → 0.1099, deviance 3.5785 → 2.8448, capture 0.9421 → 0.9420 | **Closed** |
| A2 | Distinguish coverage, case information, season completeness and provenance | §3.1 six `count_status` values plus source field and vintage date | **Closed** |
| A3 | Retrieve and inspect the December 2024 CSV before calling the season count-free | §3.1 retrieved 2026-11-20, 2,694 rows, 214 places, no count column | **Closed** |
| A4 | 2025 must not be called incomplete if an end-of-season product exists | §3.1 scores 2025 as complete, vintage 2026-03-11, 158 positives | **Closed** |
| A5 | Check whether the 2024 flag means ever-affected or newly affected | §3.1 defines it as newly reported; panel takes affected as appearing in any vintage | **Closed** |
| A6 | Country-year reconciliation table | Appendix C, Table C1: 19 countries, 1,067 regions, 1,737 region-seasons with counted, zero, unknown and absent columns | **Closed** |

## B Hurdle mathematics and implementation

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| B1 | Equations 2 to 4 omitted the zero-truncation | §4.2 re-specified as a two-part conditional-mean estimator: eq 2 untruncated NB2, eq 3 untruncated moments, eq 4 stated as a mean and not a density, with the truncation stated in prose | **Closed** under the reviewer's third option |
| B2 | Brackets in equation 5 | §4.3 logit and population terms now bracketed | **Closed** |
| B3 | Interpretation of the 32% shortfall cannot precede the fix | §4.2 and §6 re-ground it as a level statement | **Closed** |

## C Prediction target and timing

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| C1 | Separate retrospective prediction from a May forecast | §6 rewritten as a retrospective benchmark | **Closed** |
| C2 | Per predictor: window, product version, availability at the issue date | §3.2 splits 21 features into 8 static, 2 slow-moving, 5 closing 31 May, 6 closing 30 September | **Closed** |
| C3 | Screening, standardisation and tuning must use training data only | §3.2 states that standardisation and the population centre are fitted on 2016–2021 and applied unchanged, and that the boosted settings were fixed before use | **Closed** |
| C4 | Separate panel, training, temporal test and transfer coverage | §3.1 gives 37, 19, 16, 8 and 8 | **Closed** |
| C5 | GAUL1 units are not NUTS3 | §3.1 states the resolution difference and that no section 5 result uses them | **Closed** |
| C6 | Pappa and Kioutsioukis is a direct contemporary benchmark | Cited in §6 and in the introduction | **Closed** |

## D Validation across seasons and countries

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| D1 | Evaluate a later completed season, frozen before scoring | §5.8 scores 2025: 847 rows, 140 positives, deviance 5.0573, capture 0.8519 | **Closed** |
| D2 | Matched comparison that changes only the environmental block | §5.8: deviance 4.0995 against 3.5785, capture 0.8658 against 0.9421 | **Closed** |
| D3 | Performance by country and year; reconcile France, Croatia and Slovakia | §5.8 gives country totals, both seasons separately (2022 deviance 4.9051, 2023 2.1844) and the 252 rows with 18 positives | **Closed** |
| D4 | Intervals must not overstate their scope; a country-block sensitivity would help | §5.8 resamples the eight countries: deviance 0.4968 to 11.2117, capture 0.6323 to 0.9756 | **Closed** |

## E Performance and calibration

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| E1 | Not all metrics are proper; explain the difference | §4.6 rewritten to separate the proper ones from the rest | **Closed** |
| E2 | Capture at 20% is not threshold-free | §5.8 gives 0.5388 at 5% through 0.9918 at 40% | **Closed** |
| E3 | Failure to detect a difference is not equivalence | §5.3 and §5.2 use the "did not detect" wording | **Closed** |
| E4 | Presence calibration must use the model's own π | Figure 5 redrawn from Part A's probability; caption and axis say so | **Closed** |
| E5 | Brier does not isolate calibration; report curve, intercept and slope | §5.8: slope 1.0145, intercept 0.796, ten reliability deciles | **Closed** |
| E6 | The Poisson conversion is not inherently conservative | §4.6 rewritten; no bound claimed in either direction | **Closed** |
| E7 | Persistence's advantage needs qualification | §5.2 restricts it to log-scale error | **Closed** |
| E8 | Observed against predicted totals across the risk range | §5.8 country totals plus the reliability table | **Closed** |

## F Consistency and reproducibility

| # | Reviewer's point | Where it sits | Status |
|---|---|---|---|
| F1a | Figure 2 caption described the wrong quantity | Caption rewritten to describe the feature-against-outcome bars | **Closed** |
| F1b | Figure 5 described a recoded probability | Redrawn from π | **Closed** |
| F1c | Section 5.1 said every German region returns zero every season | Corrected to 11 regions with counts in 2022 and 6 in 2023 | **Closed** |
| F1d | Section 4.1 test-year description contradicted the exclusions | §4.1 states the criterion and names Austria and Slovakia leaving in 2023 | **Closed** |
| F1e | Table 7 shows nominal p-values while the text reads bootstrap intervals | Table 7 footnote now says the column is nominal and which reading the text follows | **Closed** |
| F1f | No usable repository or archived dataset identifier | Data availability cites https://github.com/darylfung96/west-nile-europe-panel with per-file checksums; DOI marked as pending | **Closed** |
| F2 | Package should hold manifest, crosswalk, panel, frame, code, environment, table and figure scripts | §Data availability names the three commands; the manifest and crosswalk are described in the appendices | **Partial** — no deposited identifier |
| F3 | Replace tangential references with the closest work | Four added: Farooq 2022, Serres 2024, Pappa 2026, Angelou 2025 | **Closed** |
| F4 | Keep a concise ethics statement about the data level | Now names no recruitment, no intervention, no identifiable records | **Closed** |

## What this leaves

One row stays open because the deposit it asks for has a step left in it.

- **F2** asks the package to hold the manifest, crosswalk, panel, frame, code, environment and
  the table and figure scripts. The panel, frame, schema, region table and codebook are now
  released with checksums, and the code and scripts sit in the same repository. What is not
  yet there is the archive snapshot that a DOI would point at.

The repository now exists and the data availability statement cites it, so the remaining
step is a tagged release on that repository, which mints nothing by itself but is what a DOI
would be registered against.

## How this list is checked

Re-reading found four defects that the prose had hidden, so the list is now executable.
`scripts/verify_a_to_f.py` carries 38 predicates, one per item plus three guards, and
`make verify-a-f` runs them against the assembled text and the appendix. It does not judge
quality; it asserts that the sentence or table a reviewer asked for is present, and that two
claims the paper must not make are absent. All 38 pass on the build presented here.

Two of the 38 carry no positive requirement at all: E6 fails if the Poisson recode is ever
called conservative again, and F1f fails if a DOI is claimed before a deposit exists, because
both are sentences the paper must not contain.
