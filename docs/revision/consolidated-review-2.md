# Round 2 goldfish review: stages 8 and 9

Target: `docs/revision/TASKS-review-2.md` (revision 2). Stages: 8 intermediate zoom-out, and 9 readiness, codebase fit and style, all judged against
`zoom_out_report.md` and the repository.

## Verdict

Still not executable. Revision 2 closes the inventory, the reuse corrections and the schedule
arithmetic, and its four capture columns reproduce the paper exactly. It still fails to give
the implementer a file that owns each change, a rebuild path after the Phase 0
recode, or a task for 19 of the review's 72 items.

The document improved from "wrong arithmetic" to "right arithmetic, wrong steps".

## 1. What revision 2 closed

Stage 8 confirmed eight of the fifteen Stage 5 findings closed: the inventory, verified at
14/18/13/10/7/10, and `capture_at` averaging per group. The rest are
`bootstrap_coefficients.py` counting failed draws, the figure notes moving into Phase 1, the
Phase 4 rebalance, the schedule totals, the dead §5.9 pointer and the letter path.

Three are half closed, and each fails on the same pattern:

- The estimator fork: the decision is right and its provenance consequence is missed.
- The `rate_x_pop` correction: the code is right and the text is unfixed.
- The `method=` API removal: `detail` reintroduces the same problem.

## 2. New blockers

| # | Finding | Source |
|---|---|---|
| R1 | The "macro capture" column does not reproduce, and the ordering reverses under an equally defensible definition. Per-country pooling gives 0.6564 / 0.6888 / 0.5612 / 0.4104, where XGBoost leads 0.689 to 0.656 | Stage 8 |
| R2 | No rebuild path. The Phase 0 recode invalidates the fixture and every number, and no task runs the fit, the numbers build or the manuscript build. Phase 0 is 1.5 days that silently contains a full refit | Stage 8 |
| R3 | 19 of the 72 review items have neither a task nor a refusal. Thirteen of the 18 inconsistencies are unowned, and three of them are contradictions in the manuscript that no phase touches | Stage 8 |
| R4 | The gate claim contradicts itself: line 12 says every gate exists, line 115 says five of them do not. `make -n` confirms all five are missing | Stage 8, Stage 9 |
| R5 | Task 0.4 as written breaks every fit. The zero fill happens exactly where `first_season == 1`, 909 of 3,379 training rows; removing it puts NaN into a design matrix that `statsmodels` rejects, and `lag_missing` already exists as `first_season` | Stage 9 codebase |
| R6 | Task 0.5 cannot be done in `frame.py`. The 2024 coding is written by `build_europe_labels.py`, and `forecast_rows()` sets `y = NaN`, so there is no label to make positive | Stage 9 codebase |
| R7 | Task 3.8 has no negatives after 0.5. If 806 affected-zero rows become unknown, 2024 presence scoring has positives and no negatives, and AUC is undefined | Stage 9 readiness |

## 3. Majors

- **Consumers named as owners.** `TABLES.md` and `MANUSCRIPT-FULL.md` are generated. The
  source strings live in `build_europe_release.py` and `figurelabels.py`, and Table 7's p
  columns in `build_manuscript_tables.py`. Four tasks point at files `make manuscript` rewrites.
- **`capture_at` returns a float, and seven tests pin that shape.** Task 3.1's `detail` return breaks
  them, and six call sites are not listed.
- **`f1_at` is threshold-based.** Task 3.7 asks for a top-k rule, which is a new function.
- **The frozen fixture pins 284 rows and `data_hash`.** Tasks 3.4, 3.5 and 3.7 each change it,
  and the plan promises one re-freeze in Phase 0.
- **Phase 4 data does not exist.** `regions.csv` has centroids only, so queen contiguity needs
  the GISCO geojson and a dependency (`libpysal`, `esda`) that is not installed. Winter
  temperature is not in the environment files and equine data is not in the repository.
- **`code_hash` covers `src/wnv/models/*.py` only**, and every new analysis lives in
  `scripts/`, so the new numbers sit outside both hashes the letter quotes.
- **Tasks 0.1 and 5.4 edit the same letter**, one by hand and one by generator.
- **Checks that cannot fail while the task is undone: 24 of 59.** Every "reported", "one figure", "both tried or justified" and "make -n succeeds" sits in
  that list.

## 4. What must become a refusal

Four tasks should stop being tasks and become stated limits, each with its reason:

1. **3.8, 2024 presence scoring.** No negatives survive the recode, so the estimand is not
   presence. Score the affected flags as a separate, named outcome or refuse.
2. **4.3, winter temperature and equine lag.** Neither dataset is in the repository.
3. **0.5, the 2024 recode.** The product carries a newly-affected flag and no counts, so a
   recode to zero would invent data. The honest move is to keep 2024 as unknown.
4. **The 19 unowned review items.** Each needs a one-line reason, and the three manuscript
   contradictions belong to Phase 0 rather than the letter.

## 5. Recommendation for revision 3

Four changes, taken in this order:

1. Add the 72-row matrix with a task ID or a refusal per row, generated from the docx.
2. Replace every "Where" with the file that owns the text or the number, and never with a
   generated one.
3. Name the rebuild sequence (`make hurdle`, `make numbers`, `make sensitivity`, `make
   manuscript`) as explicit tasks with their gates.
4. Convert the four refusals above and delete every check that cannot fail.

Until then Phase 0 should not start, because its first task changes the data hash and nothing
in the plan refits afterwards.
