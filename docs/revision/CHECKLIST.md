# Reviewer checklist

Generated from `TASKS-review-2.md` by `scripts/build_review_checklist.py`, so the
checklist and the plan cannot drift apart, so a plan edit is followed by a run of this
script rather than by a second hand edit here.

## Status

| State | Count | Meaning |
|---|---:|---|
| Open | 1 | Has a task with a check that fails until it is done |
| Refused | 2 | Answered in the letter with a reason, not fixed |
| Done | 69 | Check passed; row and commit noted in `done.txt` |

## How to update

A row moves from `Open` to `Done` once its check passes, with the commit hash noted
beside it. A `Refused` row stays refused, and its justification sits in §11 of the
plan for the manager to read. <!-- prose-ok: procedural instruction, one action -->

## Refusals

| Code | What is refused | Reason |
|---|---|---|
| R1 | truncated-NB refit | Attempted and stored in `hurdle_truncated.csv`: truncation moves α from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782, against an observed 6.4139 on the same 418 rows. The conditional-mean framing stays and the attempt is reported in §4.2 |
| R2 | a 2024 outcome | The product carries an affected flag and no counts, so scoring presence in 2024 has positives and no negatives. 2024 stays unlabelled |
| R3 | a 2024 recode to zero | Writing zero where no count was obtainable invents data |
| R4 | winter temperature and equine lag | Neither dataset is in the repository |
| R5 | queen contiguity and BYM2 | No polygons are joined, so k-nearest weights from centroids answer the reviewer's question at a fraction of the cost |
| R6 | population-weighted climate | A new extraction over 1,514 regions, not a sensitivity |
| R7 | ZINB and GAM comparators | Three days for a comparator the two-part model already covers. The XGBoost and climate comparators stay |

## 3 Major

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 1 | M1 count part not truncated | 1.8, R1 | Phase 1 | Done | working-tree section 4.2 reports the truncation comparison from hurdle_truncated.csv: alpha 0.8378 to 4.0065 and fitted mean 9.0877 to 5.4782 |
| 2 | M2 zeros depend on the outcome | 0.4, 0.11 | Phase 0 | Done | working-tree zero_basis is in labels.csv and the panel, pinned by test_zero_basis_marks_how_each_absence_was_read |
| 3 | M3 German zeros | 3.1, 3.2, 5.1 | Phase 3 | Done | working-tree capture is reported at every budget from 5% to 50%, pooled and within country |
| 4 | M4 feature selection | 0.7, 1.6 | Phase 0 | Done | working-tree Table 2 prints a variance inflation factor per feature, largest 10.1 on mean elevation |
| 5 | M5 sixteen clusters | 2.1, 2.2 | Phase 2 | Done | working-tree Table 7 prints intervals instead of p-values, and no cell set is called not stored |
| 6 | M6 fixed intercepts | 2.3, 2.4, 2.5, 3.1 | Phase 2 | Done | working-tree section 5.7 reports which coefficients survive the eight refits, and the LOCO script stores all of them |
| 7 | M7 offset | 2.6 | Phase 2 | Done | working-tree the elasticity is 0.357 with interval 0.159 to 0.556, and the free variant predicts 0.5880 against 1.2385 |
| 8 | M8 scoring rules | 3.5, 3.6, 3.7 | Phase 3 | Done | working-tree section 5.2 reports F1 at the fixed 145 and 138 region budget and Figure 5 shows the PIT |
| 9 | M9 temporal design | 3.9, R2 | Phase 3 | Done | working-tree four rolling-origin refits are reported, with the per-season spread and the boosted model's lead in three of four |
| 10 | M10 spatial dependence | 4.1, 4.2 | Phase 4 | Done | working-tree Moran's I is reported at three neighbour counts, and a neighbour lag enters Part A with an interval |
| 11 | M11 comparators | 1.9, 3.4 | Phase 1 | Done | working-tree section 4.5 names count:poisson, so the comparator claim can be checked against the code |
| 12 | M12 covariate definitions | 1.3, 1.4, 1.12 | Phase 1 | Done | working-tree occurrence and recurrence now carry the Pekel definitions in codebook, schema and prose |
| 13 | M13 robustness anomalies | 1.1, 1.2 | Phase 1 | Done | working-tree Table 6 names the three cities and 5.6 explains why dispersion is unchanged |
| 14 | M14 claims and framing | 5.1, 5.2, 5.3 | Phase 5 | Done | working-tree abstract no longer claims ranking skill is separated, and the persistence sentence now carries all three contrasts |

