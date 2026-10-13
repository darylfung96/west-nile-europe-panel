# Project Plan (Paper 3): Real-Time Correction of West Nile Virus Surveillance Counts in Europe

**Status:** Approved to proceed after feasibility checks (30 September 2026). In the programme's agreed order this is a follow-on to the transferable-forecasting paper, with prospective validation planned for the 2027 transmission season.
**Target output:** One peer-reviewed publication, one open dataset, one public code repository.
**Estimated duration:** 14 to 16 calendar weeks, assuming roughly half-time effort.

---

## 1. Summary in one paragraph

When a person is infected with West Nile virus, their case does not appear in the official European surveillance database on the day they get sick. The case travels through doctors, laboratories, and health authorities first, which routinely takes three to five weeks. This means that every week, the most recent numbers in the database look artificially low, and decisions such as blood-donation screening and mosquito control are being made on incomplete data without anyone knowing how incomplete they are. This project will build and validate a statistical and machine learning system that estimates, every week and for every affected European region, how many cases have *really* occurred once late-arriving reports are accounted for. We call this "nowcasting": estimating the present correctly rather than predicting the future. Nobody has built such a system for West Nile virus in Europe, and our feasibility checks have confirmed that the historical data needed to build and test it is publicly available. The deliverables are a publication in a public-health journal, an openly licensed dataset of archived weekly report snapshots, and reproducible code.

---

## 2. The problem we solve, with a real example

Public health agencies report West Nile virus cases week by week during the transmission season (roughly June to November). Because of confirmation and reporting delays, the numbers for recent weeks keep growing after the fact. We demonstrated this concretely during the feasibility check: the European Centre for Disease Prevention and Control (ECDC) publishes a weekly online report that lists, for every affected small administrative region (called a "NUTS 3 region", a province-sized unit), the cumulative number of confirmed and probable human cases in the current season. By comparing the archived version of that report from 7 August 2025 with the archived version from 27 September 2025, we found the following changes for regions that were already affected in August:

| Region | Confirmed cases on 7 Aug 2025 | Confirmed cases on 27 Sep 2025 |
|---|---|---|
| Napoli (Italy) | 4 | 72 |
| Caserta (Italy) | 12 | 39 |
| Milano (Italy) | 0 | 23 |
| Larisa (Greece) | 4 | 32 |

Twenty-three of the twenty-six regions that were already affected in August were revised upward by late September. In other words, an official who looked at the data on 7 August saw Napoli with 4 cases; the true eventual number was 72. Our system would have estimated a number close to the truth on 7 August, together with an honest range of uncertainty. That gap between "what the data showed" and "what was really happening" is exactly what this project measures, models, and corrects.

---

## 3. What this project will deliver

1. **A peer-reviewed publication** describing the first nowcasting system for West Nile virus in Europe, with a rigorous test of how well it would have performed in past seasons.
2. **An open dataset**: a digitized archive of successive weekly snapshots ("vintages") of the ECDC West Nile virus reports, from 2024 to 2026, plus whatever earlier seasons we can recover. This dataset does not currently exist anywhere in the public domain, and it is a citable contribution in its own right.
3. **A public code repository** containing the harvesting scripts, the models, and the evaluation pipeline, so that every number in the paper can be reproduced by anyone.

**The exact scientific claim we will make:** "To our knowledge, at the time of writing, no published study performs real-time nowcasting of West Nile virus surveillance counts in Europe; this is the first, and we provide a benchmark against which future systems can be compared."

---

## 4. Why this is novel (verified before committing)

Analogous systems exist for the United States: a 2019 study in *JAMA Network Open* modelled reporting delays for West Nile virus in New York State, and a 2024 study in *Royal Society Open Science* built a real-time estimation system for Colorado. In Europe, reporting delays are mentioned in ECDC documents only as a known limitation; no study corrects for them. We verified this with structured literature searches (PubMed, Europe PMC, GitHub, and web search engines, run on 30 September 2026) and will date-stamp those searches in the paper's supplementary material, which is the standard way to support a novelty claim. The main intellectual competitors in this space (a European research group building early-warning systems for mosquito-borne diseases, based in Greece) have so far published only Greece-scoped risk models without delay correction, which we will cite and differentiate from.

---

## 5. Data: what we use and where it comes from

