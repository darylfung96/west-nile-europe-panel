# Consolidated goldfish review — TASKS-review-2.md

Target: `docs/revision/TASKS-review-2.md`, reviewed in the consolidated mode with no stopping.
Split used: FeatureRange = lines 1–62 (verdict, already-closed), DetailedRange = lines 63–end
(Phases 0–5). Stages 8 and 9 were deferred, with the reason in section 6.

Reviewers: zoom_out, inventive_catalyst (Stage 5); comprehension (Stage 6); design_critic,
structural, style (Stage 7). Eight reports, 71 raw findings, merged below to 5 blockers,
10 majors and 7 nits.

## 1. Verdict

The plan is not ready to execute, because its one piece of original analysis, the M3
recomputation, uses a different estimand from the paper and therefore certifies an agreement
that is false. The inventory it indexes everything by is 20% short, and the claim in its own
preamble that every task carries a check that fails until it is done holds for one phase out
of six.

The diagnosis of the paper holds and the eleven closed items check out, so the direction is
sound; the arithmetic, the traceability and the gate are what fail.

## 2. Blockers

| # | Finding | Stages | Section | Fix |
|---|---|---|---|---|
| B1 | The M3 table switches estimand. It ranks all rows pooled; the paper ranks within season through `metrics.capture_at`. Six of twelve cells cannot be reproduced from the frozen file, and two look like transposed published values (0.6869 → 0.6968, 0.5131 → 0.5231). The margins derived from it, 0.107 and 0.162, are wrong | designer, structural, style | §1 M3 table | Recompute with `capture_at`, name the file and command, quote `data_hash` and `code_hash` |
| B2 | "The reviewer's figures match these to rounding" is inverted. Those five values are the paper's Table 3 to four decimals (0.6869, 0.8039, 0.7166, 0.6209, 0.7684), so the plan's recomputation is the odd set out | designer, structural, style | §1 M3 table | Tabulate reviewer value beside recomputed value, cell by cell |
| B3 | The M3 verdict overstates what is missing. §5.4 already reports both budget readings — 0.6869 / 0.8039 / 0.7166 shrinking, 0.9509 / 0.9473 fixed — and the abstract already says the advantage survives one rule and not the other. What is genuinely absent is within-country capture, a macro AUC, a capture curve and a tie rule | designer, zoom_out | §1 M3 | Restate the verdict as "framing and four metrics", not "the headline is invalid" |
| B4 | The inventory is short: the review holds 18 inconsistencies, 13 minor points and 10 prioritised analyses, not ten, eight and none. The letter needs about 58 rows, not 45, and 11 of the 18 inconsistencies have no owning task | comprehension, structural, style, zoom_out, catalyst | §0 header, task 5.4 | Derive the matrix from the docx and generate the letter from it |
| B5 | Verdict rows promise work that no task schedules: M2's `zero_basis`, 2024 recode, missing-lag indicator and ECDC national-total check; M4's VIFs and climate-only exemption; M7's elasticity interval; M1's Appendix B line; M12's case definition. Task 3.8 depends on a recode that nothing creates | comprehension, zoom_out, catalyst, designer | §1 rows, §3–§8 | One column naming the task IDs that close each row, and a check that fails on an empty cell |

## 3. Majors

