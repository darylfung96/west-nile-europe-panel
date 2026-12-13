# Response to reviewer comment 2: clarity of the aim and objectives

## The comment

> The aim and objectives are already identifiable in the final two paragraphs of the
> Introduction. They cover panel construction, model specification, comparison with
> alternatives, and cross-country transferability. However, these paragraphs overlap
> and would benefit from consolidation. A clearer central aim would be: "To construct
> an auditable European panel of reported West Nile virus cases and assess, through
> retrospective comparisons, how an interpretable two-part model performs in regional
> prioritisation, case-count estimation and transfer across countries." We should then
> briefly state the objectives and distinguish the panel's coverage of 37 countries
> during 2016-2026 from the primary evaluation in eight countries during 2022-2023,
> identifying any verified 2025 evaluation separately. The retrospective nature of the
> work should appear in the Abstract and the Discussion. Whole-season environmental
> measurements can support retrospective comparisons, but they do not establish an
> early-warning forecast that could have been issued before those measurements became
> available.

## What changed

- The two closing Introduction paragraphs are now an aim paragraph and four numbered
  objectives. The aim adopts the reviewer's sentence almost verbatim, with "assess,
  through retrospective comparisons" kept in that order.
- Coverage and evaluation are named in separate sentences, so a reader can see which
  countries the panel holds and which countries it scores.
- A 2025 evaluation was identified as its own result rather than folded into the
  primary comparison. The check prompted by comment 3B then withdrew it, because the
  2024 lag it needs is not in the pipeline; the response to comment 3B records why.
- The Abstract now states that the comparisons are retrospective and why.
- The Discussion already carried the point, so it is unchanged; the Abstract
  now states the same limit.

## The new aim paragraph

> The aim is to construct an auditable European panel of reported West Nile virus cases
> and to assess, in retrospective comparisons, how an interpretable two-part model
> performs in regional prioritisation, case-count estimation and transfer across
> countries. The panel covers 1,514 NUTS3 regions in 37 countries from 2016 to 2026, and
> records for every region-season whether a count exists, whether a zero is an inferred
> zero of reported cases and whether the season is complete. The presence component is a binomial generalised linear
> model and the count component a negative binomial regression, both fitted to climate,
> water, land cover and demographics. The primary evaluation is eight countries in
> 2022–2023, fixed before fitting.

## The objectives

> Four objectives follow. The first is to keep absence of cases separate from absence of
> observation, so that a reader can audit which rows are zeros. The second is to write the
> likelihood out, so that the fit can be reproduced from the equations rather than from
> code. The third is to score the model against five alternatives on region ranking,
> absolute error and calibration, and to report the losses beside the wins. The fourth is
> to refit without each headline country in turn and score the removed country, which
> shows how much of the pooled result rests on one country's zeros.

## Coverage against evaluation

The panel covers 1,514 NUTS3 regions in 37 countries from 2016 to 2026. The primary
evaluation is the eight headline countries in 2022-2023, fixed before fitting: Austria,
Germany, Greece, Spain, Hungary, Italy, North Macedonia and Romania, 1,413 rows holding
1,750 of 1,814 test cases.

A 2025 evaluation was drafted as a separate result, then withdrawn when comment 3B
prompted a check of its inputs. The block needs the 2024 count as a lag, and the panel
holds no 2024 counts, so the grid filled the lag with zero for every region. That is the
recorded value for 806 regions and an imputation for the rest, so the score was not a
held-out forecast and is no longer reported. The 2025 counts remain in the panel's
coverage audit, which is a description of the record and not a model evaluation.

## Retrospective framing in the Abstract

> The design is retrospective: every covariate is a season aggregate, so the scores describe
> agreement with reported seasons rather than an early-warning forecast.

## The Discussion sentence that already made the point

> The split is the result, and it follows from a design fact: the covariates are whole-
> season aggregates, so the ranking is retrospective: it says which regions were most
> suitable for transmission in a season whose totals are already in hand. That supports
> prioritisation between regions and does not support a forecast issued in May, which
> would need the covariates available in May.

## Effect on length

- The Abstract is 198 words, inside the 200-word limit.
- The two aim paragraphs fall from 291 to 209 words, a cut of 82.
- The running word count is reported in the response to comment 3D.
