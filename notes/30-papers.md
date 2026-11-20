# 30 — The paper

Authoritative plans: [`../MASTER-PLAN.md`](../MASTER-PLAN.md) and
`papers/paper-1-data-panel/PLAN.md`. This page is the index, so a reader looking for the
current state of the programme starts here.

**The programme is one paper, not three.** The three-paper structure was retired on
2026-11-19: the manuscript now carries the panel, the two-part model and the transfer test
together, because the model result cannot be stated honestly without the panel's status
column and the transfer test cannot be read without the pooled metric it qualifies.
Journal: *Epidemics*. Decision note in `papers/paper-1-data-panel/JOURNAL.md`.

| | The paper |
|---|---|
| **Question** | Can one Europe-wide panel of reported WNV cases be built, and what does a two-part count model learn from it that transfers across countries? |
| **Target** | *Epidemics* |
| **Plan** | [PLAN](../papers/paper-1-data-panel/PLAN.md) · [SCOPE](../papers/paper-1-data-panel/SCOPE.md) · [JOURNAL](../papers/paper-1-data-panel/JOURNAL.md) |
| **Status** | Review round closed 2026-11-20. Seven Blockers fixed; nine findings need a refit before submission. See `papers/paper-1-data-panel/review-report.md`. |

## What the paper is

A panel of 1,514 NUTS3 regions in 37 countries over 2016–2026, 16,654 region-seasons and
7,403 cases, carrying an explicit `count_status` so that a region that reported no cases is
distinguishable from one that was never observed. On top of it, a two-part hurdle model
(binomial presence, negative binomial size) scored against five alternatives on 1,413
held-out region-seasons, plus a leave-one-country-out transfer test.

## The two claims the paper makes carefully

**Ranking, not counting.** The model places 94.0% of cases in the top fifth of regions, but
its edge over a gradient-boosted model is 0.004 with an interval containing zero, and it
loses on absolute count error. Because that interval contains zero, the paper reports the
two models as ranking regions equally well, and places the hurdle's advantage in
interpretability rather than in accuracy.

**The Germany result is a metric artefact, not a failure.** Under a proportional capture
budget the model drops to 0.7076 when Germany is removed, because the budget halves while
the case mass does not. At a fixed budget it leads every alternative at 0.9576. German rows
sit at mean percentile 0.356 rather than at the bottom, so the paper reports both readings
and says which one isolates the model.

## Retired and deferred work

The transferable-forecasting paper (formerly Paper 2) is now the second half of this paper:
`papers/paper-2-transferability/PLAN.md` holds its original design, and
[41-methods-transfer](41-methods-transfer.md) holds the methods. Its synthetic prototype at
[`../papers/paper-2-transferability/sandbox/`](../papers/paper-2-transferability/sandbox/README.md)
is never quoted as a finding.

The delay-aware nowcasting work (formerly Paper 3) is **excluded from this paper** by
decision on 2026-11-19. Methods remain at
[40-methods-nowcasting](40-methods-nowcasting.md). It is a separate follow-on with
prospective validation in the 2027 season, and no number from it appears here.

## Data routes

[21-ecdc-access](21-ecdc-access.md) for case counts,
[22-environment-sources](22-environment-sources.md) for the environmental layers,
[23-other-datasets](23-other-datasets.md) for Eurostat and boundaries.