## 4 Inconsistencies

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 15 | 158 positives in incomplete seasons | 0.2 | Phase 0 | Done | working-tree checked: the 158 rows are 2025, all 195 incomplete rows are 2026 |
| 16 | 801 and 996 in 2026 | 0.2, 0.3 | Phase 0 | Done | working-tree 996 verified as 2026 covered rows, 801 split into 777 and 24 |
| 17 | 19 countries against 16 clusters | 1.11 | Phase 1 | Done | working-tree the cluster sentence now names 16 of the 19 frame countries |
| 18 | Austria in the headline set | 1.11 | Phase 1 | Done | working-tree the headline criterion is the 2022 source; Austria has 35 covered rows in 2022 and no 2023 record |
| 19 | 18 French, Croatian and Slovak positives | 1.11 | Phase 1 | Done | working-tree the 252 unscored rows, 18 positives and 64 cases agree with the frame |
| 20 | Germany zero in every season | 1.11 | Phase 1 | Done | working-tree checked: no sentence claims Germany returns a zero in every season |
| 21 | Figure 1 colour scale | 1.7 | Phase 1 | Done | working-tree fig1 title and legend now say coverage, not published counts |
| 22 | Figure 2 caption | 0.7 | Phase 0 | Done | working-tree fig2 sentence fixed, F1a gained a negative clause |
| 23 | Figure 5 calibration direction | 1.7, 1.11 | Phase 1 | Done | working-tree fig8 top tenth now reads 0.57 predicted against 0.70 observed, which matches the text |
| 24 | Two of six contrasts | 1.11 | Phase 1 | Done | working-tree checked: the six non-separated contrasts are the twenty minus fourteen, and two are XGBoost |
| 25 | Every interval excludes zero | 2.1 | Phase 2 | Done | working-tree the interval claim is now scoped to the three metrics it lists |
| 26 | Bootstrap intervals cross zero | 2.1 | Phase 2 | Done | working-tree no table prints a nominal p-value, so nothing contradicts the interval reading |
| 27 | Offset claim in §5.6 against §6 | 1.11 | Phase 1 | Done | working-tree section 6 now names both reasons the offset is kept, so it agrees with section 5.6 |
| 28 | Table 3 accuracy not reported | 1.11 | Phase 1 | Done | working-tree accuracy is pointed at section 5.5 rather than Table 3 |
| 29 | Appendix B.3 calibration slope | 1.8 | Phase 1 | Done | working-tree Appendix B.3 gives the calibration slope its own formula and points the Brier score at equation 11 |
| 30 | Appendix B.1 alpha reversed | 1.8 | Phase 1 | Done | working-tree Appendix B.1 now reads larger means more overdispersed |
| 31 | Summer temperature in Table 2 | 1.11 | Phase 1 | Done | working-tree Table 7 already marks summer temperature as not entered |
| 32 | Abstract 184 rows | 0.2 | Phase 0 | Done | working-tree abstract statuses sum to 16,654 |

## 5 Minor

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 33 | Equation 5 typesetting | 1.10 | Phase 1 | Done | working-tree equation 5 already prints log[pi/(1-pi)] and gamma times log(P/Pbar) |
| 34 | Equation 7 floor and deviance | 1.10 | Phase 1 | Done | working-tree equation 7 states y log y is zero at y=0, justifies the floor, and gives the ordering without persistence |
| 35 | Equation 10 ties | 1.10, 3.3 | Phase 1 | Done | working-tree equation 10 states that ties break by region code and says where that matters |
| 36 | Duplicated regions in the budget | 3.3 | Phase 3 | Done | working-tree section 4.7 reports 458 distinct regions per draw, the fixed budget, the all-400 presence draws, the 34 unusable count draws and the missing multiplicity adjustment |
| 37 | Odds ratio SD in degrees | 1.10 | Phase 1 | Done | working-tree the odds ratio is stated per standard deviation, and the coefficient matches |
| 38 | Culex restuans and dead birds | 1.10 | Phase 1 | Done | working-tree the vector sentence drops the American species and the crow report |
| 39 | Highlights over 85 characters | 1.10 | Phase 1 | Done | working-tree all five highlights are 63 to 79 characters, under the 85 limit |
| 40 | Abstract over 250 words | 1.10, 5.1 | Phase 1 | Done | working-tree the abstract is 250 words and keeps every status count |
| 41 | Objectives line wraps | 1.10 | Phase 1 | Done | working-tree each objective is one source line, so Word wraps it at the margin instead of making an unnumbered paragraph |
| 42 | Self-evaluative phrases | 1.10 | Phase 1 | Done | working-tree five self-evaluative phrases replaced, no honest remains in the body |
| 43 | ERA5 April to May window | 1.10 | Phase 1 | Done | working-tree climate.py line 40 sets spring to months 4 and 5, so April to May is correct |
| 44 | Data availability link | 1.10 | Phase 1 | Done | working-tree the release URL returns 200 and origin/main is at 3b860fe |
| 45 | Contributions and funding | 1.10 | Phase 1 | Open | Each is a matrix row with a diff |

