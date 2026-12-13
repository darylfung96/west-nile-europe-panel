# What changed, item by item

Rows 1 to 72 follow the review's own numbering. Most entries name the file or script that made the change; where a fix was attempted and failed, the entry gives the attempt and what replaced it, and where an item was refused the entry gives the reason.

## Major items

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 1 | M1 count part not truncated | Done | §4.2 states that the count part is the untruncated negative binomial density and gives the reason: the estimate is a conditional mean, so truncation would change the estimand. `scripts/run_truncated_refit.py` fits both forms to the same 418 rows: α moves from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782 against an observed 6.4139, and §4.2 reports all four numbers. |
| 2 | M2 zeros depend on the outcome | Done | The panel carries a `zero_basis` label that records how each absence was read, and a test pins it. §3.3 states the direction of the remaining bias instead of asserting that none remains. |
| 3 | M3 German zeros drive the ranking | Done | Capture is now reported at ten budgets from 5% to 50%, pooled and within country, with the area under the curve. The advantage appears at 20% and reverses below 15%, so the paper says the advantage belongs to the operating point. |
| 4 | M4 feature selection | Done | Table 2 carries a variance inflation factor per feature, computed from the training design by pseudo-inverse of the correlation matrix; mean elevation is the largest at 10.1. |
| 5 | M5 sixteen clusters | Done | Table 7 prints country-bootstrap intervals and no p-value at all, and §4.3 explains that a nominal p at 16 clusters is the least trustworthy summary available. |
| 6 | M6 fixed country intercepts | Done | §5.7 reports the per-country skill panel (AUC 0.643 to 0.948) and the empirical-Bayes shrinkage weight (0.8847 to 0.9458). The random-intercept fit is reported as failing to converge, with the arithmetic that replaces it. |
| 7 | M7 offset | Done | The elasticity is reported with its interval, 0.357 (0.159 to 0.556), and the free variant's predicted level, 0.5880 against an observed 1.2385, so the offset has a measured cost rather than a preference. |
| 8 | M8 scoring rules | Done | Log score 0.6615 against 1.1100, ranked probability score 0.9260 against 0.9420, Figure 9 for the PIT, and F1 at the 145 and 138 region budget (0.5654 and 0.7036). |
| 9 | M9 temporal design | Done | Four rolling-origin refits replace the single split. Capture is 0.9367, 0.9353, 0.9405 and 0.9035, and XGBoost is ahead in three of four, which the paper states. |
| 10 | M10 spatial dependence | Done | Moran's I on the mean test residual is 0.2911 at six neighbours, 0.3196 and 0.2513 at four and eight, and a forecast-safe neighbour lag enters Part A at 0.6004 (0.1914 to 1.0094). |
| 11 | M11 comparators | Done | §4.5 names `count:poisson`, so the boosted comparator optimises a Poisson likelihood and the comparison is between two count likelihoods. The population-only baseline is not added; the letter says why. |
| 12 | M12 covariate definitions | Done | Occurrence is defined as the share of months with water and recurrence as the share of years the water returned, both region means over 2015-2021. The codebook, the schema and §3.1 now agree, citing Pekel et al. |
| 13 | M13 robustness anomalies | Done | Table 6 names the three coastal cities and §5.6 explains why dropping them leaves the dispersion unchanged. |
| 14 | M14 claims and framing | Done | The abstract no longer claims the ranking skill is separated from the boosted model, and the persistence comparison is reported as a win, a tie and a loss rather than one sentence. |

