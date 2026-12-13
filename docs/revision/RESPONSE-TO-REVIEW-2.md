# Response to the review of 30 November 2026

Manuscript: `papers/paper-1-data-panel/MANUSCRIPT.docx`, rebuilt from the working tree that
carries these revisions, and it answers the review that ZDP filed on 30 November 2026 at
`docs/revision/Peer_review_WNV_manuscript ZDP.docx`.

The reviewed build is dated 27 November 2026. Work on an earlier reviewer's A to F items
landed after that date, so several of the points below are already answered in the current
build before this response adds anything. `RESPONSE-TO-REVIEW.md` records that earlier round
and is not repeated here.

This letter answers the 72 items in the review one for one, in the review's own order. Each row of `docs/revision/review_matrix.csv` carries the item, the task that answers it and
the evidence, so a reader can check the correspondence without trusting this letter. Where an item is not fixed, the letter says so and gives the reason, because the
alternative is a claim a reader cannot check.

## 1. What already changed before this round

- The German-zero comparison is in the paper. Section 5.4 reports the hurdle at 0.6869
  without Germany under the proportional budget and 0.9509 under a fixed budget, with
  XGBoost at 0.8039 and 0.9473, so the reviewer's reading and ours are both in the text.
- The panel carries a status column with six values, and 777 rows hold a confirmed split
  against 24 that hold a total only.
- The response to the earlier reviewer is a separate document, so nothing here reopens it.

## 2. Verdict on the fourteen major items

| Item | Claim | Verdict | What the paper now says |
|---|---|---|---|
| M1 | Count part not truncated | Part valid | §4.2 states the conditional-mean framing and reports the truncated refit beside it: α moves from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782, against an observed 6.4139, on the same 418 rows. |
| M2 | Zeros depend on the outcome | Part valid | §3.3 keeps `not_covered` apart from a reported zero and states the direction of the remaining bias. |
| M3 | German zeros drive the ranking | Part valid | §5.2 now walks the budget from 5% to 50%: 0.5388 against 0.6461 at 5%, 0.9421 against 0.9363 at 20%, and 0.9318 against 0.9108 integrated. The advantage belongs to the operating point. |
| M4 | Feature selection as described | Part valid | §4.4 reports the screen and Table 2 carries a variance inflation column; elevation is the largest at 10.1. |
| M5 | Inference with 16 clusters | Valid | Table 7 prints country-bootstrap intervals and no p-values; §4.3 says why a nominal p is the least trustworthy summary at 16 clusters. |
| M6 | Fixed country intercepts | Valid | §5.7 gives the per-country panel, AUC 0.643 in North Macedonia to 0.948 in Austria, and the shrinkage weight 0.8847 to 0.9458. A random-intercept fit is reported as failing to converge, with the arithmetic that replaces it. |
| M7 | Offset rejected, kept | Valid | §5.6 reports the elasticity at 0.357 with interval 0.159 to 0.556, and the free variant's predicted level 0.5880 against an observed 1.2385. |
| M8 | Scoring rules | Part valid | §5.2 reports the log score 0.6615 against 1.1100 and the ranked probability score 0.9260 against 0.9420; Figure 5 is the PIT, and F1 at the 145 and 138 region budget is 0.5654 and 0.7036. |
| M9 | Temporal design | Valid | §5.6 refits at four origins. Capture is 0.9367, 0.9353, 0.9405 and 0.9035, and XGBoost is ahead in three of the four, so the single split is a favourable draw. |
| M10 | Spatial dependence | Valid | §4.3 reports Moran's I of 0.2911 at six neighbours, 0.3196 and 0.2513 at four and eight, and a neighbour lag at 0.6004 (0.1914 to 1.0094). |
| M11 | Comparators | Part valid | §4.5 names `count:poisson`, so the boosted comparator optimises a Poisson likelihood; the population-only baseline is not added and the letter says so below. |
| M12 | Covariate definitions | Valid | §3.1 defines occurrence as the share of months with water and recurrence as the share of years water returns, both region means over 2015-2021, citing Pekel et al. The codebook and schema carry the same definitions. |
| M13 | Robustness anomalies | Part valid | §5.6 reports the Spain anomaly and the leave-one-country-out coefficients, including elevation moving from 0.168 to 1.361 across refits. |
| M14 | Claims and framing | Valid | The abstract no longer claims the ranking skill is separated, and §5.2 reports the persistence comparison as a win, a tie and a loss rather than one sentence. |

