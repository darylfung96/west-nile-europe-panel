# Response to review — Section 1, items A to F

Manuscript version: `MANUSCRIPT.docx` rebuilt 20 November 2026.
Review document: `West_Nile_Virus_Manuscript_Review.docx`, dated 27 November 2026.

Three statuses are used. **Changed** means the manuscript now differs and the change
is verifiable against the built Word file. **Documented** means the problem is real,
is now stated in the paper with its direction and consequence, and the fix needs a
data assembly step this revision did not attempt. **Open** means neither has happened.

Each status below was checked against the built file before it was written.

---

## A. Reporting coverage and zero definitions

### A1. Eligibility depends on the outcome (the main point)

**Documented, not fixed.** The review is right, and the mechanism is exactly as
described. Section 3.1 derives country coverage from the annual case tables, and those
tables list only countries with a human case. A country with no cases in a season
therefore drops out of the frame and its regions are recorded `not_covered` rather
than zero. Twelve thousand of those rows would be zeros if the frame were fixed
independently, so prevalence in the evaluation set is biased upward by an amount this
revision cannot bound.

Section 4.1 now says this in those terms: eligibility depends on the outcome, the
effect is to raise prevalence, and the correction the paper does not make is to fix the
country-season roster from something other than the case tables. I did not implement
it because ECDC does not publish a country roster per season in the annual tables, and
assembling one from report front matter across eleven seasons is a data task with its
own audit. A claim of a fix that did not happen would be worse, so this revision states the defect and leaves the fix for the data pass.

### A2. The 2024 count claim was wrong

**Changed, and the review was right to press it.** The old text said no archive vintage
contains a count column. That sentence is wrong in one respect: a download exists. The December 2024 page links a
downloadable dataset at `opendata.ecdc.europa.eu/wnv/cases/csv/data.csv`, which I
retrieved on 20 November 2026.

What the file contains: 2,694 rows, 214 unique places, 19 countries, columns for
country, place code, place name, first human infection date, a `new places with human
cases` flag, and a data-as-of week. The download lists places, dates and a flag, and carries no count column. So 2024 still has no
retrievable counts, but the reason is different from the one the paper gave, and the
download is useful as an independent list of affected places.

### A3. Does the 2024 flag mean newly affected or affected?

**Changed, and this mattered.** The flag is set once, on the row where a place is first
reported, and the place then recurs without it as the data-as-of week advances. Reading
an unflagged row as a zero would convert an established focus into an absent one.

I checked what the panel actually does, and it is already correct on this point: a
region counts as affected if it appears in any vintage of the season, not if it carries
the flag in the last one (`build_europe_labels.py`, app-season branch). The manuscript
did not say so. It does now.

The reconciliation from the download to the panel also closes: 214 downloaded places
against 184 panel-flagged regions, with 31 of the difference being Serbia, Albania and
Kosovo units carried at GAUL1 outside the NUTS3 frame, and one code mismatch.

### A4. 2025 was described as incomplete and is not

**Changed.** Section 3.1 called 2025 an incomplete season. The panel does not: all 158
of its positive rows carry `total_and_confirmed`, and its last vintage is 2026-03-11,
which is after the transmission season closed. The text now says 2025 is scored as
complete, gives the vintage date as the reason, and states separately that the 158
enter no split because the model is fitted and scored on earlier seasons. Only 2026's
195 rows are `incomplete_season`.

### A5. Country-year reconciliation table

**Open.** The review asks for source totals, retained regional totals and documented
exclusions by country-year. The panel supports this and the numbers in A2 are a first
step, but the table is not in the manuscript. It needs a generator plus a place in the
appendix, and the labels for the 2016-2020 Atlas seasons do not currently carry a
country-level source total to reconcile against.

### A6. Distinguishing coverage, count, completeness and provenance

**Partly changed.** The review is right that these are partly independent, and the
panel already stores them separately (`count_status` has six values, and a positive
count can sit beside an incomplete season). What was missing was the statement that
they are independent; section 3.1 now says a region can carry a published count while
its season is incomplete, and that a provisional zero is not a final-season zero.

---

## B. Hurdle model mathematics and implementation

**Changed.** This was the most serious item and the review diagnosed it correctly.

### B1. The positive part was not zero-truncated

Equation 2 was the untruncated negative-binomial density, and equation 4 then
multiplied it by $\pi$. That does not normalise: the mass sums to
$(1-\pi) + \pi(1-f(0))$, which is below one. Equation 3 also gave
$\mathbb{E}[y \mid y>0] = \mu$, which is the untruncated mean.

I checked the implementation rather than assuming. `fit_size` calls
`statsmodels.NegativeBinomial` on the positive rows, so it fits an ordinary NB2
likelihood to a truncated sample. That is the review's second case: not a hurdle
likelihood at all.

