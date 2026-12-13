# Master Plan — West Nile Virus in Europe

**Status:** Active. One manuscript, retitled 2026-11-19; adversarial review closed 2026-11-20.
**Last updated:** 20 November 2026.
**Audience:** anyone joining or reviewing the programme — supervisor, clinician, new collaborator, future session.

---

## 1. The programme in one paragraph

West Nile virus is spreading northward in Europe and every summer poses the same two problems for public health. First, the official case numbers are wrong while the season is unfolding, because cases take weeks to travel from laboratory to national authority to the European database — so decisions are made on numbers that will later double or multiply twenty-fold. Second, no risk model built for one country is currently known to work in another, so each country builds its own and nobody can say whether a model trained on Italian data would have warned Germany in time. This programme addresses both, in order: it first builds one harmonised, validated, openly published dataset covering Europe at small-region resolution; it then tests whether risk models transfer across countries, and whether they can tell us when they should not be trusted; and finally it uses the dataset to build and test a system that corrects the delayed counts in real time.

---

## 2. Why this disease, and why Europe

- **It is already here and expanding.** Reported cases have moved northward into Germany, the Netherlands and Austria over the last decade, and 2018 and 2022–2024 were large seasons.
- **The data exists but is fragmented across six systems** — human cases (ECDC), animal outbreaks (EFSA/ADIS, WOAH), mosquito occurrence (VectorNet), climate (Copernicus), land and water (Copernicus, CORINE), population (Eurostat). Nobody has merged them into one usable, documented panel.
- **The methodological gaps are verified, not assumed.** Structured searches of PubMed, Europe PMC (including preprints and full text), GitHub and the open web were run on 30 September 2026 and 9 October 2026 and will be date-stamped in each paper's supplementary material.
- **Alternatives were considered and deprioritised** (programme discussion, October 2026): respiratory-disease forecasting (ERVISS/RespiCast), antimicrobial-resistance prediction (EARS-Net/ESAC-Net) and Legionnaires' disease. West Nile virus was chosen as the first study.

---

## 3. The paper

**Superseded structure.** The three-paper split below was retired on 2026-11-19. The panel,
the two-part model and the country transfer test now form one manuscript targeted at
*Epidemics*, because the model result cannot be stated honestly without the panel's status
column and the transfer test cannot be read without the pooled metric it qualifies. The table
is kept as the record of what each strand contributed; nowcasting is excluded from the
manuscript and continues as a separate follow-on.

| | **Paper 1 — The Data Panel** | **Paper 2 — Transferability** | **Paper 3 — Nowcasting** |
|---|---|---|---|
| **Question** | Can we build one trustworthy Europe-wide WNV panel? | Can we predict next season's regional risk — and keep it reliable where the model was never trained? | How many cases already exist but are not yet reported? |
| **Contribution** | The dataset itself (a citable, reusable artifact) | First transferable seasonal risk model for European WNV | First delay-aware short-term forecasting system for European WNV |
| **Data** | Six harmonised sources, NUTS3 × week, 2015–2025 (2011–2014 gap documented) | Public Farooq & Semenza panel (2007–2024) — real data available now — upgraded by the Paper 1 panel | ECDC official snapshots (2015–2020) plus the archived weekly app (2021–2026) |
| **Method** | Data engineering + validation (no prediction claims) | Supervised classifiers + uncertainty/domain-shift diagnostics across countries and years | Hierarchical Bayesian + ML completeness model, rolling-origin backtest |
| **Deliverables** | Dataset with DOI, codebook, repo | Publication, code, preprint | Publication, vintage dataset, code |
| **Target journal** | *Scientific Data* | *GeoHealth* / *One Health* / *BMC Infectious Diseases* | *Eurosurveillance*, extended version *PLOS Computational Biology* |
| **Timeline** | Oct–Dec 2026 | See §5 | See §5 |
| **Detailed plan** | `papers/paper-1-data-panel/PLAN.md` | `papers/paper-2-transferability/PLAN.md` | `papers/paper-3-nowcasting/PLAN.md` |

### Paper 1 — The data panel
Builds one table: one row per small administrative region (NUTS3, province-sized) per week, combining human cases, climate, water and wetland characteristics, land cover, and population — with every gap explicitly documented. Adds the features nobody has shipped before: **seasonal surface-water dynamics** (temporary water, summer standing water, rice and wetland fractions), which are the landscape component of *Culex* mosquito breeding habitat. Validated against ECDC's own reports, an independent published panel, and by reproducing one already-published result. No model claims — this is the foundation the other two papers stand on.

### Paper 2 — Transferability (provisional title: *Transferable forecasts of West Nile virus risk in Europe*)
Predicts, for each region and forthcoming season, the **probability of at least one reported locally acquired human case** (secondary outcome: seasonal case counts), and tests whether that prediction survives transfer to regions and countries excluded from development. Re-runs an already-built experiment framework (prototyped on synthetic data) on real data: temporal holdout, whole-country holdout, leave-one-country-out, emergence in previously unaffected regions, ensemble uncertainty, distribution-shift diagnostics, fixed surveillance budgets, and calibration. Adds one experiment unique to this programme: **models evaluated against "as reported at the time" labels rather than final labels**, which links this paper to Paper 3's finding that labels move. The public Farooq & Semenza panel makes real-data work possible before the Paper 1 panel is finished.

