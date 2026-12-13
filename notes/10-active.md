# Active — Paper 1 and Europe panel (as of 2026-11-11)

Current workstream state. **This is the single canonical list of next actions**; other documents point here rather than repeating it. Update or replace when the phase moves on.

## Where we are

- **Europe panel built** (2026-11-02): 1,514 areas in 37 countries, 2016–2026, 16,654 rows. 6,991 rows have a binary outcome; 6,001 have a known total case count (801 positive, 5,200 zero). Files are organised under `data/interim/europe/`; start with the [file guide](../data/interim/europe/README.md).
- **First feature screen done** (2026-11-02): spring and summer temperature lead; rice and summer water follow. The result is descriptive, not a model. Report: [44-europe-panel-progress](44-europe-panel-progress.md); build detail: [43-europe-panel](43-europe-panel.md).
- **Coverage is uneven:** 8,667 rows are countries outside that year's report, 6,807 are true zeros, 184 are 2024 cases without counts, and 195 are incomplete 2026 counts.
- **Paper plans and scope are complete**; the supervisor's counter-signature is pending and does not block analysis.
- **Tests pass 40/40**, including the Europe panel, the hurdle model and the feature frame.
- **Count model built and first results in** (2026-11-11): hurdle negative binomial on 3,379 training rows, scored on 1,413 headline rows. Deviance 3.58 against 4.73 for the best simple rule, AUC 0.908, capture at 20% 0.940. It loses to carry-forward on log1p error (0.241 against 0.187), so gate G3 is partial. Design: [PLAN-COUNT-MODEL](../papers/paper-2-transferability/PLAN-COUNT-MODEL.md); results: [RESULTS-COUNT](../papers/paper-2-transferability/RESULTS-COUNT.md); plain page: [RESULTS-COUNT.html](../papers/paper-2-transferability/RESULTS-COUNT.html).

## Current step

The count model needs its 8-row sensitivity table before the manager memo is worth writing. The model ranks regions well and under-predicts outbreak size, so the open question is whether the level gap is a code fault or a real change between the training and test seasons.

Importance reports three views on one set of test rows: a single-column permutation, exact per-row contributions (`beta_j * (x_ij - mean_j)`, no sampling because both parts are linear on the link scale), and a joint block shuffle that keeps related features together. Temperature leads as a block (0.164 AUC lost, 5 features); land lead alone only because single-column shuffling creates impossible land mixes.

## Next actions, in order

1. **Collect the supervisor's counter-signature** on `SCOPE.md` (programme lead approved 2026-10-12; does not block the build).
2. **Write the feasibility note** (1–2 pages) with the Europe coverage table, the 2016 start, the missing-count reasons and the first-screen caveats.
3. **Run the count model's sensitivity table**: drop 2020, drop 2021, balanced panel, no Germany, free offset, water swap, coastal drop, leave-one-country-out.
4. **Settle the G3 rule** (deviance and capture against log1p error) and record the choice, then **recalibrate the level** on training-only folds or report the under-prediction as a finding.
5. **Write `METHODS-COUNT.md` and the manager memo** in `papers/paper-2-transferability/manager-brief/`.
6. **Build a forecast-safe 1 June version**: keep lagged cases, spring climate, static habitat and population; drop concurrent summer climate and NDVI, or replace them with prior-year values.
7. **Check the remaining data quirks**: 2024 has no counts, 2025 combines confirmed and probable, and 2026 is incomplete. The 11 probable-only rows now carry a count of 1.
8. **Hand the collaborator the public panel** after the feature pass.
9. **Resolve the open decisions** below.

## Options under consideration

- **Pre-season rebuild at a frozen issue date — an option to evaluate (user-stated 2026-10-26).** The 2022 and 2024 Italy slices use observed same-season climate and NDVI, so they are descriptive, not forecast-ready. A valid pre-season version would freeze an issue date (for example 1 June), keep lagged cases, spring climate, static habitat and population, replace summer climate with previous-year values or a seasonal forecast, drop `surveillance_intensity`, and split 2017–2021 / 2022 / 2023. This is the next training step to evaluate before Paper 2's real-data run, not a frozen design; the current plan is in [paper-2 PLAN](../papers/paper-2-transferability/PLAN.md).

## Open decisions

| Decision | Owner | Status |
|---|---|---|
| Supervisor's counter-signature on the scope | Supervisor | Programme lead approved 2026-10-12; counter-signature pending |
| Dataset publication status (own descriptor vs supporting artifact) | Programme lead + supervisor | **Recommended: own descriptor** — fastest, lowest-risk win; makes the other papers' data credible and citable; costs no modelling time, since the forecasting work starts on the public panel. Pending sign-off |
| Animal/vector follow-on scope | Supervisor | Pending |
| Collaborator outreach (epidemiological, veterinary, entomological) | Zoi | Pending |
| Journal targets per paper | Supervisor | Pending |
| Roles and authorship order | Supervisor | Pending |

## Watch items

- CLMS "Water Bodies" (2021/2024) expected on CDSE around Q4 2026 — upgrades the year-specific water features from climatology to observations.
- Competitor watch lives in [05-standing-decisions](05-standing-decisions.md).