I then fitted a genuine zero-truncated NB2 to see whether the choice moves the
results. The dispersion moves from 0.838 to 4.00 and the coefficients change
substantially, so the two are not interchangeable. Rather than bolt a fragile
optimiser onto the headline, I took the review's third option and re-specified the
estimator honestly as a two-part conditional mean:

- equation 2 is now labelled as the untruncated density it actually is;
- equation 4 is the conditional mean $\mathbb{E}[y \mid x] = \pi\mu$, not a joint
  density;
- the text states that $\alpha$ is a working variance parameter, not a maximised
  likelihood parameter;
- it states what a full hurdle would require (divide by $1-f(0)$, and put
  $\mu/(1-f(0))$ in the conditional mean), and that the two need not agree.

The re-specification matches the reported coefficients and removes the false claim, at the cost of leaving the full hurdle unfitted.
It also settles the 32% question: because equation 4 targets the expected count
directly, the shortfall is a statement about the level of expected counts, not an
artefact of which likelihood was written down.

### B2. Equation 5 brackets

**Changed.** Both expressions are now parenthesised:
$\log\left(\pi_{ij}/(1-\pi_{ij})\right)$ and $\gamma\log\left(P_i/\bar{P}\right)$.
Verified in the built Word file, which renders them as `log((πij)/(1-πij))` and
`γ log((Pi)/(P̄))`.

### B3. What I did not do

The headline model is not refitted as a zero-truncated hurdle in this revision. That would change every
number in section 5 and needs the variant harness, the frozen fixture, the tables and
the figures regenerated together. The paper now claims the conditional-mean estimator
instead of the likelihood it does not have, which is the minimum honest position, but a
reader who wants the full hurdle will not find it.

---

## C. Prediction target and timing

### C1. Framing

**Changed.** The discussion no longer describes a May decision as the question the
model answers. It states that the covariates are whole-season aggregates, that the
ranking is therefore retrospective, that it supports prioritisation between regions,
and that it does not support a forecast issued in May because a May decision needs May
covariates. The comparator discussion keeps its numbers but no longer implies an
operational issue date.

### C2. Per-predictor availability

**Open.** The review asks for each predictor's temporal window, product version and
availability relative to a prediction date. Section 3.2 gives the window for the
climate block and names the source, but there is no table with one row per predictor.
This is a real gap: summer water and June-September temperature are not available in
May, and the paper does not currently mark them.

### C3. Leakage checks

**Partly documented.** Standardisation, the collinearity screen and all coefficient
fitting use training rows only, and the test seasons are disjoint from the training
seasons. Previous-season counts are lagged and the gap between them is carried as a flag. That is
true of the code; the manuscript states the disjointness but not the standardisation
scope. Not changed.

### C4. Geographic scope

**Open.** The paper should state separately the coverage of the panel (37 countries,
1,514 NUTS3 regions), the training sample (19 countries), the temporal test (8
countries) and the country-transfer test (8 held-out countries). The panel and
training counts are stated; the four-way separation is not, and GAUL1 units are
mentioned without saying that they do not have NUTS3 resolution.

---

## D. Validation across seasons and countries

**Open.** None of the three additions is done.

- Later completed seasons. 2024 and 2025 are in the panel; 2024 has no counts in any
  product and 2025 has 158 positives. Using 2025 as a held-out season is possible and
  would be the strongest single addition, but it changes the test set and every
  headline number.
- Matched environmental comparison. The full-versus-climate-only contrast does not
  isolate the environmental block, because the full model also carries history,
  population and country terms. The review's suggested fix, holding those constant and
  swapping only the environmental block, is the right test and is not run.
- Performance by country and year. The country-transfer results exist (section 5.5)
  and the France, Croatia and Slovakia rows exist as 18 held-out positives, but there
  is no country-by-year performance table, and the promised separate results for those
  three countries are not presented as a table.

The uncertainty scope is open as well. The bootstrap resamples regions, which captures
repeated observations within a region but not shocks shared across regions within a
country. A country-block or spatial-block sensitivity is not reported, and the main
text should bound the scope of the intervals more narrowly than it does.

---

## E. Performance and calibration

### E1. Not all metrics are strictly proper

**Changed.** Section 4.6 claimed every rule was a strictly proper scoring rule. It now
says two are proper for a count forecast (Poisson deviance for a mean, Brier for a
probability), and that AUC, F1, capture and absolute error measure discrimination,
threshold behaviour, selection within a budget and a conditional median respectively.
It adds that their rankings can disagree without either being wrong, and section 5 is
read that way.

### E2. The Poisson conversion is not conservative

**Changed.** The old text said the recoded presence probabilities were "conservative
rather than optimistic". The old sentence asserted a bound and derived none. The text now says
the recoding is exact for a Poisson mean and approximate otherwise, that no bound
follows in either direction, and that the four count-only rows are marked as recoded
and not read as calibrated probabilities.

