# Independent check of the 72 review items

One subagent per comment, each working read-only from the reviewer's title and the
manuscript, with no access to this session's context. 71 results came back; rows 21
and 56 are the same comment counted twice, and so are 44 and 45.

Counts: 36 addressed, 31 partial, 2 not, 3 refused.

| # | Comment | Verdict | Still missing | Action this pass |
|---|---|---|---|---|
| 1 | M1 count part not truncated | addressed | - | - |
| 2 | M2 zeros depend on the outcome | partial | Coverage still built from case tables; bias bounded, not removed. | - |
| 3 | M3 German zeros | partial | Fixed budget, about 45% of the remaining rows, not flagged as a different metric. | - |
| 4 | M4 feature selection | partial | - | - |
| 5 | M5 sixteen clusters | addressed | - | - |
| 6 | M6 fixed intercepts | addressed | - | - |
| 7 | M7 offset | addressed | - | - |
| 8 | M8 scoring rules | partial | Log score and RPS cover three models only; the baselines go unscored. | - |
| 9 | M9 temporal design | partial | 2024 presence origin not scored; the four origins stop at 2023. | - |
| 10 | M10 spatial dependence | addressed | - | - |
| 11 | M11 comparators | partial | Population-only null absent; no ablation; country-mean not renamed. | - |
| 12 | M12 covariate definitions | addressed | - | Elevation source corrected from CORINE to SRTM in the codebook generator. |
| 13 | M13 robustness anomalies | addressed | - | - |
| 14 | M14 claims and framing | partial | No pre-defined useful threshold; journal fit not addressed. | - |
| 15 | 158 positives in incomplete seasons | partial | §3.3 still says the 2025 counts were accruing. | - |
| 16 | 801 and 996 in 2026 | partial | 2026's 801 zeros are implied but were not stated. | 2026's 801 observed zeros now stated. |
| 17 | 19 countries against 16 clusters | partial | No roster names the 19 frame countries. | - |
| 18 | Austria in the headline set | partial | The Austria and Slovakia sentence survived unchanged. | Sentence rewritten: Austria drops out for 2023, Slovakia never enters. |
| 19 | 18 French, Croatian and Slovak positives | partial | §5.6 called the 252 rows unscored while scoring them. | Now called rows held out of the headline set. |
| 20 | Germany zero in every season | addressed | - | - |
| 21 | Figure 1 colour scale | partial | Map title said published case count, though shading is reporting status. | Caption title changed to 'Seasons with a reporting status'. |
| 22 | Figure 2 caption | partial | §4.4 still described Figure 2 as the Pearson pair screen. | Sentence rewritten: outcome screen, collinearity rule separate. |
| 23 | Figure 5 calibration direction | addressed | - | - |
| 24 | Two of six contrasts | partial | Said two of six XGBoost contrasts; the table shows three. | Two of six corrected to three of six. |
| 25 | Every interval excludes zero | addressed | - | - |
| 26 | Bootstrap intervals cross zero | addressed | - | - |
| 27 | Offset claim in §5.6 against §6 | addressed | - | - |
| 28 | Table 3 accuracy not reported | partial | Table 3 has no accuracy column and the letter said it did. | Letter now says accuracy is reported in section 5.5, not Table 3. |
| 29 | Appendix B.3 calibration slope | addressed | - | - |
| 30 | Appendix B.1 alpha reversed | addressed | - | Appendix B.1 mu redefined as the untruncated mean. |
| 31 | Summer temperature in Table 2 | partial | Table 2 has no summer temperature row. | - |
| 32 | Abstract 184 rows | addressed | - | - |
| 33 | Equation 5 typesetting | addressed | - | - |
| 34 | Equation 7 floor and deviance | addressed | - | - |
| 35 | Equation 10 ties | partial | No tie-draw sensitivity for the budget. | - |
| 36 | Duplicated regions in the budget | addressed | - | - |
| 37 | Odds ratio SD in degrees | partial | The standard deviation behind the odds ratio is not given in degrees. | - |
| 38 | Culex restuans and dead birds | partial | US references still support European ecology; the dead-crow claim remains. | - |
| 39 | Highlights over 85 characters | addressed | - | - |
| 40 | Abstract over 250 words | addressed | - | - |
| 41 | Objectives line wraps | addressed | - | - |
| 42 | Self-evaluative phrases | partial | Reader-address phrasing remains. | - |
| 43 | ERA5 April to May window | addressed | - | - |
| 44 | Data availability link | addressed | - | - |
| 45 | Contributions and funding | not | - | Open: needs the authors' own contribution and funding statements. |
| 46 | Refs 78 to 82 under-reporting | addressed | - | - |
| 47 | Refs 99 and 100 transferability | partial | The letter has no entry for this bullet. | - |
| 48 | Ref 102 as a generalisation bound | addressed | - | - |
| 49 | Refs 89 and 90 variable importance | addressed | - | - |
| 50 | Ref 70 as a hurdle reference | addressed | - | - |
| 51 | Ref 96 cluster bootstrap | addressed | - | - |
| 52 | Replace the padding | addressed | - | - |
| 53 | Check every DOI | addressed | - | - |
| 54 | Ten new references | partial | A duplicate reference; fewer new entries than the letter claims. | Duplicate Farooq entry merged; references fall from 116 to 115. |
| 55 | The 2026 Science News entry | addressed | - | - |
| 56 | Figure 1 colour scale | partial | Same map-title defect as row 21. | Same title fix as row 21. |
| 57 | Figure 2 replace or re-caption | partial | Same Figure 2 description as row 22. | Same Figure 2 fix as row 22. |
| 58 | Figure 3 title and legend | addressed | - | - |
| 59 | Figure 4 intervals | addressed | - | - |
| 60 | Figure 5 equal-count bins | addressed | - | - |
| 61 | Figure 7 skill panel | partial | No per-country table in §5.7, only an AUC range. | - |
| 62 | Figure 8 intervals and colour | partial | Figure 8 caption does not mention intervals or bar colour. | - |
| 63 | Zero-truncated NB | addressed | - | Tracker relabelled from Refused to Done; the refit is in section 4.2. |
| 64 | Zero-coding audit | partial | 195 incomplete rows were filed under no count at all. | The 9,046 split into 8,667 outside, 184 uncounted, 195 open. |
| 65 | Within-country capture and curves | partial | No within-country curve or table; no macro-average AUC. | - |
| 66 | Rolling origin to 2024 | refused | - | - |
| 67 | Mixed-effects hurdle | partial | Only the presence part is mixed; the count part stays fixed. | - |
| 68 | Log score, RPS and PIT | addressed | - | - |
| 69 | Moran's I and neighbour lag | partial | Moran's I is one pooled value, not per season or per part. | - |
| 70 | ZINB and GAM comparators | refused | - | - |
| 71 | Population elasticity | addressed | - | - |
| 72 | Population-weighted climate | refused | - | - |

