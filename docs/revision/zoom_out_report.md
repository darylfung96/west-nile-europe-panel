# Stage 5 zoom-out report (revision 1)

Transcribed from the Stage 5 zoom-out reviewer. Verdict: Fail, needs rework. Fifteen
findings against revision 1 of `TASKS-review-2.md`. Kept so Stage 8 can compare the revision
against them.

1. Blocker. inventory wrong: the review holds 18 inconsistencies and 13 minors, not ten
   and eight, so the 45-row letter is about 58.
2. Blocker. verdict rows promise work no phase schedules (M2, M7, M12, M8, M11).
3. Major. Phase 2 changes the estimator without saying whether Phase 3 evaluates the new
   one. R is outside `code_hash`.
4. Major. the check-gate claim holds only for Phase 0, and `make audit-numbers` does not
   exist.
5. Major. `capture_by_group` duplicates `capture_at`, which already averages per group.
6. Major. `run_wild_cluster.py` duplicates `bootstrap_coefficients.py`, which already
   counts failed draws.
7. Major. 3.4 fixes computation that is already right, the real defect is in §4.5's text.
8. Major. figure notes and cheap minors have no owner.
9. Major. Phase 4 is the largest phase for the lowest-ranked asks.
10. Major. the `derived_numbers.csv` hop is never named.
11. Nit. day totals sum to 16.5, prose says fourteen and nine.
12. Nit. stale pointer to §5.9, and a glob where a file is promised.
13. Nit. "nine points of prevalence" contradicts its own figures.
14. Nit. premature `method=` API and premature module split.
15. What holds: the M3 recomputation and the "already closed" section.

Revisions 2 addresses 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 and 14.
