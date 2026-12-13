# Response to reviewer comment 3D: ranking claims and their uncertainty

## The comment

> Claims about ranking performance and uncertainty need tightening. The observed capture
> values of 94.2% and 93.6% for the two-part model and XGBoost are close, but the
> interval for their difference includes zero. This supports saying that the comparison
> did not detect a clear difference at the specified 20% selection budget. It does not
> establish equivalence or justify "no worse than" as a general claim. The existing
> results also show that XGBoost performs better at smaller budgets and in several
> country or temporal comparisons. Consequently, "wins on region ranking" is too broad.
> Capture at 20% is a budget-specific measure; the statement that it evaluates every
> possible cutoff, like AUC, should be corrected. The Germany analysis should retain
> both budget definitions as different evaluation questions. However, the confidence
> interval from the original pooled comparison cannot establish uncertainty for the
> Germany-excluded, fixed-budget comparison. Unless a matching interval already exists,
> that comparison should be described using its point estimates only. The 32% aggregate
> underprediction and poorer performance in major outbreak settings should remain
> visible. These findings define the method's practical limits.

## The capture comparison

The difference at the 20% budget is 0.006, and its interval runs from −0.023 to +0.031, so it
includes zero. We now say what that supports and nothing more. The Discussion reads:

> A two-part model fitted to climate, water and land cover places 94.2% of cases in the
> top fifth of regions, but that is one operating point rather than a general ranking
> advantage: XGBoost leads at 5% and 15%, and the difference at 20% is not
> distinguishable from zero.

and the sentence that follows says the comparison "does not detect a clear difference in
ranking at that budget". Nowhere does the paper claim equivalence, and the phrase "no worse
than" does not appear. The Conclusion is narrower for the same reason:

> At a 20% budget it places 94.2% of cases in the top fifth of regions, no better than a
> boosted model at that budget and behind it at smaller ones, and its presence output
> discriminates strongly

## The cutoff claim

The sentence that said both threshold-free rules are computed over every possible cutoff at
once was wrong about capture, and it is replaced:

> AUC is computed over every possible cut-off, so it cannot be improved by moving one.
> Capture is computed at one budget, the top fifth, so it describes that operating point
> and says nothing about the rest of the curve; the Results report capture at other budgets for that reason.

The Results already carry the budget sweep, so the correction points at evidence rather than
asserting a property. At 5% the hurdle captures 0.5388 against 0.6461 for XGBoost, and at 15%
0.8578 against 0.8947.

## Germany: both questions, one set of intervals

Both budget definitions stay in the Results, and they are now labelled as point estimates:

- Proportional budget: the hurdle falls to 0.6869, XGBoost reaches 0.8039 and persistence 0.7166.
- Fixed budget: the hurdle reaches 0.9509 against 0.9473 for XGBoost, 0.8755 for climate only and 0.7750 for persistence.

The pooled bootstrap interval no longer travels with the fixed-budget comparison. The Results
say the interval "does not carry over to a subset scored at a different budget, so no interval
is attached to this reading". The Discussion says the same for both Germany readings, because
neither has a matching interval in the supplement.

## What remains visible

The practical limits were not softened. The abstract and the Discussion keep the 32%
underprediction, the 0.228 count error against XGBoost, and the leave-one-country-out result
that performance is worst exactly where the cases are, in Italy and Greece. The paper now says
the ranking advantage is specific to the operating point, which makes those limits part of the
same story rather than a footnote.

## Effect

- The manuscript moves from 16,240 to 16,361 words.
- No figure, table or supplementary item changes.
