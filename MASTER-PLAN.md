# Master Plan — West Nile Virus in Europe

**Status:** Active. Plans complete for all three papers; execution begins October 2026.
**Last updated:** 9 October 2026.
**Audience:** anyone joining or reviewing the programme — supervisor, clinician, new collaborator, future session.

---

## 1. The programme in one paragraph

West Nile virus is spreading northward in Europe and every summer poses the same two problems for public health. First, the official case numbers are wrong while the season is unfolding, because cases take weeks to travel from laboratory to national authority to the European database — so decisions are made on numbers that will later double or multiply twenty-fold. Second, no risk model built for one country is currently known to work in another, so each country builds its own and nobody can say whether a model trained on Italian data would have warned Germany in time. This programme addresses both, in order: it first builds one harmonised, validated, openly published dataset covering Europe at small-region resolution; it then uses that dataset to build and test a system that corrects the delayed counts in real time; and finally it tests whether risk models transfer across countries and whether they can tell us when they should not be trusted.

---

## 2. Why this disease, and why Europe

- **It is already here and expanding.** Reported cases have moved northward into Germany, the Netherlands and Austria over the last decade, and 2018 and 2022–2024 were large seasons.
- **The data exists but is fragmented across six systems** — human cases (ECDC), animal outbreaks (EFSA/ADIS, WOAH), mosquito occurrence (VectorNet), climate (Copernicus), land and water (Copernicus, CORINE), population (Eurostat). Nobody has merged them into one usable, documented panel.
- **The methodological gaps are verified, not assumed.** Structured searches of PubMed, Europe PMC (including preprints and full text), GitHub and the open web were run on 30 September 2026 and 9 October 2026 and will be date-stamped in each paper's supplementary material.

---

## 3. The three papers

| | **Paper 1 — The Data Panel** | **Paper 2 — Nowcasting** | **Paper 3 — Transferability** |
|---|---|---|---|
| **Question** | Can we build one trustworthy Europe-wide WNV panel? | How many cases already exist but are not yet reported? | Does a risk model trained here work there? |
| **Contribution** | The dataset itself (a citable, reusable artifact) | First delay-aware nowcasting system for European WNV | First cross-country transferability test for European WNV |
| **Data** | Six harmonised sources, NUTS3 × week, 2011–2025 | Weekly report vintages (archived snapshots) | The Paper 1 panel; optional Farooq/Semenza panel for 2007–2010 |
| **Method** | Data engineering + validation (no prediction claims) | Hierarchical Bayesian + ML completeness model, rolling-origin backtest | Supervised classifiers + uncertainty/domain-shift diagnostics across countries and years |
| **Deliverables** | Dataset with DOI, codebook, repo | Publication, vintage dataset, code | Publication, code, preprint |
| **Target journal** | *Scientific Data* | *Eurosurveillance*, extended version *PLOS Computational Biology* | *GeoHealth* / *One Health* / *BMC Infectious Diseases* |
| **Timeline** | Oct–Dec 2026 | Oct 2026 – Feb 2027 | Dec 2026 – Apr 2027 |
| **Detailed plan** | `papers/paper-1-data-panel/PLAN.md` | `papers/paper-2-nowcasting/PLAN.md` | `papers/paper-3-transferability/PLAN.md` |

### Paper 1 — The data panel
Builds one table: one row per small administrative region (NUTS3, province-sized) per week, combining human cases, climate, water and wetland characteristics, land cover, and population — with every gap explicitly documented. Adds the features nobody has shipped before: **seasonal surface-water dynamics** (temporary water, summer standing water, rice and wetland fractions), which are the landscape component of *Culex* mosquito breeding habitat. Validated against ECDC's own reports, an independent published panel, and by reproducing one already-published result. No model claims — this is the foundation the other two papers stand on.

### Paper 2 — Nowcasting
Demonstrates and corrects the reporting delay. The motivating evidence is measured, not rhetorical: comparing the ECDC weekly report of **7 August 2025** with that of **27 September 2025**, Napoli showed 4 confirmed cases in August and 72 by late September; 23 of the 26 then-affected regions were revised upward; the number of affected areas grew from 26 to 128. Because the size of the later revision cannot be guessed from the visible count (rank correlation 0.07), the correction must model the reporting process itself. Five methods are implemented, from the naive baseline through a hierarchical Bayesian model to an ML completeness model, evaluated by rolling-origin backtest with standard epidemic-forecast scores, and finished with an operational result: how many days earlier an alert threshold fires.

### Paper 3 — Transferability
Tests whether WNV occurrence models generalise across space and time — the question that determines whether "AI for WNV" is deployable or academic. Re-runs an already-built experiment framework (currently prototyped on synthetic data) on the real panel: temporal holdout, whole-country holdout, leave-one-country-out, emergence in previously unaffected regions, ensemble uncertainty, distribution-shift diagnostics, fixed surveillance budgets, and calibration. Adds one experiment unique to this programme: **models evaluated against "as reported at the time" labels rather than final labels**, which links the transferability question to Paper 2's finding that labels move.

---

## 4. Dependencies and sequence

```
Paper 1 (data panel)
   ├──> Paper 3 (transferability)   needs the panel's features and derived columns
   └──> Paper 2 (nowcasting)        needs the panel's region keys and population layer

Independently, from day one:
   Paper 2's vintage harvester       needs only the ECDC weekly reports, not the panel
```

Two consequences that shape the work plan:

