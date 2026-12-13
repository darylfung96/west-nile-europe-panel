# Response to reviewer comment 3E: comparator definitions and calibration

## The comment

> Comparator definitions and calibration results need a consistency check. The initial
> full-versus-climate-only comparison changes history, population and country terms as
> well as environmental predictors. It therefore cannot isolate the environmental
> contribution. The manuscript already reports a matched environmental-block comparison
> later; that is the appropriate evidence to use. Similarly, the climate-only model is
> described as a two-part model but is scored as a Poisson distribution in the
> logarithmic-score comparison. Any claim based on that comparison must acknowledge the
> change in distributional assumptions. Other discrepancies include describing the
> "country mean" comparator both as a regional historical mean and as a country-level
> mean, and reporting the presence-calibration slope as 1.1331 in the main text but
> 1.0145 in Supplementary Note 2. The latter also reports an intercept of 0.796, so a
> slope near one alone cannot establish good calibration. These definitions and values
> should be reconciled against the existing outputs.

## The climate-only comparison

The reviewer is right that the contrast is not matched. The climate-only model drops the history,
population and country terms with the environmental ones, so the gap between it and the full model
carries all four changes. The Results sentence that attributed the gap to water, land cover and
demography is replaced:

> The gap to the climate-only model is not an environmental effect, because that model
> changes the history, population and country terms along with the environmental ones;
> the matched block comparison later in the Results isolates what the environment adds.

The matched comparison already in the Results is now the only evidence offered for the environmental
block. It holds the other three term groups fixed and removes eighteen features, and the block is
worth 0.521 of deviance and 0.076 of capture.

## The distributional assumption

The logarithmic-score comparison is not in the current manuscript. It was withdrawn with the
distributional analysis in response to comment 3A, and no claim rests on it.

One recoding remains, for AUC and the Brier score. The two hurdle variants emit a presence
probability; the four count-only models emit a mean, which is turned into a probability with
p = 1 - e^-y-hat. The Methods now say that the recoding assumes a Poisson mean, that it is exact
only when the count forecast is a Poisson mean, and that the four recoded rows are marked and not
read as calibrated probabilities. The climate-only hurdle is not recoded: it is scored on its own
probability.

## The country-mean comparator

The Methods described it as each region's historic mean, and the code computes a mean over the
country's training rows and assigns it to every region in that country. The definition follows the
code:

> Country mean assigns each country's mean training count to every region in it, testing
> whether the model beats a national average.

The table and figure labels already read "Country historic mean", which now matches.

## The calibration numbers

The two figures were both real, and they measure different things. 1.1331 is an ordinary
least-squares slope of observed presence on the forecast probability, on the 1,413 headline rows.
1.0145 is a logistic calibration slope of observed presence on the forecast logit, with an
intercept of 0.796. The manuscript quoted one and the supplement the other without saying so.

Both are now reported side by side in the Results and in Supplementary Note 2:

> On the probability scale, an ordinary least-squares slope of observed presence on the
> model's probability gives 1.1331 for the hurdle, 0.9752 for XGBoost and 1.0335 for the
> climate-only model, with 1.0 as perfect and the count-only values taken from the
> Poisson recode. On the logit scale, the logistic calibration slope for the hurdle is
> 1.0145 with an intercept of 0.796.

The intercept is the part the reviewer is right to insist on, and it is now interpreted in both
places:

> A slope near one with a positive intercept means the probabilities sit low: the fitted
> line implies an observed presence rate of about 0.69 where the model forecasts 0.5,
> and a slope alone would not establish calibration.

The reliability table supports the same reading: the highest decile is forecast at 0.570 and
observed at 0.697, so the model is under-confident where the prioritisation decision is made.

## Effect

- Three definitions corrected: the environmental contrast, the country-mean comparator and the
  recoding.
- Two calibration summaries reconciled, with the intercept added to the main text.
- The manuscript moves from 16,361 to 16,445 words; the abstract stays at 199.