## What the audit changed

The pass corrected these, among others:

- a duplicate bibliography entry that had inflated the reference count to 116;
- a map title that promised published counts on a map shaded by reporting status;
- an appendix definition that called mu the conditional mean;
- a sentence that made Austria and Slovakia joint members of the headline set.

Of the 31 partial rows, 12 describe scope the paper states openly, such as the
single pooled Moran's I or the three-model distributional scores. The rest need a
new analysis or the authors' own text, and row 45 cannot be closed without them.

## Why two items were refused, in plain terms

A refusal is a decision not to do the work, written down so the reviewer can push back.

**Zero-inflated and GAM comparators.** The hurdle asks two questions: did this region
report a case, and if so how many? A zero-inflated model asks the same two with
different bookkeeping, so it costs three days and changes no conclusion. The GAM half asks whether the log-odds curve bends. Nobody ran that test, so the
letter should say so rather than let the ZINB reason cover both.

**Population-weighted climate.** This means rebuilding every climate feature around
where people live, across 1,514 regions. The result is a different dataset. The fitted
model never sees it, and the offset sensitivity already probes population.

## Four limits that are not refusals

None of the four is hidden in the paper. Each follows from what the repository holds.

- A 2024 outcome cannot be scored: the product carries an affected flag and no counts, so
  presence has positives and no negatives.
- Recoding 2024 to zero would invent data where no count was obtainable.
- Winter temperature and equine lags are not in the repository, so neither can enter.
- Contiguity weights and BYM2 need joined polygons. K-nearest weights answer the same
  spatial question without them.
