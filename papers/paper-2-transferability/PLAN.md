# Paper 2 — Transferability of WNV Risk Models Across Europe

**Provisional title:** *Transferable forecasts of West Nile virus risk in Europe.*

**Status:** Planning complete; real-data work can start immediately. The public Farooq & Semenza panel (2007–2024) is available now, so the framework runs on real data before the Paper 1 panel lands (target December 2026). A synthetic prototype of the experiment framework already exists and runs.
**Deliverables:** one peer-reviewed publication, one public code repository, one preprint.
**Target journals:** *GeoHealth* or *One Health* (primary); *BMC Infectious Diseases*; *The Lancet Regional Health – Europe* (ambitious).
**Companion plan:** `PLAN-COUNT-MODEL.md` covers the count outcome with a hurdle negative binomial on the Paper 1 panel.

**Scoop risk:** medium — a Greek research group (EYWA/NOA, XAI risk models) is active in adjacent space; preprint as soon as results exist.

---

## 1. The question

Machine-learning risk models for West Nile virus are usually trained and tested on the same country, and validated with random splits that mix years and regions. That tells us almost nothing about whether a model is deployable. This paper asks the deployment question directly:

> **Can we predict which European regions will report human West Nile cases in a forthcoming season — and keep the prediction reliable when the model is applied to countries or regions excluded from its development?**

The primary outcome is the **probability of at least one reported locally acquired human case** in a region-season; seasonal case counts are the secondary outcome where comparability permits. Two further programme requirements: credible uncertainty, and demonstrated value for surveillance planning.

Three sub-questions, each a separate experiment family:

1. **Temporal transfer** — trained on 2011–2021, does it predict 2022–2025?
2. **Geographic transfer** — trained everywhere except country X, does it predict country X? Repeated for every country (leave-one-country-out), so the answer is a map of transferability, not a single number.
3. **Emergence** — can it flag regions with no previous WNV history that are about to have their first cases?

A fourth experiment, unique to this programme: **labels at the time versus labels in hindsight.** Standard practice evaluates models against final, corrected case counts. But in real deployment, the labels available at the time are the incomplete, since-revised counts that Paper 3 studies. We will evaluate transferability against *both* label sets and quantify how much model performance is overstated by using hindsight labels.

---

## 2. Why this is novel (checked 9 October 2026)

- No indexed WNV study performs cross-country transfer evaluation for Europe (`"West Nile" AND ("transfer learning" OR "domain adaptation")` → 0 relevant hits in Europe PMC full-text search, plus 0 hits on GitHub for WNV transfer-learning projects).
- The closest competitor works are Greece-scoped (EYWA: XAI risk framework, 2026 *GeoHealth*; mosquito-abundance models, 2023–2024) and do not test cross-country generalisation.
- The closest methodological work in other diseases (dengue, SIRI/COVID) establishes the value of leave-one-region-out evaluation but is not applied to WNV.
- The hindsight-versus-real-time label experiment has no published equivalent in this disease.

Framing rule: this is an **evaluation/methods contribution**, not a claim of a new algorithm. The paper's value is showing *where and why* WNV risk models fail to transfer, and demonstrating that uncertainty and distribution-shift diagnostics can flag the failures in advance.

---

## 3. Data

| Source | Role |
|---|---|
| **Farooq & Semenza panel** (NUTS3 × year, 2007–2024, published on GitHub with ECDC verification sheets) | **Primary feature matrix for the immediate real-data run**; backfill for pre-2015 years; independent cross-check of case counts |
| **Paper 1 panel** (NUTS3 × week, 2015–2025, climate + water + land cover + population, derived history features) | Upgrade path: replaces the public panel's features once it lands (target December 2026) |
| **Vintages archive** (`data/raw/ecdc_weekly/`) | Constructs the "as reported at the time" label set for the label-quality experiment |
| **Eurostat / GISCO** | Population denominators and NUTS boundaries |

**Feature rule:** only features that can actually be constructed from real data are admitted. The synthetic prototype's `surveillance_intensity` has no real counterpart and is dropped; it may be replaced by proxies derived from reporting activity (for example, number of weeks a country reported, or number of affected regions per country-year), clearly labelled as proxies.

---

## 4. Design (adapted from the existing prototype)

The sandbox at `sandbox/` already implements the full framework on synthetic data. The real-data version reuses it with three changes: real features, real case labels, and no unconstructible variables.

