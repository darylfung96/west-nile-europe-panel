# West Nile Virus in Europe — research programme

**The story in five sentences.** West Nile virus is spreading northward in Europe, and every summer public health is caught out twice: the official case numbers are wrong while the season unfolds (cases take weeks to arrive), and no risk model built for one country is known to work in another. So this programme builds the missing foundation — one harmonised, openly published dataset for Europe at province (NUTS3) resolution — and then uses it to answer two questions: *can we predict next season's risk in a region, even one the model was never trained on?* and *how many cases already exist but have not been reported yet?* The first question is the flagship paper; the second is a follow-on with a hard deadline of the 2027 season. Everything in this repository serves those three deliverables.

---

## The three deliverables, in the order we build them

| # | Deliverable | The question it answers | Output | Status |
|---|---|---|---|---|
| 1 | **The dataset** (Paper 1) | Can we build one trustworthy Europe-wide WNV panel? | NUTS3 × week, 2015–2025 (2011–2014 only where verifiable): human cases, climate, water/wetland, land cover, population. CC-BY, Zenodo DOI | Contract drafted in `papers/paper-1-data-panel/SCOPE.md`, awaiting sign-off |
| 2 | **The forecasting paper** (Paper 2) — *the programme email calls this "the first paper"* | Can we predict which regions report cases next season, and keep it reliable in places the model never saw? | Transferable seasonal risk model, calibrated uncertainty, surveillance-budget value | Real-data work can start now on the public panel |
| 3 | **The delay-aware follow-on** (Paper 3) | How many cases already exist but are not yet reported? | One- to four-week corrected estimates; prospective validation in the 2027 season | Plans complete; data collection running |

**Why the numbers look confusing, once and for all:** in this repository Paper 1 is the *dataset*, so the forecasting paper that the email calls "first" is Paper 2 here, and the delay work is Paper 3. Whether the dataset becomes its own publication (a data descriptor) or a supporting artifact of the forecasting paper is an open decision — the build is the same either way.

---

## Where to read more

| You want… | Read |
|---|---|
| Your next actions, and the live state | **`notes/10-active.md`** ← the single canonical list |
| The plan behind everything (timeline, risks, decisions, doc map) | `MASTER-PLAN.md` |
| The dataset contract | `papers/paper-1-data-panel/SCOPE.md` (plan: `PLAN.md` beside it) |
| The forecasting paper | `papers/paper-2-transferability/PLAN.md` |
| The delay-aware follow-on | `papers/paper-3-nowcasting/PLAN.md` |
| Settled decisions, with dates | `notes/05-standing-decisions.md` |
| Code and data layout, data flow | `docs/architecture.md`, `data/README.md` |
| How this wiki is maintained | `AGENTS.md` |

## Conventions

- One folder per paper; its `PLAN.md` is the detail, and `notes/` is the wiki that links to it.
- Synthetic material lives only in `sandbox/` and is never quoted as a finding.
- One fact, one home: next actions live only in `notes/10-active.md`; settled decisions only in `notes/05-standing-decisions.md`.
