# Tasks for the review of 30 November 2026, revision 3

Reviewer: ZDP, `docs/revision/Peer_review_WNV_manuscript ZDP.docx` (30 November 2026). Target
journal: *Scientific Reports*. The reviewer read the 27 November build.

Revision 3 answers both goldfish rounds. Round 2 found three things: 19 items with no task,
24 of 59 checks that could not fail, and no rebuild path after the Phase 0 recode. Each is
fixed below, and §12 maps all 72 items to a task or a refusal.

## 0. Inventory

| Section | Items | Rows in §12 |
|---|---:|---|
| §3 Major issues | 14 | 72 |
| §4 Inconsistencies | 18 | |
| §5 Minor issues | 13 | |
| §6 References | 10 | |
| §7 Figures | 7 | |
| §8 Additional analyses | 10 | |

## 1. Verdict on the fourteen major items

| Item | Claim | Verdict | Tasks |
|---|---|---|---|
| M1 | Count part not truncated | Part valid | 1.8, R1 |
| M2 | Zeros depend on the outcome | Part valid | 0.4, 0.11 |
| M3 | German zeros drive the ranking | Part valid | 3.1, 3.2, 5.1 |
| M4 | Feature selection as described | Part valid | 0.7, 1.6 |
| M5 | Inference with 16 clusters | Valid | 2.1, 2.2 |
| M6 | Fixed country intercepts | Valid | 2.3, 2.4, 3.1 |
| M7 | Offset rejected, kept | Valid | 2.6 |
| M8 | Scoring rules | Part valid | 3.5, 3.6, 3.7 |
| M9 | Temporal design | Valid | 3.8, R2 |
| M10 | Spatial dependence | Valid | 4.1, 4.2 |
| M11 | Comparators | Part valid | 1.9, 3.4 |
| M12 | Covariate definitions | Valid | 1.3, 1.4, 1.12 |
| M13 | Robustness anomalies | Part valid | 1.1, 1.2 |
| M14 | Claims and framing | Valid | 5.1, 5.2, 5.3 |

## 2. The M3 numbers, and the definition they depend on

Both definitions below come from `metrics.capture_at` on
`data/interim/europe/results/count-model/hurdle_predictions.csv`, with the paper's budget of
145 for 2022 and 138 for 2023. The pooled and no-Germany columns reproduce Table 3 and §5.4.

| Model | Pooled | No DE proportional | No DE fixed | Italy + Greece | Macro AUC |
|---|---:|---:|---:|---:|---:|
| Two-part | 0.9421 | 0.6869 | 0.9509 | 0.6209 | 0.771 |
| XGBoost | 0.9363 | 0.8039 | 0.9473 | 0.7684 | 0.793 |
| Climate only | 0.8676 | 0.5131 | 0.8755 | 0.4079 | 0.722 |
| Persistence | 0.7208 | 0.7166 | 0.7750 | 0.6974 | 0.601 |

The within-country capture column is the definition the paper must state, and it flips the
ranking depending on which one is chosen:

| Definition | Two-part | XGBoost |
|---|---:|---:|
| Mean over the 16 country-seasons | 0.704 | 0.654 |
| Pooled within country | 0.656 | 0.689 |

Round 2 could not reproduce the first column because the document never named the definition,
and under the second the reviewer's reading holds. Task 3.1 reports both, so the claim becomes
"leads on one definition and trails on the other" rather than a win.

## 3. Goals, non-goals and risks

**Goal.** A resubmission in which every headline number sits on a stated estimand, and every
reviewer point has a task or a refusal.

**Non-goals.** A truncated-NB refit, a BYM2 spatial model, population-weighted climate,
ZINB and GAM comparators. Reasons in §11.

**Risks.**

| Risk | Effect | Mitigation |
|---|---|---|
| `zero_basis` changes the model frame | `data_hash` moves and every fit is stale | 0.11 refits before Phase 1 |
| k-nearest weights stand in for contiguity | Moran's I is approximate | stated in §6 as k-NN, not queen |
| partial pooling cannot be fitted in Python | M6 answer is a comparison only | 2.3 names the fallback |
| scope creep into Phase 4 | the letter slips | Phase 4 closes until Phase 3 passes |