### Paper 3 — Nowcasting
Demonstrates and corrects the reporting delay. The motivating evidence is measured, not rhetorical: comparing the ECDC weekly report of **7 August 2025** with that of **27 September 2025**, Napoli showed 4 confirmed cases in August and 72 by late September; 23 of the 26 then-affected regions were revised upward; the number of affected areas grew from 26 to 128. Because the size of the later revision cannot be guessed from the visible count (rank correlation 0.07), the correction must model the reporting process itself. Five methods are implemented, from the naive baseline through a hierarchical Bayesian model to an ML completeness model, evaluated by rolling-origin backtest with standard epidemic-forecast scores, and finished with an operational result: how many days earlier an alert threshold fires. In the programme's agreed order this is a follow-on to the transferable-forecasting paper, with prospective validation planned for the **2027 transmission season** — a hard deadline, since the system must be running before that season begins.

---

## 4. Dependencies and sequence

```
Paper 1 (data panel)
   ├──> Paper 2 (transferable forecasting)  needs features and derived columns
   └──> Paper 3 (delay-aware short-term)    needs region keys and population layer

Available independently of the panel:
   public Farooq & Semenza panel (2007–2024)   real data for Paper 2 immediately
   ECDC Atlas open API (2015–2020)             official NUTS3 × week human + animal counts
   weekly report app, archived (2021–2026)     the current-era capture
```

Two consequences that shape the work plan:

1. **Only the 2021+ capture is time-critical.** The weekly app must be archived every week of the season; unharvested weeks are lost permanently. The 2015–2020 data is not time-critical — it can be pulled on demand from ECDC's official API.
2. **Paper 2 no longer waits for Paper 1.** Real data is available today (public panel), so modelling starts now and the panel upgrades the features later — which also satisfies the programme's agreed order, with the transferable-forecasting paper first.

---

## 5. Timeline and milestones

| When | Paper 1 (panel) | Paper 2 (transferable forecasting) | Paper 3 (delay-aware short-term) |
|---|---|---|---|
| **Oct 2026** | Scope sign-off; accounts (CDS, Earth Engine, Zenodo); Atlas API extractor; Italy × 2024 vertical slice | Real-data run on the public panel starts; feature-constructibility list finalised | Weekly capture running; official 2015–2020 snapshots pulled |
| **Nov 2026** | Full acquisition and harmonisation across countries; validation | Experiments 1–3 on the public panel | Delay estimation; baselines and hierarchical model |
| **Dec 2026** | Documentation, Zenodo DOI, descriptor submitted | Panel v1 lands; feature matrix rebuilt on the programme's own panel | ML component and operational analysis; preprint |
| **Jan 2027** | — | Experiments 1–9 complete; results frozen | Analysis complete; manuscript drafted |
| **Feb–Apr 2027** | — | Preprint posted; manuscript submitted | Manuscript submitted |

**Sequencing.** The programme email treats the transferable-forecasting paper as the first publication and the delay-aware work as a follow-on with prospective validation in the 2027 season; in this repository they are Paper 2 and Paper 3 because Paper 1 is the dataset they consume. Whether the dataset is published as its own data descriptor is an open decision (§7). The only hard deadline is 2027: the nowcasting system must be running before that season begins.

**Milestone gates:** Paper 1 has a hard gate after the Italy × 2024 vertical slice — if the pipeline cannot join the sources cleanly on one country-year, the design is fixed before scaling. Paper 3 has a go/no-go after its baselines phase: if the correction adds nothing over the naive baseline, the negative result is documented and effort redirects to Paper 2.

---

## 6. Current status (13 October 2026)

**Where the programme stands.** Paper 1 (the dataset) is under construction;
Papers 2 and 3 have frozen plans and their data lined up, but no results yet.

| Paper | Stage reached |
|---|---|
| 1 — Data panel | **Build and validation.** Scope approved by the programme lead; every source accessible; the first end-to-end slice is built and passes. Remaining: the climate layer, then all countries. |
| 2 — Transferability | **Ready to start.** Plans frozen, the public panel is in hand; work begins on that panel while Paper 1's own panel is finished. |
| 3 — Nowcasting | **Collection current, analysis not started.** Its irreplaceable input — the weekly report archive — is up to date as of 13 October 2026 ([`data/README.md`](data/README.md)); no results yet. |

**Done:**
- Every data route verified without a data request: the ECDC Atlas REST API
  (2015–2020, human plus bird and equid counts), the weekly report app (2021–2026),
  and the published Farooq & Semenza panel, which makes Paper 2 startable now.
