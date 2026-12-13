# Response to reviewer comment 3B: validation description and the 2024 lag

## The comment

> The validation description contains contradictions, and the 2025 lag predictor is
> unexplained. The Methods describe 2025 as complete, based on the March 2026 data
> vintage, but elsewhere say that both 2025 and 2026 were still incomplete. The 2025
> observations supposedly "enter no split," although the Results report an evaluation on
> 847 regions in 2025. The 252 observations outside the primary evaluation are described
> as "never scored," although their performance is subsequently reported. There is also
> a substantive question: both model components use the previous season's case count,
> yet the manuscript states that affected regions have no obtainable case counts for
> 2024. How was the 2024 lag supplied for the 2025 predictions? The existing sourcing,
> imputation or missing-value rule must be documented. If those predictions cannot be
> substantiated from the existing pipeline, the 2025 validation claim should be removed.
> A compact table identifying each dataset's years, countries, observations, role and
> information available at prediction would resolve much of this confusion.

## How the 2025 prediction was actually formed

The block is assembled from the panel, one region at a time. The covariates come from the
2025 file, the outcome comes from the panel, and the lag feature is a join to the previous
season's `cases_total`.

That join cannot deliver a 2024 count. The 2024 season holds zero rows with a retrieved
number, 806 observed zeros, 184 rows flagged affected with no number, and 77 frame regions
outside the 2024 record altogether. The join therefore leaves the lag empty, and the grid
sets it to zero and records `lag_gap` as one before any prediction is made.

Every 2025 prediction was therefore made as if the region had reported no cases in 2024.
For the 806 regions whose 2024 status is an observed zero, zero is the recorded value. For
the 184 affected regions and the 77 uncovered ones, zero is an imputation, and the model
cannot tell the two apart because `lag_gap` takes the same value on every row of the block.

## The four statements

**Completeness.** The two sentences named different seasons. The 195 incomplete region-seasons
belong to 2026, which was still being reported at the freeze. The 2025 season had closed:
its last vintage is 2026-03-11, after the transmission season ended. The limitation paragraph
said "2025 and 2026" and was wrong. It now names 2026.

**"Enter no split".** The phrase was wrong on its face, because the Results scored 2025. It is
now true: the 2025 rows are not fitted, selected or scored.

**The 252 rows.** The Methods said they were never scored while the Results scored them. The
Methods now say they are held out of the headline set and scored separately in the Results.

**The lag.** Documented above, and it is the reason the 2025 evaluation is withdrawn. The
computation can be run, but its input is a lag we know to be false for at least 184 affected
regions. Reporting deviance and capture from it would present a model response to a
zero-cases-in-2024 world as a held-out season.

## What we changed

- Removed the 2025 evaluation paragraph from the Results.
- Removed the clause in the aim that named 2025 as a scored season.
- Corrected the completeness paragraph to name 2026 as the open season.
- Replaced "enter no split" with the reason the rows are not used: the 2024 counts needed for
  the lag were never retrieved.
- Changed the standardisation sentence to name 2022 and 2023 only.
- Corrected the two "never scored" descriptions of the 252 rows.
- Added Table 3, which lists each block, its seasons, countries, region-seasons, role and what
  is known at prediction.

## The corrected sentences

> The 2026 season is incomplete. It was still being reported when the panel was frozen,
> which is why 195 region-seasons carry the incomplete season status and why they are
> excluded from every block. The 2025 season had closed before the freeze, but its rows
> are not scored: the 2024 counts that the lag feature needs were never retrieved, so a
> 2025 prediction cannot be formed from them.

> The 643 positives from 2016 to 2023 split into 418 training and 225 test rows. The 158
> from 2025 are not used for fitting or scoring, because the 2024 counts needed for the
> lag feature were not retrieved.

> Of the 1,665 test rows, 1,413 form the headline set and the remaining 252 are held out
> of it and scored separately in the Results.

## Table 3

| Block | Seasons | Countries | Region-seasons (positive) | Role | Known at prediction |
|---|---|---|---|---|---|
| Panel | 2016-2026 | 37 | 16,654 | Coverage audit, status per cell | Status only |
| Training | 2016-2021 | 16 | 3,379 (418) | Both parts fitted | Prior-season count; whole-season covariates |
| Headline evaluation | 2022-2023 | 8 | 1,413 (207) | Scored; every headline number | Prior-season count observed |
| Held-out evaluation | 2022-2023 | 3 | 252 (18) | Scored separately | Prior-season count observed |
| 2024 block | 2024 | 19 | 1,067 (0) | Output shown, not scored | 2023 count; no 2024 outcome |
| 2025 rows | 2025 | 19 | 957 (158) | Panel coverage only, not scored | 2024 count unavailable |

## Effect

- The 2025 numbers are withdrawn: 847 regions, 140 positives, deviance 5.0573, capture 0.8519,
  and 698 predicted against 1,053 observed no longer appear.
- The 2025 counts stay in the panel's coverage audit, which describes the record and does not
  score the model.
- The manuscript gains one table; the final word count is reported in the response to comment 3C.
