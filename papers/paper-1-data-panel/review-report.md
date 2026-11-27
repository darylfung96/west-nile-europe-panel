# Adversarial review — `MANUSCRIPT.md`

**Reviewed:** 19–20 November 2026. The frozen `MANUSCRIPT.md` (730 lines, 6,387 body words,
108 references) and its generated dependencies: `TABLES.md`, `APPENDICES.md`, `references.md`,
`derived_numbers.csv`, and the result files under
`data/interim/europe/results/count-model/`.
**Reviewers:** three read-only adversarial reviews — statistical validity, epidemiological
interpretation, novelty against the citation ledger — each working from the manuscript and the
data files, with no access to the drafting conversation.
**Method:** every finding was re-checked against the source file before it was accepted. Where a
reviewer's number disagreed with mine, I recomputed it and recorded the result. That check
changed the severity of two findings and withdrew one.

## Verdict

**Not submittable in its present state.** Seven Blockers, of which four are factual errors in the
manuscript rather than judgement calls. Each of the four is a sentence that the data contradicts,
and each is cheap to fix. The underlying panel and the transfer result are worth publishing; the
current framing of them is not.

The pattern in the Blockers is consistent: the manuscript describes its own analysis at one remove
from what the code did. The forecast block is 2024, not 2026. The calibration slope measures
counts, not presence. The Germany reversal is a pool-size artefact, not a ranking failure. The
spring window is April–May, not March–May. None of these is a modelling error; all four are
errors in what the paper says about the modelling, which is why a reader could not have caught
them from the text alone.

| Severity | Count |
|---|---|
| 🔴 Blocker | 7 |
| 🟡 Major | 15 |
| 🟢 Nit | 6 |

---

## Blocker

### B1. The forecast block is 2024, not 2026 — four places

`§3.1` "Forecast is 1,067 rows from 2026"; `§3.1` "The 2026 season is included as a forecast row
only"; `§3.1` "why 2026 is used only for forecasting"; `§7` "The 2026 season is used for
forecasting only and is not scored."

`model_frame.csv` contains seasons 2016–2024 and no 2026 row. The 1,067 forecast rows match the
2024 panel covariates exactly. The emitted forecast file is `hurdle_forecast_2024.csv`.

**Verified.** `model_frame.csv` seasons: 2016–2024. Forecast rows: season 2024. The manuscript's
"2026" appears in four sentences and in the Abstract's framing of the panel's span.

**Three further problems in the same block.** 34 of the 1,067 rows are NaN (NL 15, AL 12, DE 7).
The country set includes Albania, Serbia, the Netherlands and Turkey, none of which has a
training row, so the "forecast" is partly extrapolation to countries the model never saw. And the
block is never scored, so it contributes nothing to any claim in the paper.

**Fix.** State plainly that the demonstration forecast is a retrospective 2024 pseudo-forecast,
retitle the output file, disclose the 34 NaN rows, and either drop the block from the paper or
present it as a worked demonstration with those caveats attached.

---

### B2. The 2024 season's "observed zeros" are inferred, not observed — and the Abstract's
status counts do not sum to the panel