| # | Experiment | Output |
|---|---|---|
| 1 | Temporal holdout (2011–2021 → 2022–2025) | ROC-AUC, PR-AUC, Brier score vs baselines |
| 2 | Geographic holdout (all countries except a held-out set) | Same metrics, plus calibration plots |
| 3 | Leave-one-country-out (per country) | A transferability map — which countries' models travel, which do not |
| 4 | Emergence in previously unaffected regions | Recall of first-invasion regions at fixed alert budgets |
| 5 | Ensemble uncertainty (10+ seeds) | Does model disagreement identify unreliable predictions? |
| 6 | Distribution-shift diagnostic (standardised feature-space distance) | Do out-of-distribution inputs coincide with errors? |
| 7 | Fixed surveillance budget | What fraction of affected regions are captured ranking by predicted risk at 10/20/30/40 % capacity? |
| 8 | Feature importance (permutation) | Which environmental, water, demographic and history features carry transferable signal? |
| 9 | **Label-quality experiment (new)** | Same models evaluated against final labels vs as-reported labels; quantify the optimism gap |
| 10 | **Count outcome (new, companion plan)** | Hurdle negative binomial on the Paper 1 panel, 2016–2021 → 2022–2023; secondary to the presence headline. Design: [PLAN-COUNT-MODEL](PLAN-COUNT-MODEL.md) |

**Models:** logistic regression (interpretable baseline), random forest, HistGradientBoosting (current prototype); optionally add XGBoost/LightGBM for comparability with the published European literature. All probabilities calibrated (isotonic or Platt), because the surveillance-budget experiment depends on well-calibrated risk ranking.

**Evaluation standards:** report metrics per country and pooled; always alongside naive baselines (predict prevalence; persist last year's status); confidence intervals via bootstrap over regions; no random splits anywhere.

---

## 5. Structure of the paper

1. Introduction — deployment gap in WNV risk modelling; what transfer evaluation would settle.
2. Data and features — the Paper 1 panel, derived history features, label definitions (final vs as-reported).
3. Methods — models, holdout designs, uncertainty and shift diagnostics, calibration, budget analysis.
4. Results — transferability map; emergence detection; uncertainty flags; the label-optimism gap; feature importance (water features' contribution reported explicitly, answering the clinician's question).
5. Discussion — which countries and settings models transfer to; operational implications; limitations (case under-ascertainment, feature resolution, the Hindsight-label inflation of published metrics).
6. Data and code availability — panel DOI, repository, preprint.

---

## 6. Milestones

| When | Milestone |
|---|---|
| Oct–Nov 2026 | Sandbox script runs on the public panel (real data): Experiments 1–3 smoke-tested; feature-constructibility list finalised |
| Dec 2026 | Panel v1 lands; final feature matrix built; experiments re-run on the programme's own panel |
| Jan 2027 | Experiments 1–5 complete |
| Feb 2027 | Experiments 6–9 complete; results tables and figures frozen |
| Feb 2027 | Preprint posted (priority claim) |
| Mar–Apr 2027 | Manuscript submitted |

## 7. Risks

| Risk | Mitigation |
|---|---|
| Scooped by EYWA or similar group | Preprint early; the label-quality experiment and the water-feature analysis are differentiators unlikely to be duplicated quickly |
| Class imbalance (rare events) worsens with real data | Report PR-AUC and calibration, not just ROC-AUC; use prevalence baselines; pooled and per-country results |
| Label noise (cases depend on surveillance intensity) | The label-quality experiment directly measures this; state limits honestly |
| Features vary in coverage across countries | Document per-country coverage in the panel (Paper 1); report results with and without sparse features |
| Licence of the public Farooq & Semenza panel is unstated | Use it for analysis with full citation; do not redistribute their data; the programme's own panel (Paper 1) is the redistributed artifact |

## 8. First steps

1. Read `sandbox/README.md`; confirm the framework runs end-to-end on synthetic data (it does).
2. Draft the feature-constructibility list against the Paper 1 schema; mark `surveillance_intensity` for removal and choose its proxy if any.
3. Write the label-definition section (final vs as-reported) — this is the paper's most novel protocol; it determines what the vintages pipeline must export.
4. When the Paper 1 panel v1 lands, aggregate it to region-year and run Experiment 1 as the smoke test.