## 4. Phase 0: freeze, gates and repairs (2 days)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 0.1 | Open the letter with what already changed | new `docs/revision/RESPONSE-TO-REVIEW-2.md` | Name build `3b860fe`, and keep the A to F letter at its own path for the earlier reviewer | The opening names the commit and the reviewer |
| 0.2 | Correct the 801 and 184 sentences | `MANUSCRIPT.md` §5.6 and abstract | 777 confirmed, 24 total-only, 184 no-count; 777 + 24 = 801 | 777, 24, 184 and 801 each have a row in `derived_numbers.csv` |
| 0.3 | Correct the 996 sentence | `MANUSCRIPT.md` §3.1 | 996 is covered rows for 2026, not positives; 801 + 195 = 996 | No sentence equates 996 with positives |
| 0.4 | Add `zero_basis` | `scripts/build_europe_labels.py`, then `panel_2016_2026.csv` | Map the six statuses: published = total_and_confirmed; inferred = observed_zero, total_only; none = the other three | `test_europe_panel.py` asserts all three values exist |
| 0.5 | Keep the lag zero fill | `frame.py:45` unchanged | `first_season` already marks the 909 filled rows, so no NaN enters the design | `test_europe_panel.py` counts 909 |
| 0.6 | Build the 72-row matrix | new `docs/revision/review_matrix.csv` | Transcribe §12; one row per item | 72 rows, no empty task column |
| 0.7 | Fix the Figure 2 sentence | `MANUSCRIPT.md:491` and `assemble_manuscript.py:140` | Replace "with the rejected pairs marked" in body and caption | `verify_a_to_f.py` F1a fails if "rejected pairs marked" appears |
| 0.8 | Fix the §4.1 roster sentence | `MANUSCRIPT.md:350` and `:357` | Delete "which this paper does not make" and point to §5.8 | No sentence denies the roster frame |
| 0.9 | Fix the nine-points sentence | `MANUSCRIPT.md:975` | Replace with 1.4 points, 0.1465 to 0.1328 | `derived_numbers.csv` has a row for 1.4 points |
| 0.10 | Add the gates that can run today | `Makefile` | `review-matrix`, `review-check` and `revision-checks` exist now; `wild-cluster`, `rolling-origin` and `spatial` arrive with tasks 2.2, 3.8 and 4.1 | `make review-check` and `make revision-checks` exit 0 |
| 0.11 | Refit after the recode | `Makefile` | `make hurdle numbers sensitivity manuscript` | `run_score.load()` no longer exits 3 |

## 5. Phase 1: corrections (3 days)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 1.1 | Rename the coastal variant in the reader-facing label | `build_manuscript_tables.py:288` and `:299` | Display "Three cities dropped" and meaning "Drop Bremerhaven, Ceuta and Melilla"; the internal key stays, because renaming it changes `code_hash` and forces a refit for a token no reader sees | Table 6 rows 288 and 299 carry the new label |
| 1.2 | Explain the identical dispersion | `MANUSCRIPT.md` §5.6 prose | Part B fits positive rows and none of the three had one; cite 418 and the design hash | §5.6 quotes 418 from `hurdle_sensitivity.csv` |
| 1.3 | Correct the source strings | `scripts/build_europe_release.py` `SOURCE`, `figurelabels.py` | NDVI to MODIS, elevation to SRTM, water strings to their true sense | `panel_schema.json` regenerated and diffed |
| 1.4 | Correct the GSW definitions | `figurelabels.py`, `MANUSCRIPT.md` §3.2 | Occurrence and recurrence defined once | Figure 2 labels read "Water present in most years", matching §3.2 |
| 1.5 | Repair the reference list | `references.md` | Replace the eleven padding entries, cite Field and Welsh for the cluster bootstrap, resolve every DOI offline | `make bib` passes, no network in `make test` |
| 1.6 | Add VIFs | new `scripts/run_vif.py` | VIF on the fitted design, untransformed, since that is what `hurdle.py` fits | One table, §4.4 cites it |
| 1.7 | Fix the seven figure notes | `build_paper1_figures.py` for 1 and 3, `build_manuscript_figures.py` for 4, 5, 7, 8 | Captions for 1, 3, 8; intervals on 4 and 8; regenerate 5 and 7 | Rows 56 to 62 each carry a diff |
| 1.8 | Fix Appendix B | `build_appendices.py:48` and `:82` | "larger means more overdispersed"; calibration slope reported with its own formula | Appendix matches §4.2 |
| 1.9 | Correct the XGBoost claim | `MANUSCRIPT.md` §4.5 | `count:poisson` optimises a Poisson likelihood | §4.5 says `count:poisson` optimises a Poisson likelihood |
| 1.10 | Eleven one-line minors | `MANUSCRIPT.md`, `TABLES.md` builder | Equation 5, equation 7 floor and deviance, equation 10 ties, OR SD in °C, Culex paragraph, highlights to 85 characters, objectives rewrapped, self-evaluative phrases cut by a quarter | Each is a matrix row with a diff |
| 1.11 | Fix the nine text contradictions | `MANUSCRIPT.md` §4.1, §5.1, §5.3, §5.6, §5.7, Table 3 | 19 countries against 16 clusters, the Austria sentence, the German-zero sentence, the two-of-six caption, the interval claim, the accuracy claim, the summer-temperature claim | Rows 17 to 20, 23, 24, 27, 28 and 31 each carry a diff |
| 1.12 | Define the case and the window | `MANUSCRIPT.md` §3.3 and §6 | One case definition, one statement of the 1984–2021 window, one sentence on MAUP | Text exists, matrix rows 5 and 17 |