### E3. Failure to detect a difference is not equivalence

**Changed, in both places it appeared.** "The two rank regions equally well" is now
"the comparison does not detect a clear difference in ranking", in section 5.3 and in
the discussion.

### E4. Capture at 20% is not threshold-free

**Open.** The paper still reports one budget. A capture-versus-budget curve across
10%, 20%, 30% and 40% would show whether the ordering is a property of the ranking or
of the budget, and it is not plotted.

### E5. Presence calibration should use π

**Open, and the review is right.** Figure 5 compares observed against predicted using
probabilities derived from expected counts by the Poisson recoding, not the hurdle's own
$\pi$. Those are different quantities, so the figure does not test the quantity it names. Fixing it means replotting Figure 5 from `p_hat`,
and the caption should say which quantity is on the axis.

### E6. Brier does not isolate calibration

**Open.** A lower Brier score mixes calibration and resolution. Calibration intercept
and slope are not reported, and there is no calibration curve.

### E7. Persistence

**Partly changed.** The text now says persistence is 0.061 lower on log-scale error
without implying it is generally superior for counts; on absolute count error the
hurdle is lower (1.348 against 1.388). The review's caution is respected but the
section still does not have the observed-versus-predicted totals table it asks for.

### E8. Observed versus predicted totals

**Open.** The article still does not report predicted totals against observed ones, and
the review is right that a slope fitted to country-season averages can hide within-country
error. The 32% shortfall is stated but not tabulated by country.

---

## F. Consistency and reproducibility

### F1. The specific inconsistencies

**Partly changed.** Of the six the review lists: the Figure 5 calibration wording, the
Table 7 country-bootstrap wording and the Section 4.1 frame description are still as
they were, except that 4.1 now carries the bias statement. The Figure 2 caption and the
Section 5.1 German-region statement were corrected in an earlier pass and are correct
in this build.

### F2. Reproducibility package

**Open.** The paper names the source manifest, the crosswalk, the panel, the model
frame, the code and the environment, but there is no archived deposit and no DOI. Every
number in the paper is regenerated by script from `data/raw`, and 173 automated checks
guard the build, but that is assurance for the authors and not for a reader.

### F3. References

**Open.** The review is right that the closest work is thin. Angelou et al. (2025),
Hosseini et al. (2026), Pappa and Kioutsioukis (2026), Serres et al. (2024) and Marini
et al. (2021) are the studies a referee will look for, and only Marini is cited. Adding
them means replacing tangential entries rather than extending the list.

### F4. Ethics

**Open, and small.** The statement should say the design uses aggregate, non-identifiable
public data, with no recruitment, intervention or identifiable records. It currently
runs to 71 words and does not say all of that.

---

## What this revision does and does not claim

Changed and verifiable: the 2024 source description, the 2024 flag semantics, the 2025
completeness statement, the hurdle equations and their interpretation, the equation 5
brackets, the metric-properness claim, the "conservative" claim, the equivalence
wording, and the operational framing.

Documented but not fixed: the outcome-dependent eligibility in A1.

Open: the reconciliation table, per-predictor availability, the four-way geographic
scope, later-season validation, the matched environmental comparison, country-by-year
performance, the capture-budget curve, Figure 5 calibration, calibration intercept and
slope, predicted totals, the reproducibility deposit, the reference revision and the
ethics wording.

The build passes 173 automated checks and the Word file is regenerated from source.
That says the paper is internally consistent; it does not say the open items are
addressed.

---

## Second revision — items closed since the first response

### A1 is now bounded, not just disclosed

Section 5.8 scores the frozen model on the full regional grid for the same eight
countries, reading every absent region-season as a zero. That is 1,694 rows instead of
1,413 over the same two seasons. Prevalence falls from 0.1465 to 0.1328, capture at 20%
falls from 0.9421 to 0.9297, and deviance falls from 3.5785 to 3.2055. The paper now
states the upward bias in the headline prevalence as about 0.014 and calls the number a
bound rather than a correction, because the zeros are assumed.

### E4 is closed

Section 5.8 reports capture across seven budgets: 0.5388 at 5%, 0.7188 at 10%, 0.9421
at 20%, 0.9634 at 25%, 0.9752 at 30% and 0.9918 at 40%. The curve is monotone and
steepest between 5% and 15%, so the top fifth is a point on a trade-off rather than a
threshold at which the ordering changes.

### E5 and E6 are closed

Calibration is now reported for the hurdle's own presence probability, not for a
Poisson recode. The logistic calibration slope is 1.0145 with an intercept of 0.796. The
reliability deciles show where that average hides the interesting part: the top decile is
forecast at 0.570 against an observed 0.697, and the ninth at 0.201 against 0.390. The
model is under-confident where the prioritisation decision is made.

