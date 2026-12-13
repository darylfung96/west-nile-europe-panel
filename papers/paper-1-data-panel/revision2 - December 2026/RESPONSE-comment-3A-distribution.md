# Response to reviewer comment 3A: the count model and the predictive distribution

## The comment

> The fitted count model and the claimed predictive distribution do not currently agree.
> This is the most serious issue. Under "Two-part structure," the Methods explicitly
> describe an untruncated negative-binomial regression fitted to positive observations,
> combined with the presence model to estimate the expected count. They distinguish this
> from a full zero-truncated hurdle likelihood. The Results nevertheless describe a
> complete predictive distribution consisting of a zero mass and a zero-truncated negative
> binomial, and report logarithmic scores, ranked probability scores and a probability
> integral transform diagnostic for that distribution. These formulations are not
> interchangeable: truncation changes the positive conditional mean. We need to establish
> which formulation produced the existing predictions, coefficients and distributional
> diagnostics, and make the equations, terminology and results consistent.

## What the implementation does

Two files decide the answer. The fit is in `src/wnv/models/hurdle.py`: Part A is a binomial
generalised linear model on every training row, and Part B is an untruncated negative-binomial
regression fitted by maximum likelihood to the positive rows only. The reported prediction is
the product of the two fitted means, so every coefficient and every point metric comes from
the conditional-mean form.

The distributional scores are not. They came from a separate script, `scripts/score_distributional.py`,
which built a point mass at zero and a zero-truncated negative binomial above it. Its own
docstring says it: "the predictive distribution scored here is not the estimator, and the two
differ by that denominator."

## Why the two cannot be reconciled

Truncation divides the positive density by 1 - f(0) and lifts its conditional mean to
mu/(1 - f(0)), so the scored distribution expects more cases than the reported prediction
does. The Methods already record how far apart the two fits are on the same 418 positive rows:
alpha 0.8378 with a fitted mean of 9.0877 untruncated, against alpha 4.0065 with a mean of
5.4782 truncated, where the observed mean is 6.4139.

The reviewer is right that these are different models, and the scored distribution was never
fitted. We cannot defend its scores.

## What we changed

- Removed the Results paragraph that reported the logarithmic score and the ranked probability
  score.
- Removed the paragraph that reported the probability integral transform, the Supplementary
  Fig. S2 that plotted it, and its caption; the remaining supplementary figures are renumbered
  S1 and S2.
- Changed no coefficient, prediction or point metric.
- Left the Methods paragraph that states the estimator, because it is the accurate description
  and it now carries the paper's only statement about the likelihood.

## The Methods sentences that settle it

> The count part is fitted to the positive rows, and equation (2) is the untruncated
> density, not the density of a positive count conditional on being positive. The two
> parts combine as a conditional mean rather than as a joint density.

> A paper that mixed the two forms would report a variance it had not estimated. This
> paper reports the conditional-mean form because it is what the reported coefficients
> estimate, and because the comparison in the Results is about the expected count, which
> is the quantity equation (4) targets.

## What remains

- Brier score and AUC are presence-scale scores computed from the binomial part, so they do not
  depend on a count distribution and stay.
- Deviance is evaluated at the mean, as a point score, and stays.
- No logarithmic score, ranked probability score or probability integral transform remains in
  the manuscript or the supplement.

## If a distributional analysis is wanted

The honest route is to refit Part B as a zero-truncated negative binomial and report that model
throughout. The Methods already report what that refit does to the parameters, and the paper
declines it because the coefficients in the Results estimate the untruncated form. Retaining
the conditional-mean model and dropping the distributional claims is the smaller, truthful
change, and it is the one made here.

## Effect

- The manuscript falls from 16,297 to 16,082 words, a cut of 215.
- The supplement falls from three figures to two.
- The model-comparison conclusions are unchanged, because none of them used the
  distributional scores.