## 6. Phase 2: inference (3 days)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 2.1 | Drop nominal p-values | `build_manuscript_tables.py:324` | Keep coefficient and interval, add the interval columns from the bootstrap file | Table 7 has no p column and has two interval columns |
| 2.2 | Wild cluster bootstrap | `scripts/bootstrap_coefficients.py` | Keep 16 clusters, reweight scores with Webb weights, 999 draws; the `CC__j` relabel is not reused | Trace file lists 999 draws and 0 failures |
| 2.3 | Mixed-effects comparison | new `scripts/run_mixed_hurdle.py` | Part A GLMM only, country random intercept, `BinomialBayesMixedGLM`; the truncated-NB branch is dropped | The table names the family and says Part A only |
| 2.4 | Store leave-one-country-out coefficients | `scripts/run_loco.py` | Write all 24 fits, not only metrics | 24 rows with coefficients |
| 2.5 | Spain anomaly | `scripts/run_revision_checks.py` | Predicted over observed where observed > 0, per season | `revision_checks.json` stores three region codes under `spain` |
| 2.6 | Population elasticity interval | `MANUSCRIPT.md` §5.7, `derived_numbers.csv` | Report the interval or state that it is not stored and why | §5.7 no longer says "no interval" |

## 7. Phase 3: evaluation (4 days)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 3.1 | Within-country and macro metrics | `metrics.py` `capture_at` | Opt-in `detail=False` keyword returning the per-group series, so the float contract holds | Both definitions in the table, six call sites unchanged |
| 3.2 | Capture curves | `run_revision_checks.py` | Extend `BUDGETS` to 0.05–0.50 by 0.05, add the area under the curve | `capture_curve` has ten budgets from 0.05 to 0.50 |
| 3.3 | Tie rule | `metrics.py` and `MANUSCRIPT.md` §4.6 | Record that `nlargest` breaks ties by row order and that callers pass frame order; add a 100-draw random-tie run with a seed | The range is stored in the revision JSON |
| 3.4 | Population-only baseline | `src/wnv/models/run_score.py` | Add `population_only` as pooled training rate times population | Table 4 has a `population_only` row |
| 3.5 | Log score and RPS | `metrics.py` | Predictive pmf must sum to one, so the count part is truncated at zero and renormalised; state which alpha each model uses | Scores stored, models listed |
| 3.6 | PIT | `metrics.py`, `build_manuscript_figures.py` | Randomised PIT, seed fixed | `EXPECTED_FIGURES` is 9 and the docx has nine figures |
| 3.7 | F1 at a region budget | `metrics.py` | New `f1_at_budget`, since `f1_at` is threshold-based | `test_metrics.py` has four `F1BudgetTests` cases |
| 3.8 | Rolling origin | new `scripts/run_rolling_origin.py` | Refit both parts per origin; comparators refit too | Three origins, per-season spread stored |
| 3.9 | Recalibration | `run_rolling_origin.py` | Scale factor from past seasons only | §5.6 states the scale is estimated on past seasons only |