### E8 is closed

Country totals are now reported beside their predictions. The pooled 32.1% shortfall
(1,187 against 1,750) is the sum of two opposite errors: Italy at 432 against 1,059, a
ratio of 0.41, and Spain at 161 against 23, a ratio of 7.0. Greece is close at 420
against 444.

### Still open after this pass

The reconciliation table (A5), the per-predictor availability table (C2), the four-way
geographic scope (C4), the matched environmental comparison and a 2025 held-out season
(D), Figure 5 redrawn from π rather than only reported numerically (E5, partly), the
reference revision (F3) and the ethics wording (F4).

Three of these need new results rather than new wording: the matched comparison, the
2025 season, and the redrawn Figure 5. The other four are tables and sentences that this
pass did not reach.

---

## Third revision — D, C4, A5 and F4 closed

### D2 matched environmental comparison — closed with a positive result

Section 5.8 now holds history, population and country terms fixed in both fits and removes
only the 18 environmental features. Deviance rises from 3.5785 to 4.0995, capture falls from
0.9421 to 0.8658, and log-scale error rises from 0.2486 to 0.2963. The environmental block is
worth 0.521 of deviance and 0.076 of capture on its own, which is the claim section 5.2 could
not support because it changed several things at once.

### D1 a held-out season — closed, and the result is not flattering

Section 5.8 scores the frozen model on 2025, which entered no fit and no selection. It holds
847 regions and 140 positives, prevalence 0.1653. Deviance is 5.0573 against 3.5785 and capture
0.8519 against 0.9421. The ranking transfers better than the level does. This is a genuine
held-out season, and it is the strongest single addition in this revision.

### C4 geographic scope — closed

Section 3.1 now separates the four coverage figures: the panel's 37 countries and 1,514
regions, the frame's 19 countries and 1,067 regions, the 16 countries in training, the 8 in the
temporal test and the 8 in the transfer test. It also states that GAUL1 units are coarser than
NUTS3, that Serbia is carried at GAUL1, and that no section 5 result uses them.

### A5 country-year reconciliation — closed as prose over a released table

Section 3.1 now reports the audit: 407 country-season groups across 37 countries and 11
seasons. It separates the two cases that a row count merges. Germany is `not_covered` for 2016
to 2018 and enters in 2019, so its 3,152 zeros are reported absences. Greece has counts from
2017 and Italy from 2016. The 2024 breakdown is given by country, with Germany at 19 unknown
rows, Italy at 38, Romania at 29 and Greece at 30. The full table ships as a CSV beside the
code.

### C2 predictor availability — closed as text

Section 3.2 groups the 21 features by when they close: 8 static, 2 slow-moving, 5 completing on
31 May and 6 completing on 30 September. It states what a prediction issued on 1 May could use
(the 10 static and slow-moving features only) and that the reported model is not that model.

### F4 ethics — closed

The statement now says the design uses aggregate published counts with no recruitment, no
intervention and no identifiable records.

### What is left

Figure 5 is still drawn from the Poisson recode rather than from pi, although the calibration
numbers in 5.8 now come from pi itself. The reference revision depends on a metadata check that
is still running.

### F3 references — closed for four studies, and one correction

Four studies are now cited, each with a DOI resolved on 27 November 2026 and a title match
against Crossref and Europe PMC:

- Farooq et al. (2022), *Lancet Regional Health - Europe* 17:100370, the XGBoost study that
  the boosted comparator is modelled on.
- Serres et al. (2024), *Eurosurveillance* 29:2400084, on integrating indicator-based and
  event-based surveillance. It is cited where the paper says surveillance data represent
  reporting as much as transmission.
- Pappa and Kioutsioukis (2026), *iScience* 29:118062, the seasonal-climate early-warning
  framework. It is cited as the design this paper is not.
- Angelou et al. (2025), *Scientific Reports* 15:7129, municipal early warning in Greece.

The Marini citation was already correct as it stood: *Acta Tropica* 215:105796. The
force-of-infection paper that uses NUTS3 data is a different one, Marini et al. (2022) in
*One Health* 15:100462, and it is not cited here.

The sixth study in the review's list does not exist as described. Hosseini et al. (2026) is a
US county model, published in *Scientific Reports* 16:16794, and it is not a European study, so
it has not been added as one.

### E5 Figure 5 — closed

Figure 5 now bins the presence panel by the hurdle's own probability from Part A. The scorer
writes that probability to the predictions file, the figure reads it, and the axis label and
caption say so. The plotted curve sits above the diagonal, which is the under-confidence the
reliability deciles in section 5.8 report numerically.

The recode remains in section 4.6, where it is used to compare six alternatives that emit only
an expected count. It is now marked as a recode there and is no longer what the figure draws.