| Data | What it contains | Source | Status |
|---|---|---|---|
| Weekly report vintages, 2021–2026 | Cumulative probable and confirmed human case counts per region, as reported on each weekly date | Archived copies of the ECDC weekly report application (public web archive plus our own weekly archiving from now on) | **Verified available**; harvest script to be built |
| **Official weekly snapshots, 2015–2020** | The same season-cumulative counts as ECDC itself stored them — one dataset per week | ECDC Atlas open API (`CURRENT.WNF.WEEKLY` and the dated snapshot datasets) | **Verified available**; extractor to be built |
| Country-level tables by week of illness onset | Cases tabulated by the week people fell ill, as known at each publication date | Older weekly PDF reports from 2018 and nearby seasons | Spot check planned in Phase 2 |
| Population and region metadata | Region codes, country codes, population sizes | Eurostat and standard geographic reference tables | Publicly available |
| Optional weather covariates | Weekly temperature and rainfall per region, used in the most advanced model variant | Copernicus climate data service | Publicly available; optional |

Two clarifications about what the data can and cannot support. First, the weekly reports give cumulative season totals per region, not a breakdown by the week each person fell ill; therefore, at region level we will nowcast the region's eventual season total, and the classic week-by-week analysis will be done at country level using the older PDF reports, where possible. Second, for 2015–2020 the revision history comes from ECDC's **own** stored weekly snapshots (better provenance than web-archive captures); for 2021 onward we archive the weekly report application ourselves, every week of the season, so that every future season is fully covered.

---

## 6. Method: what the models actually do

We will implement five methods, from simplest to most sophisticated, because the scientific question is not only "can we correct the counts" but "how much does each layer of sophistication buy us".

1. **The naive baseline (what practice amounts to today):** assume that the number currently in the database is the final number. This baseline is important because it quantifies, in the paper, exactly how misleading current practice is.
2. **The classical statistical nowcast:** estimate the historical delay pattern (for example: "by one week after illness, only 20 percent of cases have arrived in the database; by four weeks, 95 percent"), and inflate today's incomplete recent counts accordingly. This is a well-established technique in other diseases; our contribution is building it for West Nile virus in Europe.
3. **The hierarchical nowcast:** the delay pattern is not the same everywhere or at all times. Laboratories are busier during the August peak, and some countries report faster than others. This model lets the delay pattern vary by country and by week of season, while borrowing strength across the whole of Europe through partial pooling, a standard statistical technique that prevents small regions from producing unstable estimates.
4. **The machine learning completeness model:** a gradient-boosted tree model (XGBoost, a widely used tabular machine learning method) is trained on historical data to predict, for each region and week, the expected *completeness fraction* — the share of eventual cases that have already arrived — from features such as week of season, country, how quickly reports arrived in the previous two weeks, and whether counts are currently rising. The predicted completeness then drives the inflation of today's counts. This is the "machine learning" component of the paper, and it is trained and evaluated in a strictly time-respecting manner so that no information from the future leaks into the past.
5. **The cautionary comparator:** a standard forecaster trained on final, corrected historical data, then run as if in real time. This shows how much published forecasting approaches degrade when confronted with the incomplete data that exists in reality, which strengthens the paper's argument for nowcasting.