## 8. Phase 4: predictors (2 days, closed until Phase 3 passes)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 4.1 | Moran's I | new `scripts/run_spatial.py` | k-nearest weights from the centroids in `regions.csv`, k = 6, with a sensitivity at 4 and 8 | Stored for Part A and Part B residuals |
| 4.2 | Neighbour-lag predictor | `run_spatial.py` | Lagged mean of neighbours' cases, same weights | Every coefficient carries a bootstrap interval |
| 4.3 | Position against Erazo and Watts | `MANUSCRIPT.md` §6 | Two verified references | `make bib` exits 0 with both entries |

## 9. Phase 5: framing and response (2 days)

| ID | Change | Where (owner file) | Method | Check |
|---|---|---|---|---|
| 5.1 | Rewrite the abstract around the split | `MANUSCRIPT.md` abstract | Quote 0.704 against 0.654 and 0.771 against 0.793 | The abstract quotes 0.704, 0.654, 0.771 and 0.793 |
| 5.2 | Fix the fixed-budget claim | `MANUSCRIPT.md` §5.2 | Quote 0.9509 beside 0.6869, not one alone | §5.2 contains both 0.9509 and 0.6869 |
| 5.3 | Define "useful" | `MANUSCRIPT.md` §2 | Name persistence and the climate-only model as the baselines | §2 names persistence and the climate-only model |
| 5.4 | Complete the letter by hand | `RESPONSE-TO-REVIEW.md` | One section per matrix row, citing `review_matrix.csv` | 72 rows answered, no generator |
| 5.5 | Run every gate | `Makefile` | `test`, `verify-a-f`, `review-check`, `revision-checks`, `hurdle`, `numbers`, `manuscript`, then the three later gates | All green in one run |

## 10. Schedule

| Phase | Days | Depends on |
|---|---:|---|
| 0 freeze, gates and repairs | 2 | none |
| 1 corrections | 3 | 0 |
| 2 inference | 3 | 0 |
| 3 evaluation | 4 | 0, and 5.1 needs 3.1 |
| 4 predictors | 2 | 3 |
| 5 framing and response | 2 | 1, 2, 3 |

Sixteen days including Phase 4, fourteen without it, and the refit in 0.11 is the gate that
makes every later number traceable.

## 11. Refusals

- **R1, truncated-NB refit.** Attempted and stored in `hurdle_truncated.csv`: truncation moves
  α from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782, against an observed 6.4139
  on the same 418 rows. The conditional-mean framing stays and the attempt is reported in §4.2.
- **R2, a 2024 outcome.** The product carries an affected flag and no counts, so scoring
  presence in 2024 has positives and no negatives. 2024 stays unlabelled.
- **R3, a 2024 recode to zero.** Writing zero where no count was obtainable invents data.
- **R4, winter temperature and equine lag.** Neither dataset is in the repository.
- **R5, queen contiguity and BYM2.** No polygons are joined, so k-nearest weights from centroids answer the
  reviewer's question at a fraction of the cost.
- **R6, population-weighted climate.** A new extraction over 1,514 regions, not a sensitivity.
- **R7, ZINB and GAM comparators.** Three days for a comparator the two-part model already covers. The
  XGBoost and climate comparators stay.

## 12. The 72-row matrix

§3, the fourteen major items.

| # | Item | Task |
|---|---|---|
| 1 | M1 count part not truncated | 1.8, R1 |
| 2 | M2 zeros depend on the outcome | 0.4, 0.11 |
| 3 | M3 German zeros | 3.1, 3.2, 5.1 |
| 4 | M4 feature selection | 0.7, 1.6 |
| 5 | M5 sixteen clusters | 2.1, 2.2 |
| 6 | M6 fixed intercepts | 2.3, 2.4, 2.5, 3.1 |
| 7 | M7 offset | 2.6 |
| 8 | M8 scoring rules | 3.5, 3.6, 3.7 |
| 9 | M9 temporal design | 3.9, R2 |
| 10 | M10 spatial dependence | 4.1, 4.2 |
| 11 | M11 comparators | 1.9, 3.4 |
| 12 | M12 covariate definitions | 1.3, 1.4, 1.12 |
| 13 | M13 robustness anomalies | 1.1, 1.2 |
| 14 | M14 claims and framing | 5.1, 5.2, 5.3 |

