# 41 — Transfer evaluation design (Paper 2)

## The question

Does a WNV risk model trained on some European countries and years work in
regions and countries it has never seen — and can it say when it should not be
trusted? Standard practice mixes years and regions in random splits, which
answers a different question, so the experiments below hold out time and place.

## Outcome and features

- **Primary outcome:** probability of **at least one reported locally acquired
  human case** in a region-season. **Secondary:** seasonal case counts where
  comparability permits.
- Locally acquired vs imported must be distinguishable; cases missing that
  classification are documented (ECDC discards them from its weekly map).
- **Only constructible features.** The prototype's `surveillance_intensity` has
  no real counterpart and is dropped; any replacement must be a clearly labelled
  proxy (e.g. number of reporting weeks, number of affected regions).
- **Forecast-date safe:** every feature must be reproducible from information
  available before the target season. No within-season or future leakage.

## Experiments

| # | Experiment | What it shows |
|---|---|---|
| 1 | Temporal holdout (train ≤2021, test 2022–2025) | prospective skill |
| 2 | Geographic holdout (whole countries withheld) | transfer to unseen settings |
| 3 | Leave-one-country-out, per country | a transferability map, not a single number |
| 4 | Emergence in previously unaffected regions | early-warning value |
| 5 | Ensemble uncertainty (seeded models) | does disagreement flag unreliable predictions? |
| 6 | Distribution-shift diagnostic | do out-of-distribution inputs coincide with errors? |
| 7 | Fixed surveillance budget | share of affected regions captured at 10/20/30/40 % capacity |
| 8 | Feature importance | which environmental and history features carry transferable signal — reported three ways, see below |
| 9 | **Label quality (unique here)** | models scored against *as-reported-at-the-time* labels vs final labels — quantifies the optimism that hindsight labels create |

## Models and standards

Logistic regression (interpretable baseline), random forest,
HistGradientBoosting; optional XGBoost/LightGBM for comparability. Probabilities
**calibrated**, because experiment 7 depends on honest ranking. Report PR-AUC and
calibration alongside ROC-AUC; always with naive baselines; bootstrap confidence
intervals over regions.

## Importance reporting (2026-11-11)

Experiment 8 reports three views on the same frozen test rows, because they answer
different questions and disagree on land cover:

| View | Question | Unit |
|---|---|---|
| Single-column permutation | what if this column were useless? | AUC or log-error lost, 20 draws |
| Exact per-row contributions | how much of one prediction came from it? | `beta_j * (x_ij - mean_j)`, no sampling, because both parts are linear on the link scale |
| Joint block shuffle | what is a family of related features worth together? | loss when one shared order is applied to the whole block |

The block view is the fairer one for related features, because agriculture costs
0.092 when shuffled alone and 0.016 when the land profile stays coherent.
Single-column shuffling invents impossible land mixes (83% farmland with 90%
forest), and the model pushes those rows to about 0.05. The 5 temperature features
together cost 0.164, more than any single column in the model. Land still moves predictions most (3.21 log-odds), because the
country intercepts absorb its effect without changing the order.

Verified 2026-11-11: `make hurdle-importance` writes all three tables from one data hash.
Results: [RESULTS-COUNT](../papers/paper-2-transferability/RESULTS-COUNT.md).

## Real data now

Real data is available now, so experiments 1–3 can run immediately — see
[23-other-datasets](23-other-datasets.md) and [30-papers](30-papers.md).

Plan: [`../papers/paper-2-transferability/PLAN.md`](../papers/paper-2-transferability/PLAN.md).
Prototype (synthetic, not evidence):
[`../papers/paper-2-transferability/sandbox/`](../papers/paper-2-transferability/sandbox/README.md).