## Inconsistencies

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 15 | 158 positives in incomplete seasons | Done | Checked against the frame: the 158 positives are all in 2025, and every one of the 195 incomplete rows is 2026. The paper reports them separately from the 207 headline positives. |
| 16 | 801 and 996 | Done | Reconciled: 996 is the 2026 covered count, and 801 splits into 777 with a confirmed split and 24 with a total only. The six statuses sum to 16,654. |
| 17 | 19 countries against 16 clusters | Done | The cluster sentence now says 16 of the 19 frame countries, which is the number of clusters the fit actually has. |
| 18 | Austria in the headline set | Done | The headline criterion is the 2022 source. Austria has 35 rows in 2022 and none in 2023, which is why it enters and Slovakia does not. |
| 19 | 18 French, Croatian and Slovak positives | Done | The 252 unscored rows, 18 positives and 64 cases agree with the frame, and the paper reports them as unscored rather than as zeros. |
| 20 | Germany zero in every season | Done | Checked: no sentence claims Germany returns a zero in every season. The text says Germany published zeros, which is what the source does. |
| 21 | Figure 1 colour scale | Done | The title and legend now say seasons covered, not published counts, and the caption says shading records coverage rather than transmission. |
| 22 | Figure 2 caption | Done | The caption sentence was corrected and panel 1a gained the negative clause that explains what an empty cell means. |
| 23 | Figure 5 calibration direction | Done | The top tenth now reads 0.57 predicted against 0.70 observed, which matches the text and the direction the curve shows. |
| 24 | Two of six contrasts | Done | Checked: the six non-separated contrasts are the twenty minus the fourteen separated, and two of them are XGBoost. |
| 25 | Every interval excludes zero | Done | The claim is scoped to the three metrics it lists rather than to every interval in the paper. |
| 26 | Bootstrap intervals cross zero | Done | No table prints a nominal p-value any more, so nothing contradicts the interval reading. |
| 27 | Offset claim in 5.6 against 6 | Done | §6 now gives both reasons §5.6 gives for keeping the offset, the 32% shortfall against the freed variant's 53% and comparability with published models, so the two sections no longer disagree. |
| 28 | Table 3 accuracy not reported | Done | Accuracy is pointed at §5.5, where the baseline comparison lives, rather than being left to Table 3. |
| 29 | Appendix B.3 calibration slope | Done | The slope is defined by its own formula, $y = a + b\hat{y}$ on country-season means, and the Brier score now points at equation 11 instead of equation 7. |
| 30 | Appendix B.1 alpha reversed | Done | The symbol table states the parameterisation, Var = μ + αμ², so larger means more overdispersed is checkable rather than asserted. |
| 31 | Summer temperature in Table 2 | Done | Table 7 already marks summer temperature as not entered in Part B, which is the specification the paper describes. |
| 32 | Abstract 184 rows | Done | The abstract statuses sum to 16,654, and the 184 rows appear as affected with no obtainable count. |

## Minor items

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 33 | Equation 5 typesetting | Done | Equation 5 prints log[π/(1−π)] and γ·log(P/P̄), so the link and the offset are visible in the display. |
| 34 | Equation 7 floor and deviance | Done | Equation 7 states that y log y is zero at y = 0, justifies the floor, and gives the ordering without persistence (4.9684 against 3.5785). |
| 35 | Equation 10 ties | Done | Equation 10 states that ties break by region code and says where that matters, which is the country historic mean comparator. |
| 36 | Duplicated regions in the budget | Done | §4.7 reports 458 distinct regions per draw, the fixed budget, the 395 of 400 draws that converged and the absence of a multiplicity adjustment. |
| 37 | Odds ratio SD in degrees | Done | The odds ratio is stated per standard deviation of a standardised feature, so its unit is not degrees, and the coefficient matches the interval. |
| 38 | Culex restuans and dead birds | Done | The vector sentence drops the American species and the crow report, which do not support a European claim. |
| 39 | Highlights over 85 characters | Done | All five highlights are 63 to 79 characters. |
| 40 | Abstract over 250 words | Done | The abstract is 247 words and keeps every status count. |
| 41 | Objectives line wraps | Done | Each of the five objectives is now a single source line, so Word wraps it at the page margin. Previously every continuation line became its own unnumbered paragraph. |
| 42 | Self-evaluative phrases | Done | Five self-evaluative phrases were replaced and no instance of "honest" remains in the body. |
| 43 | ERA5 April to May window | Done | The extraction sets spring to months 4 and 5, so the paper's April to May is correct rather than an approximation. |
| 44 | Data availability link | Done | The release URL returns 200, and the statement points at the release files that exist in `data/release/`. |
| 45 | Contributions and funding | Open | Not changed. Funding and author contributions need the authors' own statements, and writing them here would invent a funder and a role. The checklist keeps both visible. |