§4, the eighteen inconsistencies.

| # | Item | Task |
|---|---|---|
| 15 | 158 positives in incomplete seasons | 0.2 |
| 16 | 801 and 996 in 2026 | 0.2, 0.3 |
| 17 | 19 countries against 16 clusters | 1.11 |
| 18 | Austria in the headline set | 1.11 |
| 19 | 18 French, Croatian and Slovak positives | 1.11 |
| 20 | Germany zero in every season | 1.11 |
| 21 | Figure 1 colour scale | 1.7 |
| 22 | Figure 2 caption | 0.7 |
| 23 | Figure 5 calibration direction | 1.7, 1.11 |
| 24 | Two of six contrasts | 1.11 |
| 25 | Every interval excludes zero | 2.1 |
| 26 | Bootstrap intervals cross zero | 2.1 |
| 27 | Offset claim in §5.6 against §6 | 1.11 |
| 28 | Table 3 accuracy not reported | 1.11 |
| 29 | Appendix B.3 calibration slope | 1.8 |
| 30 | Appendix B.1 alpha reversed | 1.8 |
| 31 | Summer temperature in Table 2 | 1.11 |
| 32 | Abstract 184 rows | 0.2 |

§5, the thirteen minor points.

| # | Item | Task |
|---|---|---|
| 33 | Equation 5 typesetting | 1.10 |
| 34 | Equation 7 floor and deviance | 1.10 |
| 35 | Equation 10 ties | 1.10, 3.3 |
| 36 | Duplicated regions in the budget | 3.3 |
| 37 | Odds ratio SD in degrees | 1.10 |
| 38 | Culex restuans and dead birds | 1.10 |
| 39 | Highlights over 85 characters | 1.10 |
| 40 | Abstract over 250 words | 1.10, 5.1 |
| 41 | Objectives line wraps | 1.10 |
| 42 | Self-evaluative phrases | 1.10 |
| 43 | ERA5 April to May window | 1.10 |
| 44 | Data availability link | 1.10 |
| 45 | Contributions and funding | 1.10 |

§6, the ten reference items.

| # | Item | Task |
|---|---|---|
| 46 | Refs 78 to 82 under-reporting | 1.5 |
| 47 | Refs 99 and 100 transferability | 1.5 |
| 48 | Ref 102 as a generalisation bound | 1.5 |
| 49 | Refs 89 and 90 variable importance | 1.5 |
| 50 | Ref 70 as a hurdle reference | 1.5 |
| 51 | Ref 96 cluster bootstrap | 1.5 |
| 52 | Replace the padding | 1.5 |
| 53 | Check every DOI | 1.5 |
| 54 | Ten new references | 1.5 |
| 55 | The 2026 Science News entry | 1.5 |

§7, the seven figure notes.

| # | Item | Task |
|---|---|---|
| 56 | Figure 1 colour scale | 1.7 |
| 57 | Figure 2 replace or re-caption | 0.7 |
| 58 | Figure 3 title and legend | 1.7 |
| 59 | Figure 4 intervals | 1.7 |
| 60 | Figure 5 equal-count bins | 1.7 |
| 61 | Figure 7 skill panel | 2.3 |
| 62 | Figure 8 intervals and colour | 1.7 |

§8, the ten additional analyses.

| # | Item | Task |
|---|---|---|
| 63 | Zero-truncated NB | R1 |
| 64 | Zero-coding audit | 0.4, 0.11 |
| 65 | Within-country capture and curves | 3.1, 3.2, 3.4 |
| 66 | Rolling origin to 2024 | 3.8, R2 |
| 67 | Mixed-effects hurdle | 2.3 |
| 68 | Log score, RPS and PIT | 3.5, 3.6, 3.7 |
| 69 | Moran's I and neighbour lag | 4.1, 4.2 |
| 70 | ZINB and GAM comparators | R7 |
| 71 | Population elasticity | 2.6 |
| 72 | Population-weighted climate | R6 |