1. **Paper 2's raw asset is already being collected** and does not wait for Paper 1. Start the harvester immediately and run it weekly; every week of delay is a week of vintage data lost forever.
2. **Paper 3 depends on Paper 1**, so Paper 3 begins modelling only after the panel reaches v1 (target: December 2026). Its sandbox runs now.

---

## 5. Timeline and milestones

| When | Paper 1 | Paper 2 | Paper 3 |
|---|---|---|---|
| **Oct 2026** | Scope frozen; repo + accounts; ECDC data request submitted; Italy × 2024 vertical slice | Harvester built; all available archive snapshots pulled; weekly self-archiving starts | Sandbox re-checked; feature-constructibility list finalised |
| **Nov 2026** | Full acquisition and harmonisation across countries; validation | Delay estimation (Phase 2); baselines and hierarchical model (Phase 3) | (waiting on panel) |
| **Dec 2026** | Documentation, Zenodo DOI, manuscript submitted | ML component and operational analysis (Phase 4); preprint | Panel v1 in hand; feature matrix built |
| **Jan 2027** | — | Manuscript submitted | Experiments run |
| **Feb–Apr 2027** | — | — | Preprint, then submission |

**Milestone gates:** Paper 1 has a hard gate after the Italy × 2024 vertical slice — if the pipeline cannot join the sources cleanly on one country-year, the design is fixed before scaling. Paper 2 has a go/no-go after Phase 3: if the correction adds nothing over the naive baseline, the negative result is documented and effort redirects to Paper 3.

---

## 6. Current status (9 October 2026)

**Done:**
- Feasibility verified: ECDC's weekly report application is archivable and parseable; two 2025 vintages already harvested and compared (`data/vintages/`).
- The revision evidence quantified (Napoli 4→72; 23 of 26 regions revised; 26→128 regions).
- Alternative real data sources verified, including ECDC's queryable ArcGIS *hosted* layers and an independent published NUTS3 panel (Farooq & Semenza) for cross-validation.
- Water-feature datasets identified and their novelty checked (no European study uses seasonal satellite water dynamics as WNV features; the closest work is Californian).
- Plans written for all three papers; document structure refactored (this file).

**Next, in order:**
1. Freeze the five scope decisions (`papers/paper-1-data-panel/PLAN.md` §2) into `SCOPE.md`.
2. Create repository, accounts (Copernicus CDS, Earth Engine, Zenodo), and pipeline skeleton.
3. Submit the ECDC data request (running in the background).
4. Build the Italy × 2024 vertical slice end-to-end.
5. Start the vintage harvester and run it weekly from now on.

---

## 7. Decisions and resources needed

| Item | From whom | Why it blocks |
|---|---|---|
| Journal target confirmation for each paper | Supervisor | Determines length, formatting, and preprint timing |
| Scope freeze (five decisions) | Programme lead | Nothing should be built before it |
| Authorisation to submit the ECDC data request | Supervisor | Could shortcut the human-case data track entirely |
| Confirmation of roles (who owns which paper) | Supervisor | Authorship order and workload planning |
| Judgment on the water-feature interpretation | The clinician | Whether the proxy framing is clinically meaningful |

*Roles are recorded in each paper's plan once confirmed. The transferability framework was authored by Nikos Christakis (University of Nicosia) and remains attributed there.*

---

## 8. Risk summary (detail in each paper's plan)

| Risk | Papers affected | Mitigation |
|---|---|---|
| Archive snapshot density varies by season | 2 | Backtest on the verified seasons (2018, 2024–2026); self-archive from now on |
| Water products end in 2021 for year-specific data | 1, 3 | Use seasonal climatology; document it; upgrade when CLMS "Water Bodies" lands |
| A competitor publishes similar work | 2 (low–medium), 3 (medium) | Preprint as soon as results exist; the vintage dataset and panel establish priority |
| Scope creep from One-Health layers | 1 | Animal/vector layers deferred to v2 by decision |
| Synthetic-prototype conclusions overfit to simulated data | 3 | Real panel is the substrate; prototype is appendix-only and must drop `surveillance_intensity` |

---

## 9. Document map — what to read, and when

| If you want to... | Read |
|---|---|
| Understand the whole programme in 10 minutes | This file |
| See the vision for Paper 1 in detail (scope, sources, water features, phases) | `papers/paper-1-data-panel/PLAN.md` |
| See Paper 2's full methods, phases, glossary | `papers/paper-2-nowcasting/PLAN.md` |
| See Paper 2's clinical evidence and how it maps to the four requirements | `papers/paper-2-nowcasting/SCIENTIFIC-CASE.md` |
| See what is already published on nowcasting and where the novelty sits | `papers/paper-2-nowcasting/LITERATURE-REVIEW.md` |
| Get a non-technical explanation to share | `papers/paper-2-nowcasting/PLAIN-LANGUAGE-EXPLAINER.md` or `project-summary.pdf` |
| See Paper 3's design and its unique experiments | `papers/paper-3-transferability/PLAN.md` |
| Know what is in `data/` and where it came from | `data/README.md` |
| Work with the synthetic prototype (not real data) | `papers/paper-3-transferability/sandbox/README.md` |

**Reading order for a newcomer:** this file → Paper 1 plan → Paper 2 plan → Paper 3 plan.

---

## 10. Conventions

- One folder per paper under `papers/`; each has its own `PLAN.md`.
- Anything synthetic or prototype-only is labelled in its filename or folder (`sandbox/`) and must never be presented as a finding.
- Data lives under `data/`, one folder per dataset family, each documented in `data/README.md`.
- Novelty claims are written as "to our knowledge, at the time of writing" and backed by a date-stamped search record.
- Every real-world fact quoted from the data carries its source and retreival date.