- 30 weekly vintages archived (2024, 2025, 2026) and parsed; the revision evidence
  reproduced in the test suite (`make test`, 8/8) — Napoli 4→72, 23 of 26 regions
  revised, 26→128 regions.
- All three platform accounts live and verified: Copernicus CDS (climate), Google
  Earth Engine (water), Zenodo (release).
- The Italy × 2024 vertical slice built and passing: 107 of 107 regions joined
  across boundaries, population, water and outcome with zero unmatched keys — the
  proof that the panel assembles at European scale
  ([`notes/42-methods-panel.md`](notes/42-methods-panel.md)).
- Water features validated against the water bodies they should find; the first
  signal (affected Italian regions carry twice the inter-annual water variability)
  recorded as a hypothesis, not a finding.

**Next:** the climate layer joins the slice, then a second country — where
non-Italian region codes are actually tested — then the European build. Capture is
on demand, not scheduled (decision 2026-10-13). The live task list is
[`notes/10-active.md`](notes/10-active.md).

---

## 7. Decisions and resources needed

| Item | From whom | Why it blocks |
|---|---|---|
| Journal target confirmation for each paper | Supervisor | Determines length, formatting, and preprint timing |
| Scope freeze (five decisions) | Programme lead | Nothing should be built before it |
| Dataset publication status: standalone data descriptor or supporting artifact of the forecasting paper | Programme lead + supervisor | Decides publication order and effort split |
| Animal/vector follow-on scope (the "additional warning" study) | Supervisor | Depends on veterinary and entomological input |
| Collaborator outreach: epidemiological, veterinary, entomological | Zoi | Strengthens the forecasting study and its follow-on |
| Confirmation of roles (who owns which paper) | Supervisor | Authorship order and workload planning |
| Judgment on the water-feature interpretation | The clinician | Whether the proxy framing is clinically meaningful |

*Roles are recorded in each paper's plan once confirmed. The transferability framework was authored by Nikos Christakis (University of Nicosia) and remains attributed there.*

---

## 8. Risk summary (detail in each paper's plan)

| Risk | Papers affected | Mitigation |
|---|---|---|
| Archive snapshot density varies by season | 3 | Backtest on the verified seasons (2018, 2024–2026); self-archive from now on |
| Water products end in 2021 for year-specific data | 1, 2 | Use seasonal climatology; document it; upgrade when CLMS "Water Bodies" lands |
| A competitor publishes similar work | 2 (medium), 3 (low–medium) | Preprint as soon as results exist; the vintage dataset and panel establish priority |
| Scope creep from One-Health layers | 1 | Animal/vector layers deferred to v2 by decision |
| Synthetic-prototype conclusions overfit to simulated data | 2 | Real panel is the substrate; prototype is appendix-only and must drop `surveillance_intensity` |

---

## 9. Document map — what to read, and when

| If you want to... | Read |
|---|---|
| Understand the whole programme in 10 minutes | This file |
| Understand the repository architecture and data flow | `docs/architecture.md` |
| Recall settled decisions (indexed by memory) | `notes/05-standing-decisions.md` |
| Browse the project wiki (agent-maintained knowledge layer; schema in `AGENTS.md`) | `notes/00-index.md` |
| See the vision for Paper 1 in detail (scope, sources, water features, phases) | `papers/paper-1-data-panel/PLAN.md` |
| Sign off (or review) the Paper 1 scope — draft ready | `papers/paper-1-data-panel/SCOPE.md` |
| See Paper 3's full methods (nowcasting), phases, glossary | `papers/paper-3-nowcasting/PLAN.md` |
| See the nowcasting clinical evidence and how it maps to the four requirements | `papers/paper-3-nowcasting/SCIENTIFIC-CASE.md` |
| See what is already published on nowcasting and where the novelty sits | `papers/paper-3-nowcasting/LITERATURE-REVIEW.md` |
| Get a non-technical explanation to share | `papers/paper-3-nowcasting/PLAIN-LANGUAGE-EXPLAINER.md` or `project-summary.pdf` |
| See Paper 2's design and its unique experiments | `papers/paper-2-transferability/PLAN.md` |
| Know what is in `data/` and where it came from | `data/README.md` |
| Work with the synthetic prototype (not real data) | `papers/paper-2-transferability/sandbox/README.md` |

**Reading order for a newcomer:** this file → Paper 1 plan → Paper 2 plan → Paper 3 plan.

---

## 10. Conventions

- One folder per paper under `papers/`; each has its own `PLAN.md`.
- Code follows the layout in `docs/architecture.md`; run `make test` before committing.
- Durable decisions are recorded in `notes/` and indexed by the local memory system as the `west-nile` collection.
- Anything synthetic or prototype-only is labelled in its filename or folder (`sandbox/`) and must never be presented as a finding.
- Data lives under `data/`, one folder per dataset family, each documented in `data/README.md`.
- Novelty claims are written as "to our knowledge, at the time of writing" and backed by a date-stamped search record.
- Every real-world fact quoted from the data carries its source and retreival date.