| # | Finding | Stages | Fix |
|---|---|---|---|
| M1 | "M1 already fixed" overclaims. Appendix B.1 still reads "small means overdispersed", which the reviewer flagged twice, and the codebook defines μ as conditional on a positive count beside an untruncated equation 2 | style, designer, catalyst | Verdict to "answered in text, fit and Appendix B unchanged", plus a task |
| M2 | "M8 invalid" overclaims: one of nine points is closed by the current text, and the other eight are what tasks 3.3 and 3.5 build | style, designer | Verdict to "partly valid" |
| M3 | Two of M11's four defects are wrong. `run_score.py` builds `rate_x_pop` from the whole 2016–2021 training window, not 2021 alone, and `country_mean` is a country mean, not a region mean. Only `population_only` and the XGBoost wording are real | zoom_out | Cut task 3.4 to one baseline and one sentence |
| M4 | Three tasks rebuild what exists. `capture_at` already returns the unweighted per-group mean, `bootstrap_coefficients.py` already counts failed draws and relabels duplicate countries, and `metrics.py` is already the scoring module | zoom_out, designer | Add options to the existing functions, no new entry points |
| M5 | The estimator fork is undecided. If 2.3 makes a mixed model primary, Phase 3 runs twice; if not, it buys one table for three days. No R is installed, and `code_hash` covers only Python under `src/wnv/models/` | zoom_out, catalyst | Decide in Phase 1 that the Python hurdle stays primary |
| M6 | The provenance hop is never named. Every new number must land in `derived_numbers.csv` or `tests/test_numbers.py` rejects the sentence, and the plan routes numbers to table builders and stops | zoom_out, catalyst | One line plus a column: every quantity is registered before it is quoted |
| M7 | Effort is inverted. Phase 4 takes five days for the reviewer's seventh-ranked ask while figure notes 1, 3, 4, 5 and 7 and five one-sentence minors have no owner | zoom_out, catalyst | Fold the figure notes and cheap minors into Phase 1, demote 4.5 to a sentence |
| M8 | The identical-α suspicion is wrong. Part B fits positive rows only, and the three dropped cities carried none, so α must be identical. `hurdle_sensitivity.csv` already stores `n_positive_train` and `design_hash` to prove it | designer, catalyst | Replace task 1.2 with a footnote citing those two columns |
| M9 | The standard's mandatory registers are absent: no goals, no non-goals, no risks, and alternatives only for three deferrals | structural, designer | Add a short goals/risks block |
| M10 | The schedule does not add up: the table sums to 16.5 days, the prose says fourteen and nine, and both figures drop Phases 0 and 5 | structural, zoom_out | Restate as 16.5 and 11.5 |

## 4. Nits

| # | Finding | Fix |
|---|---|---|
| N1 | `make audit-numbers` does not exist; the Makefile has `numbers` | Create it in Phase 0 or cite the real target |
| N2 | `§5.9` and `§1 aim` do not exist; the 801 sentence is in §5.6 and the aim is in §2 | Repoint |
| N3 | `responses/RESPONSE-TO-REVIEW.md` does not exist; the letter is at `papers/paper-1-data-panel/` and already holds 439 lines | Edit the existing letter, do not fork it |
| N4 | "Macro AUC 0.787" is neither the unweighted nor the row-weighted mean (0.771 and 0.789), and three of four cells are empty | Define it or drop the column |
| N5 | "5,185 words" is the review's body without its table; with the table it is 5,604 | Drop the count |
| N6 | The review document is never named, so provenance is implicit | Cite it once at the top |
| N7 | Numeral style mixes digits and words in one sentence | One convention |

## 5. Disagreements kept visible

- **F1a.** The plan lists the Figure 2 caption as closed. The designer and the catalyst both
  report that `MANUSCRIPT-FULL.md` still says "Figure 2 plots the screen, with the rejected
  pairs marked" above a figure with no pairs, so the defect moved from caption to body and
  the substring gate still passes. Reopen it.
- **Task 1.2.** The plan calls identical dispersion a possible bug; the designer and the
  catalyst say it is expected. The second reading is better evidenced, and M8 above records it.
- **Phase 4.** The zoom-out wants it cut to one task; the catalyst keeps winter temperature
  and the equine lag. Both agree that population-weighted climate should become a sentence.

## 6. Stages not run

Stage 8 (intermediate zoom-out) and Stage 9 (readiness, codebase fit, style on the detailed
half) were deferred rather than skipped, because the plan needs rework on five blockers first
and reviewing a document that is about to be rewritten spends the reviewers on text that will
not survive, so both stages belong to the next revision of the plan rather than this one.

## 7. What holds

The M3 recomputation is real work and the right instinct, even though it used the wrong
estimand. The `COASTAL` finding is correct, because `frame.py` holds three hand-picked codes,
so a rename closes the reviewer's complaint. The refusal to refit a truncated NB is evidenced
by the numbers (α 4.004, fitted mean 9.2 against an observed 6.41; the stored refit now gives
4.0065, with fitted means of 9.0877 untruncated and 5.4782 truncated against an observed 6.4139),
and the eleven closed
items are genuinely present in the assembled text, spot-checked item by item.
