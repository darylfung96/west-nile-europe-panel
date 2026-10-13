# 40 — Nowcasting methods (Paper 3)

## The problem

A case appears in the database weeks after the person fell ill — laboratory
confirmation, then notification through regional and national authorities, then
ECDC. So the most recent weeks always look artificially low. Nowcasting
estimates **the present correctly**, as opposed to forecasting, which predicts
the future. The measured motivation: Napoli showed 4 confirmed cases on
7 August 2025 and 72 by 27 September ([20-wnv-europe](20-wnv-europe.md)).

Why modelling is unavoidable: the size of the eventual revision is essentially
uncorrelated with the number of cases already visible (rank correlation 0.07
across the 26 August-affected regions), so no simple correction factor works.

## The method ladder we will run

1. **Naive baseline** — treat the current count as final (what practice amounts
   to today; quantified for the paper).
2. **Classical back-projection** — estimate the delay distribution and inflate
   incomplete recent counts.
3. **Hierarchical nowcast** — let the delay vary by country and week of season,
   with partial pooling so small regions borrow strength.
4. **ML completeness model** — a gradient-boosted model predicting the
   *completeness fraction* per region-week from season week, country, recent
   reporting speed and trend; the ML component of the paper.
5. **Cautionary comparator** — a forecaster trained on final data, run as if in
   real time, to show how much published forecasting degrades in reality.

## Evaluation

Rolling-origin backtest: pretend it is a given Friday, allow only the data that
existed then, score the estimate against what finally became true. Metrics:
**weighted interval score**, **95 % interval coverage**, systematic bias.
Headline result: **days earlier** that an alert threshold (blood-screening,
vector control) would have fired.

## What the state of the art says (reviewed 2026-10-08)

- The dominant family is Bayesian hierarchical nowcasting on the reporting
  triangle — **NobBS** (McGough et al., *PLoS Comput Biol* 2020) and the
  **epinowcast** framework, which is the natural backbone for comparability.
- Active frontier: **time-varying delay** (*Biometrics* 2026), standardised
  baselines (`baselinenowcast` preprint 2026), probabilistic deep learning
  (NowcastPNN, *Epidemics* 2026), and cross-country delay characterisation for
  dengue in the Americas (*AJTMH* 2026).
- Lesson adopted: do not invent an algorithm — adopt the established
  architecture, extend it for changing delays and country heterogeneity, and be
  first to apply it to this disease in this region.

Full review: [`../papers/paper-3-nowcasting/LITERATURE-REVIEW.md`](../papers/paper-3-nowcasting/LITERATURE-REVIEW.md).
Data routes for the triangle: [21-ecdc-access](21-ecdc-access.md).