**How we test everything.** We use "rolling-origin backtesting": we pretend it is a specific Friday in a past season, give the models only the data that existed on that Friday, record their estimates, then reveal what the final counts actually became, and score the difference. We repeat this for every Friday of every season we have vintages for. The scoring metrics are the standard ones used in epidemic modelling: the weighted interval score (which rewards both accurate estimates and honest uncertainty), the coverage of the 95 percent uncertainty ranges (a well-calibrated system's range should contain the truth 95 percent of the time), and systematic bias. The headline analysis is operational: in several European countries, blood banks trigger enhanced screening when a region exceeds a case threshold, and municipalities act at similar thresholds. We will measure how many *days earlier* the alarm fires when based on our corrected counts instead of the raw delayed ones. That number converts the statistical improvement into something a policy maker can act on.

---

## 7. Work plan, phases, and milestones

| Phase | Weeks | Work | Deliverable and milestone gate |
|---|---|---|---|
| Phase 0 — Harvesting infrastructure | 1–2 | Build the extractor for ECDC's official 2015–2020 weekly snapshot datasets (Atlas API) and the weekly capture script for the live 2021+ report; start weekly self-archiving immediately | Milestone M1: a tidy table of (region × as-of date × case counts) covering at least three seasons, stored in the repository |
| Phase 1 — Historical recovery | 3–5 | Spot check 2018-era PDF reports for week-of-onset tables; digitize what is recoverable; document snapshot density per season | Milestone M2: written data inventory stating exactly which seasons, countries, and dates are covered, with gaps made explicit |
| Phase 2 — Delay structure | 5–7 | Estimate revision and delay distributions by country and season; produce descriptive figures (the "Napoli curve" for each region) | Milestone M3: delay estimates with uncertainty, reviewed against known surveillance practice |
| Phase 3 — Baselines and hierarchical model | 7–10 | Implement methods 1–3; run the full rolling-origin backtest | Milestone M4: results tables and calibration plots; go/no-go decision on whether the correction adds value over the naive baseline |
| Phase 4 — Machine learning component and operational analysis | 10–12 | Implement method 4 (and 5); run the days-earlier alerting analysis | Milestone M5: complete results package |
| Phase 5 — Manuscript | 12–14 | Write the paper (target: *Eurosurveillance* for the applied result, with an extended methods version for *PLOS Computational Biology* as a fallback); post a preprint to establish priority | Preprint published before journal submission |
| Phase 6 — Submission and release | 14–16 | Journal submission; publish dataset with a permanent DOI on Zenodo; release code repository under an open license | Package submitted |

Phases 1 and 2 partially overlap by design, and the go/no-go gate at Milestone M4 protects the project: if the classical correction adds nothing over the naive baseline (which the Napoli example makes unlikely), we stop, document the negative result, and redirect effort to Paper 2 of the research portfolio rather than forcing a weak paper.

---

## 8. Risks and how we handle them

| Risk | Likelihood | Mitigation |
|---|---|---|
| Public archive snapshots are too sparse for some seasons | Medium | Backtest primarily on 2018, 2024, 2025, and 2026 where density is verified; start our own archiving now so every future season is complete; state coverage limits honestly in the paper |
| Week-of-onset detail is unavailable at region level | Certain (already established) | Region-level nowcasts target the season total; week-level analysis runs at country level from older PDFs; this is a stated scope decision, not a surprise |
| A competitor publishes a similar system before submission | Low to medium | Preprint as soon as Phase 4 results exist; the novel vintage dataset itself establishes priority; searches date-stamped |
| ECDC changes the weekly report format mid-season | Medium | The harvester is built defensively (it parses the embedded data structure and fails loudly with a warning rather than silently); archived copies protect against any change |
| Reviewers question the novelty of the method itself | Medium | Position the paper explicitly as the first *European application* with a new *benchmark dataset*, cite the US precedents prominently, and let the operational lead-time result carry the novelty |
| Data access (the weekly application) is withdrawn in future seasons | Low | All past vintages are already archived on our side; the pipeline survives the loss of the original source |

---

## 9. Resources needed

The computational requirements are modest: all models run on a standard laptop or a small cloud machine, and there are no paid data or service requirements. What the project needs is (1) approval to allocate roughly half-time effort for 14 to 16 weeks, (2) a public GitHub repository and a Zenodo account for the dataset (both free), and (3) one decision from the supervisor on the target journal before Phase 5 begins. No patient-level or confidential data is involved at any stage: all inputs are publicly published aggregate counts.

---

## 10. Glossary of terms used in this document

- **Nowcasting:** estimating how many cases have *already occurred* but are not yet visible in the data because reports are still arriving; the opposite emphasis from forecasting, which predicts cases that have not happened yet.
- **Reporting delay:** the time between a person falling ill and their case appearing in the official database.
- **Vintage:** one dated snapshot of the surveillance database as it looked on that day; comparing successive vintages reveals how counts are revised.
- **NUTS 3 region:** a small official administrative unit in the European Union, roughly the size of a province (for example, Napoli or Larisa).
- **Rolling-origin backtest:** a way of testing a real-time system on historical data by repeatedly pretending to be in the past and scoring the estimates against what finally became true.
- **Weighted interval score:** a standard scoring rule in epidemic modelling that judges both the accuracy of an estimate and the honesty of its uncertainty range.
- **Calibration / coverage:** a system is well calibrated when its stated 95 percent uncertainty ranges really do contain the eventual truth about 95 percent of the time.
- **XGBoost / gradient-boosted trees:** a widely used, well-understood machine learning method for tabular data; used here to predict how complete each week's reported count is expected to be.
- **Preprint:** a public, citable version of the paper posted before journal peer review, used to establish priority and invite feedback.