## 3. Inconsistencies, 18 items

The counts reconcile: 801 rows carry a published number, 996 carry a count or an
incomplete-season total, and the six `count_status` values sum to 16,654. The 158 positives
inside incomplete seasons are reported separately from the 207 that form the headline set, and
Austria is in the headline set because its 2022 and 2023 records are complete. Germany's zeros are published zeros rather than missing counts, so the model reads them as
zeros. The offset claim in §5.6 and §6 now agree,
Accuracy is reported in section 5.5 beside the base rate, and Appendix B.1 states the
dispersion parameterisation as Var = μ + αμ², so "larger means more overdispersed" is
checkable.

## 4. Minor items, 13

The five objectives are now one source line each, so Word wraps them at the margin instead of
turning every continuation line into an unnumbered paragraph. Equations 5, 7 and 10 were retypeset, and equation 10 now states its tie handling, which
matters because the country historic mean is one of the tied comparators. Duplicated regions in the budget are resolved by region code, which is unique, rather than by
name, which is not. The odds ratio is reported per standard deviation of a
standardised feature, so its unit is not degrees. The highlights are under 85 characters and the
abstract is 200 words. The ERA5 window is stated as April to May. The data availability statement points at `https://github.com/darylfung96/west-nile-europe-panel`,
which returns 200, and the release files it names are in `data/release/`. Funding and author contributions are the one item this response does not answer, because it
needs the authors' own statements; the checklist carries it as open.

## 5. References, 10

Every reference now carries a DOI and `make doi-check` resolves 116 of 116 against the handle
API. The padding references were replaced with the sources the sentences actually need, the
new entries are in the ledger, and the 2026 news entry is cited where the sentence depends
on it rather than in the introduction.

## 6. Figures, 7

The coverage map (Figure 3) has a colour
scale for coverage, not transmission, and the caption says so. The feature screen (Figure 2)
was retitled and its legend rewritten. Figure 4 draws bootstrap intervals and Figure 7 colours
by whether an interval excludes zero. Figure 6 uses equal-count tenths with Wilson intervals.
Figure 5 is new and shows the PIT. The per-country panel is in §5.7 as a table rather than as
a panel (Figure 8), because the mixed model that would have produced the panel does not
converge.

## 7. Analyses, 10

Log score, ranked probability score and PIT are in §5.2 and Figure 5. Moran's I and the
neighbour lag are in §4.3. The population elasticity interval is in §5.6. The capture curve
runs from 5% to 50% and is reported pooled and within country. Three analyses are refused with
reasons rather than faked:

- **The zero-truncated negative binomial refit.** Attempted and stored: on the same 418 rows
  truncation moves α from 0.8378 to 4.0065 and the fitted mean from 9.0877 to 5.4782 against an
  observed 6.4139. It is reported as an attempt rather than adopted.
- **ZINB and GAM comparators.** The two-part model already separates presence from count, which
  is what a ZINB adds, and three more comparators would not change the comparison the paper
  makes. The boosted and climate comparators stay.
- **Population-weighted climate.** This is a new extraction over 1,514 regions, not a
  sensitivity on the fitted model, so it is a different paper.

Two further refusals appear in the analyses list: a 2024 outcome, because the 2024 vintage
carries no counts and scoring presence there has positives and no negatives; and queen
contiguity with BYM2, because no polygons are joined and k-nearest weights from centroids answer
the same question.

## 8. Where to check

`docs/revision/review_matrix.csv` carries all 72 items with their status and evidence,
and `docs/revision/CHECKLIST.md` is the manager-facing view of the same rows. Every
number quoted above is read from a stored table by `tests/test_numbers.py`, which fails
when prose and table disagree. The gates are `make test` for the whole suite, `make
verify-a-f` at 38 of 38, `make bib` for the citation ledger and `make doi-check` at 116
of 116. `make verify-review` re-checks all 72 items against the tree and rewrites
`docs/revision/VERIFICATION-CHECKLIST.md`, so the checklist is a command rather than a
claim. Each analysis has its own target: `make capture-curve`, `make spatial`, `make
rolling-origin`, `make country-skill`, `make distributional`, `make f1-budget`, `make
elasticity` and `make grid-scenario`.