## References

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 46 | Refs 78 to 82 under-reporting | Done | The sentence now claims completeness assessments, which is what those five sources show. |
| 47 | Refs 99 and 100 transferability | Done | The transfer sentence already scopes those two to other applied fields rather than to this panel. |
| 48 | Ref 102 as a generalisation bound | Done | gen2003 now supports a variance correction, not a bound, and the sentence says so. |
| 49 | Refs 89 and 90 variable importance | Done | strobl2007 carries the bias claim and olden2004 the measure-choice claim, each where it belongs. |
| 50 | Ref 70 as a hurdle reference | Done | Checked: hurdle2012 is a hurdle Poisson estimation paper, so the citation fits the sentence. |
| 51 | Ref 96 cluster bootstrap | Done | The sentence now claims a paired bootstrap and names the resampling unit separately. |
| 52 | Replace the padding | Done | Field and Welsh and Cameron 2008 replace the bare Efron citation for clustered resampling. |
| 53 | Check every DOI | Done | All 116 references carry a DOI and `make doi-check` resolves 116 of 116 against the handle API. |
| 54 | Ten new references | Done | Erazo 2024, Pekel 2016 and the two cluster-bootstrap sources were added, each resolved against Crossref before the ledger accepted it. |
| 55 | The 2026 Science News entry | Done | The DOI returns the matching Crossref title, and the entry is dated 2026-10-20. |

## Figures

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 56 | Figure 1 colour scale | Done | The shading records seasons covered and the legend says so, matching the caption. |
| 57 | Figure 2 replace or re-caption | Done | The caption no longer claims rejected pairs are marked, because they are not. |
| 58 | Figure 3 title and legend | Done | The figure carries the Spearman title and reads outcome in both legend entries. |
| 59 | Figure 4 intervals | Done | Every bar carries its bootstrap 95% interval and the axis is fitted to them. |
| 60 | Figure 5 equal-count bins | Done | The bins are equal-count tenths with Wilson intervals, and the left axes start at 1 so a zero stays plottable. |
| 61 | Figure 7 skill panel | Done | The per-country panel is a table in §5.7 rather than a figure, because the mixed model that would have produced the panel does not converge. |
| 62 | Figure 8 intervals and colour | Done | Bars are coloured by whether the interval excludes zero, and Part A carries its intervals. |

## Analyses

| # | Item | Status | What changed, and how |
|---|---|---|---|
| 63 | Zero-truncated NB | Refused | Attempted and stored in `hurdle_truncated.csv`. Truncation moves α from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782 against an observed 6.4139, so the level improves and the variance parameter moves by a factor of 4.8. §4.2 reports the attempt and keeps the untruncated form. |
| 64 | Zero-coding audit | Done | §3.1 reads the six statuses as three: 801 region-seasons with a published count, 6,807 with an inferred zero and 9,046 with no count at all. |
| 65 | Within-country capture and curves | Done | Capture is reported pooled and within country at ten budgets, with the area under the curve. |
| 66 | Rolling origin to 2024 | Done | Four origins are refit, 2020 to 2023. 2024 is excluded because the vintage carries no counts, which is refusal R2. |
| 67 | Mixed-effects hurdle | Done | The fit is reported as failing to converge, and the shrinkage arithmetic replaces it. |
| 68 | Log score, RPS and PIT | Done | Both scores and the PIT are computed for three models and reported in §5.2 with Figure 9. |
| 69 | Moran's I and neighbour lag | Done | Both are in §4.3, at three neighbour counts, with the lag carrying its interval. |
| 70 | ZINB and GAM comparators | Refused | Refused. A ZINB adds the zero/non-zero split the hurdle already has, and a GAM would answer a shape question the paper does not ask. Three more comparators would not change the comparison the paper makes. |
| 71 | Population elasticity | Done | The interval is 0.159 to 0.556 and the free variant's level is 0.5880 against 1.2385. |
| 72 | Population-weighted climate | Refused | Refused. It needs a new extraction over 1,514 regions, which is a different study rather than a sensitivity on the fitted model. |

## Totals

- Done: 68
- Open: 1
- Refused: 3
- Rows covered: 72