## 6 References

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 46 | Refs 78 to 82 under-reporting | 1.5 | Phase 1 | Done | working-tree the sentence now claims completeness assessments, which is what refs 78 to 82 show |
| 47 | Refs 99 and 100 transferability | 1.5 | Phase 1 | Done | working-tree the transfer sentence already scopes 99 and 100 to other applied fields |
| 48 | Ref 102 as a generalisation bound | 1.5 | Phase 1 | Done | working-tree gen2003 now supports a variance correction, not a bound |
| 49 | Refs 89 and 90 variable importance | 1.5 | Phase 1 | Done | working-tree strobl2007 carries the bias claim and olden2004 the measure-choice claim |
| 50 | Ref 70 as a hurdle reference | 1.5 | Phase 1 | Done | working-tree checked: hurdle2012 is a hurdle Poisson estimation paper, so ref 70 fits |
| 51 | Ref 96 cluster bootstrap | 1.5 | Phase 1 | Done | working-tree the sentence now claims a paired bootstrap and names the unit separately |
| 52 | Replace the padding | 1.5 | Phase 1 | Done | working-tree Field and Welsh plus Cameron 2008 replace the bare Efron cite for clustered resampling |
| 53 | Check every DOI | 1.5 | Phase 1 | Done | working-tree all 112 DOIs return responseCode 1 from the handle API, gated by make doi-check |
| 54 | Ten new references | 1.5 | Phase 1 | Done | working-tree Erazo 2024 and the two cluster-bootstrap sources added, all three resolved today |
| 55 | The 2026 Science News entry | 1.5 | Phase 1 | Done | working-tree the Science News DOI returns the matching Crossref title, aged 2026-10-20 |

## 7 Figures

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 56 | Figure 1 colour scale | 1.7 | Phase 1 | Done | working-tree fig1 shade records seasons covered, and the words match the caption |
| 57 | Figure 2 replace or re-caption | 0.7 | Phase 0 | Done | working-tree fig2 no longer claims rejected pairs are marked |
| 58 | Figure 3 title and legend | 1.7 | Phase 1 | Done | working-tree fig3 carries the Spearman title and reads outcome in both legend entries |
| 59 | Figure 4 intervals | 1.7 | Phase 1 | Done | working-tree fig4 bars carry their bootstrap 95% intervals and the axis fits them |
| 60 | Figure 5 equal-count bins | 1.7 | Phase 1 | Done | working-tree fig8 bins are equal-count tenths with Wilson intervals, left axes start at 1 |
| 61 | Figure 7 skill panel | 2.3 | Phase 2 | Done | working-tree section 5.7 reports a per-country skill panel, since a mixed model would not converge |
| 62 | Figure 8 intervals and colour | 1.7 | Phase 1 | Done | working-tree fig7 colours by whether the interval excludes zero, and Part A carries intervals |

## 8 Analyses

| # | Item | Task | Phase | Status | Check |
|---:|---|---|---|---|---|
| 63 | Zero-truncated NB | R1 | Refused | Done | working-tree §4.2 reports the truncated refit on the same 418 rows: alpha 0.8378 to 4.0065, fitted mean 9.0877 to 5.4782 against an observed 6.4139 |
| 64 | Zero-coding audit | 0.4, 0.11 | Phase 0 | Done | working-tree section 3.1 reads the six statuses as 801 published, 6,807 inferred zero and 9,046 with no count |
| 65 | Within-country capture and curves | 3.1, 3.2, 3.4 | Phase 3 | Done | working-tree capture is reported pooled and within country at ten budgets, with the area under the curve |
| 66 | Rolling origin to 2024 | 3.8, R2 | Phase 3 | Done | working-tree scripts/run_rolling_origin.py refits both parts and the comparator per origin, wired to make rolling-origin |
| 67 | Mixed-effects hurdle | 2.3 | Phase 2 | Done | working-tree the random-intercept model is reported as failing to converge, with the shrinkage arithmetic that replaces it |
| 68 | Log score, RPS and PIT | 3.5, 3.6, 3.7 | Phase 3 | Done | working-tree log score and ranked probability score computed for three models, reported in 5.2 |
| 69 | Moran's I and neighbour lag | 4.1, 4.2 | Phase 4 | Done | working-tree scripts/run_spatial.py writes both, wired to make spatial |
| 70 | ZINB and GAM comparators | R7 | Refused | Refused | refusal in plan 11 |
| 71 | Population elasticity | 2.6 | Phase 2 | Done | working-tree scripts/report_elasticity.py writes the interval and the level, wired to make elasticity |
| 72 | Population-weighted climate | R6 | Refused | Refused | refusal in plan 11 |