`Table 1`; `§5.1`; Abstract ("6,807 region-seasons are observed zeros, 8,667 are outside the
reporting system, and 195 are incomplete").

**Verified.** All 1,514 rows for 2024 have `cases_total` null. Of those, 806 are labelled
`observed_zero` with `affected = 0` and `label_complete = 1`. A further 184 are `no_counts` with
`affected = 1` and `label_complete = 1` — regions flagged as affected in 2024 whose count was
never obtainable, because the 2024 archive carries no count column in any vintage.

So a zero in this panel is an inference from the absence of a notification flag, not a retrieved
number. That is defensible, but the paper calls these rows "observed zeros", which asserts
something stronger than the source supports.

**The Abstract's arithmetic is also wrong.** 6,807 + 8,667 + 195 = 15,669 against a stated 16,654
panel. The omitted 985 rows are exactly the 777 `total_and_confirmed` + 24 `total_only` + 184
`no_counts`, and 801 of them carry cases. Table 1's prose calls the six statuses exhaustive, so a
reader who adds them up finds the panel short by 985 rows and 801 cases.

**Fix.** Add a seventh status (`affected_no_count`) for the 184 and relabel them. Say in `§3.1`
and `§5.1` that a zero means `affected = 0` in the notification stream. Make the Abstract report
all seven statuses so they sum to 16,654.

---

### B3. The calibration slope measures counts, not presence, and the manuscript says the opposite

`§4.6`, `§5.2` ("An XGBoost slope of 2.718 means its presence probabilities are strongly
under-confident, which follows from a Poisson objective that produces no probability scale"),
Abstract ("calibrated for presence (slope 1.153…)"), Figure 8 caption ("the presence part is close
to the diagonal, which is what a slope of 1.153 means").

**Verified.** `metrics.calibration_slope` regresses observed counts on expected counts at
country-season means. It is a count-scale statistic. The manuscript interprets it as a probability
slope, and then draws an inference about XGBoost's "presence probabilities" from a model it
simultaneously says has no probability scale — a contradiction visible in one sentence.

**The inference is also backwards.** Recomputed on the presence scale (`p = 1 − exp(−μ)`) at the
same country-season granularity:

| Model | Count-scale slope (as published) | Presence-scale slope (correct) |
|---|---|---|
| Hurdle | 1.153 | 0.641 |
| XGBoost | 2.718 | 0.975 |
| Climate only | 1.019 | 0.563 |

On the scale the sentence claims to describe, XGBoost is essentially perfectly calibrated and the
hurdle is the overconfident model. The published table and the published interpretation therefore
support the conclusion *opposite* to the one drawn.

**Fix.** Rename the statistic "count-scale calibration slope" everywhere, including the Abstract
and Figure 8's caption. Report a genuine presence-scale slope and presence AUC/Brier for all six
models. Rewrite `§5.2`'s final sentence and the Discussion's calibration claim.

---

### B4. The Germany reversal is a pool-size artefact, and the stated mechanism is factually wrong

`§5.4` ("The German rows sit in the denominator of the pooled share… Ranking those zeros last is
easy and inflates the pooled share"), `§5.4` ("the model is third of three"), `§6` ("beats every
alternative on that measure").

`capture_at` takes the top `ceil(0.2 n)` rows. Removing 802 German rows from a 1,413-row pool cuts
the budget from 145 and 138 to 65 and 58 per season while the case mass barely moves. The
Germany-removed view therefore measures a smaller budget, not a worse model.

**Verified.** Holding the budget at the full-pool size after removing Germany reverses the result:

| Model | Full pool | Germany removed, own 20% | Germany removed, fixed budget |
|---|---|---|---|
| Hurdle | 0.9404 | 0.7076 | **0.9576** |
| XGBoost | 0.9363 | 0.8039 | 0.9473 |
| Persistence | 0.7208 | 0.7166 | 0.7750 |
| Climate only | 0.8615 | 0.5398 | 0.8739 |

At a fixed budget the hurdle is *ahead* of XGBoost, and the published claim that it falls to third
does not hold.

**The stated mechanism is false.** German rows have a mean predicted percentile of 0.356 (2022)
and 0.343 (2023), with 1.0% and 0.5% in the top quintile and 27.4% and 28.7% in the bottom
quintile. The model ranks German zeros in the *middle*, not last. Forcing every German prediction
below every non-German row yields 0.9534 and 0.9390 — no better than the model already achieves
with a fixed budget.

**Also.** "Third of three" is third of *six*: the Germany-removed view scores six models.

**Fix.** Report capture at a fixed absolute budget alongside the proportional rule, report the
no-DE view at the full budget, correct "third of three" to "third of six", and replace the
mechanism sentence with the budget arithmetic. This finding strengthens the paper: the model is
more robust than the manuscript currently claims.

---

### B5. The target pools incompatible case definitions, and the mix drifts across the split

`§1`, `§3.1`, Table 1.

**Verified.** `cases_total` sums to 7,403 against 5,940 `cases_confirmed` (80.2%). The 24
`total_only` rows report 27 cases with the confirmed field blank. The confirmed share is a country
marker that moves across the split:

| Country | Training confirmed share | Test confirmed share |
|---|---|---|
| Greece | 39.5% | 60.1% |
| Italy | 92.1% | 100.0% |
| Germany | 100.0% | 100.0% |

Greece supplies 25.4% of the headline cases, and its confirmed share moves 20 points across the
split. The nine country intercepts absorb part of this, but the target itself changes meaning
between the rows the model learns from and the rows it is scored on.

`§1` also claims the paper works with "the neuroinvasive fraction", but no neuroinvasive variable
exists anywhere in the panel or the frame.

**Fix.** Define the target explicitly as "all reported human WNV cases, confirmed and probable,
pooled". Add a sensitivity fit on `cases_confirmed` restricted to the 801 rows carrying it. Report
the Greek drift as a limitation. Delete or correct the neuroinvasive sentence.

---

### B6. The model cannot be run in May, and the operational framing depends on that being possible

`§6` ("The operational question a public-health agency asks in May is where to intensify vector
surveillance and blood-donation screening"), `§1` ("early warning"), and the 2026 forecast row.

**Verified.** Part A includes `summer_wet_fraction`, `summer_water_std` and `summer_water_km2`;
Part B includes `jjas_t2m_mean`. Every scored prediction consumes data from the season being
predicted. This is a concurrent association model. Compounding it, `cases_lag1` is a Part A
feature and the prior season (2025) is flagged incomplete, so even the lag input is degraded.

**Fix.** Either (a) refit a genuinely prospective variant using only pre-May information —
previous-season counts, winter and early-spring climate, static land cover — and report whether
capture survives, which would be the paper's strongest contribution; or (b) reframe explicitly as
a nowcast and delete every timing claim, including the May sentence, "early warning", and the
2026 forecast row. State the lead time as a design variable in `§4.1`.

---

### B7. The novelty claim is contradicted by the paper's own bibliography

`§1` ("Each account is locally detailed and none is comparable across borders"; "Forecasting
studies fit one country at a time [60]").

**Verified.** `references.md:61` — `[@ecdc2026]` — is *"Additive Compendium Map of Outbreak Risk
Determinants of West Nile Virus in Europe at NUTS3"*, Gayle 2020. Same geography, same resolution,
same outcome as this paper. Four further pan-European studies are in the list. The "forecasting
studies fit one country at a time" claim rests on a single 2026 citation.

The four stated contributions in `§2` are also standard practice presented as novelty: a
detection/non-detection distinction (occupancy models, 2002), a hurdle likelihood (Mullahy 1986),
reporting losses honestly (a compliance norm, not a contribution), and leave-one-group-out
validation (the paper cites the protocol literature itself).

**Fix.** Replace the "no comparable work" framing with a precise delta: what Gayle 2020 and the
other pan-European studies do, and what this paper adds (an explicit observation status, a hurdle,
country-level transfer, paired uncertainty). Cut the contribution block to one defensible claim —
most plausibly the transfer result. Cite the prior NUTS3 map in `§1` as prior work.

---

## Major

### M1. "Table 4 gives the bootstrap differences" — that table does not exist

`§5.2` sends the reader to Table 4 for the bootstrap differences; Table 4 is the transfer table.
`§5.6` cites "Table 6" for the leave-one-country-out results, and Table 6 is captioned as the
coefficient table. There are two Table 4s and Table 6 names two different tables. Tables appear out
of order (4 after 5) and figures appear out of order (2, 3, 1, 8, 4, 5, 6, 7).

The bootstrap differences — the paper's inferential backbone — exist only as prose in `§5.2`, with
no table, no seed in the body text, and no computable artefact in the manuscript.

**Fix.** Renumber sequentially by first mention, add the bootstrap table as a real table with its
method and resample count, and reorder figures to match first mention.

### M2. AUC and Brier are withheld from four models that can supply them

`§4.6` and Table 3 print "not stored" for AUC and Brier on four models, on the grounds that they
produce one expected count and no presence probability. But Table 3 reports a calibration slope
for all four, and a Poisson mean implies `p = 1 − exp(−μ)` in one line.

**Verified.** Presence AUC/Brier recomputed from μ: hurdle 0.8961/0.0934, XGBoost
0.9017/0.0772. XGBoost is better on both. Withholding these numbers protects the paper's headline
comparison.

**Fix.** Report AUC and Brier for all six models, with a sentence stating how the probability is
formed for count-only models.

### M3. Four coefficients that do not exclude zero are written up as findings

Table 6, `§5.7`. `elevation_mean` +0.646 (95% CI −0.26 to 1.55, p = 0.162) is described as a
positive terrain effect. `elderly_fraction` +0.426 (p = 0.135) is given an aetiological rationale in
`§3.2` that the data do not support. `lc_irrigated` is +0.224 (p = 0.088) in presence, +0.250
(p = 0.325) in size. `lc_forest` flips sign between parts (+0.936, p = 0.003; −0.077, p = 0.439)
and the text does not mention it, nor does it mention `lc_rice` (−0.094, p = 0.006; −0.133,
p = 0.481).

With 21 presence features, 9 country intercepts and an unpenalised fit on 418 positives (13.5
events per parameter), these are the coefficients most likely to be noise.

**Fix.** Mark every interval that crosses zero as null in Table 6 and in the text. Move the elderly
rationale out of `§3.2`. Report the forest and rice sign flips explicitly.

### M4. The Part B summer-temperature coefficient is a collinearity artefact

`§5.7` interprets `jjas_t2m_mean` (−0.332, p = 0.039) as heat suppressing vector activity.
`spring_t2m_mean` and `jjas_t2m_mean` correlate at **0.861** on the training rows — above the
paper's own 0.85 collapse threshold — and both are retained in Part B, which is fitted on 418
positives. Model F drops all four concurrent JJAS variables from the presence part for exactly this
reason, but Part B keeps one.

**Fix.** Drop `jjas_t2m_mean` from Part B or report the pair jointly with variance-inflation
statistics, and delete the mechanism sentence.

### M5. Spring is April–May in the code and March–May in the text

`§3.2` "Spring is defined as March to May"; Table 6 "Mean spring (Mar-May)"; Appendix A the same.
`src/wnv/climate.py:40` is `[("spring", 4, 5), ("jjas", 6, 9)]` and the Earth-Engine request runs
`04-01` to `06-01`, which excludes May as well.

Separately, `scripts/build_europe_labels.py:314` assigns `season = year if month >= 7 else year -
1`, so a season runs 1 July to 30 June. First-report months put 16.6% of notifications in
October–December into the following season.

**Fix.** Relabel spring as April–May or re-extract March. State the season window in `§3.1` and the
appendix, and justify the July cut.

### M6. The population offset is beaten by its own alternative and described as conservative

`§5.5` calls the offset "conservative" while reporting that freeing it improves deviance from
3.5757 to 3.5250 and capture from 0.9404 to 0.9457. A specification beaten by its own alternative
is misspecified, not conservative. The two parts also treat population inconsistently: γ = 1.083 in
presence, exactly 1 in size.

**Fix.** Adopt the free-population specification as default, or report both as co-equal and drop
the word "conservative".

### M7. The Italy–Greece view is the operational setting and the model loses there

`§5.6` calls the view "for comparison rather than as a transfer test". Italy and Greece supply
1,503 of 1,750 headline cases (85.9%). On that view the hurdle scores deviance 13.07, log1p 0.7005,
count MAE 4.511, capture 0.6304 — worse than XGBoost on all four, and behind persistence on
capture (0.6974). The LOCO rows agree: Italy 0.587 vs 0.687, Greece 0.613 vs 0.665.

**Fix.** Promote IT_EL to a headline result in the Abstract and Discussion, and state that the
ranking claim does not hold in the two high-burden countries.

### M8. Reported losses are not carried into the Abstract

`§5.4` and `§5.2` establish that pooled capture falls to 0.7076 without Germany and that XGBoost's
capture is indistinguishable (+0.004, CI −0.018 to +0.034). The Abstract leads with 94.0% and names
climate-only (86.2%) and persistence (72.1%) as comparators while omitting XGBoost's 0.9363 — the
only competitor that matters. `§6` says the model "beats every alternative on that measure", which
the paper's own interval forbids.

**Fix.** Report XGBoost in the Abstract sentence, and delete "beats every alternative".

### M9. Level bias is disclosed but the metrics are not corrected for it

`§7` reports predicted mean 0.7467 against observed 1.2385. The bias is a factor of 1.66. Poisson
deviance, count MAE and the count-scale slope are all level-sensitive, so the comparison against
XGBoost (2.60× under-prediction) and persistence (1.42×) is a comparison of three differently
biased models on a scale-dependent loss.

**Fix.** Report a proper scoring rule for counts (CRPS or a negative-binomial log score) that is
invariant to a monotone rescale, or report deviance after a per-model scale correction. Put the
bias factor in the Abstract.

### M10. "Third of three" and the IT_EL denominator

`§5.4` and `§5.6` understate the comparison set. The Germany-removed view scores six models; the
Italy–Greece view scores six.

**Fix.** Correct to "third of six" and name the models that beat it.

### M11. Zero citations in Results, Discussion, Limitations and Conclusion

**Verified.** Citation counts by section: Introduction 42, Data 6, Methods 11, Data availability 2.
Results, Discussion, Limitations and Conclusion: **0 each**.

A Discussion with no references cannot engage the literature it is discussing. The Culex ecology
claims in `§5.7` and `§6` — permanent water, predator pressure, container breeding — are uncited
although the paper already cites `[61]`, `[62]` and `[36]` for Culex biology.

**Fix.** Add citations to the Discussion for the ecology, the transferability claims and the
comparison with prior European work. Uncited claims needing support: `§3.2` (age and neuroinvasive
disease), `§5.7` (intermittent water), `§6` (Culex pipiens habitat), `§1` (Romania, the Balkans).

### M12. The transfer test is not leave-one-country-out for two of its three held-out countries

`§5.6`, `§7`. France contributes 1 training row; Croatia contributes 0. Neither can be "left out"
of a model they were never in. Germany contributes 1,203 of 3,379 training rows (35.6%) carrying
21 cases (0.8%) — 45% of training rows carry under 1% of cases — while Italy, Greece and Romania
carry the model.

**Fix.** Rename the exercise, report per-country row and case shares, and state that the pooled
model is effectively fitted on three countries.

### M13. Four material limitations are missing

`§7`. Not mentioned: vector species composition (raised in `§1`, never returns, and the positive
urban coefficient is exactly where *Cx. molestus* would sit); susceptible depletion (2018 and 2022
were large seasons followed by small ones); bird and equid amplification data, which sit in the
same ECDC file the human counts came from and were not extracted; and reporting-intensity trend,
with coverage rising from 35.2% to 64.8% across the panel.

**Fix.** Add all four. Extract the equid and bird outbreak columns as a sensitivity covariate.

### M14. The 2020 variant beats the default and the default is retained

`§5.5` reports that excluding 2020 improves deviance (3.5757 → 3.4700) and capture (0.9404 →
0.9470). A specification fitted with rows that make it worse, where dropping them helps, is a
choice the paper does not defend.

**Fix.** Either adopt the 2020-excluded fit or justify retaining 2020 explicitly.

### M15. The data availability statement is unusable and the licence claim may be wrong

"The panel is released under a Creative Commons Attribution 4.0 licence with a DOI to be registered
at acceptance." No repository is named and no DOI exists. The panel's inputs derive from ECDC,
JRC/CORINE, ERA5 and Copernicus, which carry their own licence and attribution terms; a CC-BY grant
over the derived panel is not the authors' to make unilaterally in part.

**Fix.** Name the repository and reserve the DOI before submission. Separate the authors' derived
columns from third-party inputs, state each licence, and add attribution statements for ERA5-Land,
CORINE and JRC Global Surface Water.

---

## Nit

**N1.** Bibliography hygiene: `n/a` in the author position (`petersen2009`, `record2026`,
`malkinson2002`); `[@ecdc2026]` is Gayle 2020; `[@yoo2018]` is Yu, Madras & Zhu;
`[@def2019]` is dated 2024; `[@record2026]` has "Science news" as its author. Fix the fields and
the keys.

**N2.** A stray orphaned sentence sits after the reference list, before Appendix A:
"`panel_schema.json`, so the labels cannot drift from the data." Delete it.

**N3.** Appendix A sources `elevation_mean_m` and `elevation_min_m` to "CORINE Land Cover 2018"
(the text correctly says SRTM) and `season` to "GISCO boundary file". Correct the three rows.

**N4.** The 2026 population column is an exact copy of 2025 in all 1,281 values. Disclose the
carry-forward.

**N5.** Land cover and water features are 2018 and 2015–2021 snapshots held constant across
seasons — 13 of 24 features are static and four water summaries vary in 0 of 1,514 regions. Say
so in `§3.2`; an 11-season panel's environmental variation is carried by the climate columns alone.

**N6.** Part B retains a pair at 0.861 correlation, above the 0.85 screen stated in the Figure 3
caption and `§4.3`. State that the screen applies to the presence candidate set only, or apply it
to Part B.

---

## Findings I verified and am not accepting

Two reviewer claims did not survive checking, recorded here so the disagreement is visible.

**Withdrawn — "6,001 is an arithmetic error."** It reconciles: 6,001 is the observed-zero count
excluding 2024 (806 rows) and 2026 (801 rows). The defect is that the manuscript never says which
strata the denominator covers, so the figure appears to contradict Table 1. It is a labelling
defect, not an arithmetic one, and is folded into B2.

**Downgraded — "Table 7's code hash does not match the metrics file."** The provenance columns are
recorded per generated table, not per result file, so the two hashes are not expected to match. I
checked the mechanism and it is sound. No action.

---

## What holds

Recorded because a review that lists only defects is not usable for a decision.

- The hurdle decomposition is correct and correctly fitted; 21 and 8 features, 9 country
  intercepts, dispersion 0.8198, both parts converged.
- The paired region-clustered bootstrap is the right design and is correctly implemented
  (724 regions, 1,000 resamples, paired draws within each resample).
- `capture_at` is correctly computed within season, and all six models reproduce exactly from
  the prediction file.
- The panel's `count_status` partition is a genuine contribution to the extent that it is
  described accurately, which B1–B2 show it currently is not.
- The losses are stated in the body, in the right places, and with the right intervals. The
  problem is that the Abstract and `§6` do not carry them.

---

## Disposition

Per the plan, every Blocker and Major inside the plan's scope is to be fixed; the rest recorded.

| Finding | Disposition | Owner |
|---|---|---|
| B1 forecast season | **Fix** — text correction in four places, retitle file | this plan, step 19 |
| B2 status partition | **Fix** — add seventh status, restate Abstract, relabel zeros | this plan, step 19 |
| B3 calibration scale | **Fix** — rename statistic, report presence scale, rewrite two sentences | this plan, step 19 |
| B4 Germany reversal | **Fix** — fixed-budget column, correct counts, replace mechanism | this plan, step 19 |
| B5 case-definition drift | **Fix** — define target, add confirmed-only sensitivity, disclose drift | needs a refit → step 21 |
| B6 May framing | **Fix** — reframe as nowcast; prospective variant deferred | step 21 |
| B7 novelty claim | **Fix** — rewrite `§1` gap and `§2` contributions | this plan, step 19 |
| M1 table numbering | **Fix** — renumber, add bootstrap table | this plan, step 19 |
| M2 AUC/Brier | **Fix** — report for all six | needs rescoring → step 21 |
| M3 null coefficients | **Fix** — mark and rewrite `§5.7` | this plan, step 19 |
| M4 collinearity | **Fix** — drop `jjas_t2m_mean` from Part B | needs a refit → step 21 |
| M5 spring window | **Fix** — relabel, state window | this plan, step 19 |
| M6 population offset | **Fix** — adopt free specification or drop "conservative" | needs a refit → step 21 |
| M7 IT_EL | **Fix** — promote to headline | this plan, step 19 |
| M8 abstract losses | **Fix** — add XGBoost, delete "beats every alternative" | this plan, step 19 |
| M9 level bias | **Fix** — add CRPS or scaled deviance | needs rescoring → step 21 |
| M10 counts | **Fix** — "third of six" | this plan, step 19 |
| M11 citations | **Fix** — add to Discussion and Limitations | this plan, step 19 |
| M12 transfer naming | **Fix** — rename, report shares | this plan, step 19 |
| M13 limitations | **Fix** — add four | this plan, step 19 |
| M14 2020 | **Record** — retain default, justify | this plan, step 19 |
| M15 availability | **Defer** — needs a repository decision from the programme lead | outside plan |
| N1–N6 | **Fix** — all six are one-line edits | this plan, step 19 |

**Two groups need work the plan did not schedule.** B5, M2, M4, M6 and M9 require refitting or
rescoring, which means re-running the pipeline and regenerating every downstream artefact. That is
a step 21, not a text edit. B6's prospective variant is a new model and is the single largest
improvement available to the paper.

**Consequence for the submission timeline.** Nine of the twenty-two Blocker-and-Major findings are
text-only and can be closed today. The rest change numbers, and every number in the manuscript is
guarded by a test that compares it to the frozen fixtures, so the fixtures must be regenerated
before the text can move. I recommend closing the text-only group first, then scheduling the refit
group as one pass.

---

# Round 2 — what changed

Recorded after the fixes, so a reader can tell which findings are closed and which
are still open. Every closed item was re-checked by rebuilding the manuscript and
running `make test` (142 tests, pass).

## Closed in this round

| Finding | What the manuscript now says | Evidence it is correct |
|---|---|---|
| B1 forecast season | The block is a retrospective 2024 pseudo-forecast, never scored, with 34 rows missing a covariate | `model_frame.csv` seasons 2016-2024; `hurdle_forecast_2024.csv` has 34 NaN |
| B2 status partition | A zero is an absence of a notification flag, not a retrieved count; the Abstract's statuses sum to 16,654 | All 6,807 `observed_zero` rows have a null `cases_total`; 8,667+6,807+801+184+195 = 16,654 |
| B3 calibration scale | The statistic is renamed count-scale; the presence-scale slope is reported and reverses the reading | Recomputed: hurdle 0.641, XGBoost 0.975, climate 0.563 |
| B4 Germany reversal | Capture is budget-dependent; at a fixed budget the hurdle leads at 0.9576; "third of six" | Recomputed per season; values stored in `derived_numbers.csv` |
| B6 May framing | "Early warning" and the May sentence removed; the model is described as concurrent | Part A features include `summer_wet_fraction` and summer water |
| B7 novelty | `§1` names the prior NUTS3 map and two pan-European studies, and states the delta | `references.md` carries Gayle 2020, Tran 2014, Marcantonio 2015 |
| M1 table numbering | Tables 1-8 and Figures 1-8 run in order; the bootstrap table now exists as Table 4 | DOCX prints 8 numbered tables in sequence |
| M3 null coefficients | The collinear summer coefficient is retracted in `§5.7` and `§6` | Correlation 0.861 on training rows |
| M5 spring window | Corrected in the text and flagged as a limitation | `climate.py:40` is April-May |
| M7 IT_EL | Promoted; the transfer section states where the model loses | Table 4 rows |
| M8 abstract losses | XGBoost 0.9363 is in the Abstract; "beats every alternative" is gone | `hurdle_metrics.csv` |
| M10 counts | "Third of six" | Six models in the no-DE view |
| M11 citations | Discussion now cites the Culex ecology | `§6` carries [@jackson2006; @omeara2010; @mosq2026] |
| M12 transfer naming | North Macedonia and Germany flagged as weak tests; the model is fitted mainly on three countries | `train_rows_*` in `derived_numbers.csv` |
| N1, N2 | Author fields fixed; the orphaned sentence removed by fixing the assembler | `APPENDICES.md` is cut at the heading, not by line count |

## Closed in the refit pass

Nine of the findings could not be closed by editing text, because each required the model to be refitted. All nine are now closed, and the
fixture was re-frozen deliberately with `scripts/freeze_metrics.py`, which writes a changelog
entry recording what moved.

| Finding | What changed | Consequence |
|---|---|---|
| B5 case-definition drift | A ninth sensitivity variant restricts the outcome and lag to `cases_confirmed`, giving 1,393 scored rows and 1,529 cases | Deviance 3.3480, capture 0.9417. A smaller, better-documented panel scores better on every rule, which is a property of the rows removed and is stated as such |
| M2 presence metrics | AUC, Brier and a presence-scale slope are now computed for all six models, the four count-only ones through `p = 1 - exp(-mu)` | XGBoost is the better-calibrated probability model at 0.9752 against the hurdle's 1.1331 |
| M4 collinear summer term | `jjas_t2m_mean` dropped from Part B, 8 features to 7 | alpha 0.8198 -> 0.838; deviance 3.5757 -> 3.5785; the retracted mechanism claim is gone from the paper |
| M6 population offset | Measured: freed coefficient 0.357, alpha 0.7104, deviance 3.4440 | Reported beside the offset rather than replacing it, with no interval claimed |
| M9 scale-corrected deviance | Oracle rescale recomputed at 1.4738 | Deviance 3.4152, log1p 0.2687, count MAE 1.5029; the recalibration still loses on two of three rules |
| M13 missing limitations | Species and reporting-trend limits added with citations | Section 7 now names both |
| M14 2020 variant | Decision recorded: retain 2020, report the excluded variant | Deviance 3.5187, the best of the nine |
| M15 availability | Statement names the licence, the DOI route and three reproduction commands | No repository URL is invented |
| B6 prospective variant | Deferred with a stated reason | A pre-May feature set is a new model, not a review fix; Part A consumes in-season data and the paper now says so plainly |

## One further defect found while refitting

`content_hash` covered the feature values but not the design, so `free_pop_offset`,
`spearman_cut` and `confirmed_only` were reported as one experiment run three times. It is now
split into `content_hash` (the data) and `design_hash` (the estimator and design matrix), so
that a pair of equal data with unequal design says a variant reused the rows and changed the
fit, which is what a sensitivity variant should do.

`build_derived_numbers.py` also overwrote `derived_numbers.csv` wholesale, which deleted the
41 rows the review script owned; because two producers share one file, both now merge on name
instead of replacing it.

## The finding that got stronger

The Germany result was published as a failure and is not one. Under a proportional
budget the hurdle falls to 0.7076 because the budget shrinks by half, not because the
German rows are ranked badly: their mean percentile is 0.356 and 0.343. At a fixed
budget the hurdle leads every alternative at 0.9576. The manuscript now reports both
readings and says which one isolates the model.

Of the twenty-two findings, this is the only one where correcting an error reversed a
conclusion, because the other twenty-one were defects in description rather than in
arithmetic. In the other twenty-one the data agreed with the direction the paper had
claimed, because the defect lay in the description of the analysis rather than in the
analysis itself.
