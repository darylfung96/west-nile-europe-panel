# The Scientific Case for Nowcasting (Concept B, Paper 3) — Evidence for a Medical Audience

**Purpose of this document.** This one-pager states the scientific contribution of the West Nile virus nowcasting project, shows evidence that already exists today, and maps each element to the four requirements set out for us: reliable estimation across countries, changing reporting patterns, rigorous validation, and measurable value for a defined public-health decision.

---

## 1. Preliminary evidence that exists today

We compared two archived versions of the official ECDC weekly West Nile virus report for the 2025 transmission season: the version published on 7 August 2025 and the version published on 27 September 2025. Both list, for every affected small administrative region (a "NUTS 3" region, roughly a province), the cumulative number of human cases reported so far that season. Seven weeks apart, the difference between them measures how much the official picture had to be revised upward after the fact.

**Finding 1: the understatement is large.** Across the 26 regions that were already reporting cases on 7 August, the total count rose from 99 to 599 cases by 27 September, a 6.1-fold increase. The median region grew by a factor of 6.8. At the moment when public health decisions were being taken in August, the official data represented roughly one sixth of the burden that was eventually recorded.

| Region | Country | Cases on 7 Aug 2025 | Cases on 27 Sep 2025 | Growth |
|---|---|---|---|---|
| Latina | Italy | 43 | 207 | 4.8x |
| Napoli | Italy | 4 | 72 | 18.0x |
| Larisa | Greece | 5 | 42 | 8.4x |
| Oristano | Italy | 1 | 29 | 29.0x |
| Caserta | Italy | 12 | 39 | 3.3x |
| Roma | Italy | 2 | 29 | 14.5x |
| Milano | Italy | 1 | 23 | 23.0x |

**Finding 2: the geographic footprint expanded five-fold while the numbers were being revised.** The number of affected areas listed rose from 26 to 128 between the two dates. A decision made on 7 August was made on a map that omitted roughly four fifths of the areas that would be affected by late September.

**Finding 3: the delay is not uniform across countries.** Over the same seven weeks, the total count grew 6.7-fold in Italy and 3.8-fold in Greece, while Romania and Bulgaria showed no upward revision at all. Within Italy, individual regional growth factors ranged from 3.2-fold to 29-fold. This heterogeneity is the central scientific problem: no single correction factor can work across a continent.

**Finding 4: the understatement cannot be guessed from the numbers themselves.** Among these 26 regions, the size of the later upward revision was essentially uncorrelated with the number of cases already visible (rank correlation 0.07). In plain terms, a region showing 2 cases in August was just as likely to be revised five-fold as a region showing 40 cases. This is the finding that justifies the modelling work: because the missing burden is not a simple function of the observed count, it can only be recovered by modelling the reporting process itself.

**Important caveat, stated honestly.** These are two snapshots from one season, and 27 September is not the end of that season, so these figures are a lower bound on the eventual revision. The full project will repeat this analysis using every archived weekly report, across multiple seasons, with formal uncertainty.

---

## 2. The scientific contribution, in four parts

Each part answers one requirement, and each is testable rather than rhetorical.

### Part 1 — Reliable estimation across countries

**Requirement:** the method must work across national surveillance systems that differ in case definitions, laboratory capacity, and reporting chains.

**Contribution:** a hierarchical statistical model that estimates the reporting delay jointly for all countries while allowing each country its own delay profile, with partial pooling so that countries with sparse data borrow strength from the European pattern. This transforms a set of national counts that are not directly comparable into comparable estimates with quantified uncertainty.

**How it will be proven:** leave-one-country-out validation — fit the model with a country excluded, then test whether its estimate for that excluded country would have been reliable. Very few surveillance models in this field are tested this way.

### Part 2 — Adapting to changing reporting patterns

**Requirement:** reporting behaviour is not constant; it changes within seasons, between seasons, and after shocks such as the COVID-19 pandemic.

**Contribution:** the delay structure is modelled as time-varying rather than assumed fixed. We will quantify how much accuracy is lost by assuming a constant delay, and we will test the hypothesis of "surveillance congestion" — that reporting slows precisely during the busiest weeks of an outbreak, so that the data are least complete exactly when they matter most. This is a substantive epidemiological finding, not merely a technical correction.

**How it will be proven:** direct comparison of models with fixed versus time-varying delay on historical seasons; measurement of the systematic distortion of the epidemic curve (peak height and peak timing) caused by delayed reporting, with the curve corrected by our estimates.

### Part 3 — Rigorous validation

**Requirement:** the estimates must be validated instead of asserted.

**Contribution:** three layers of validation. First, a rolling-origin backtest in which the model is repeatedly placed in a past week with only the data that existed at that time, then scored against what finally became true. Second, calibration assessment using the standard metrics of epidemic forecasting: the weighted interval score, and the coverage of the 95 percent uncertainty ranges, which must actually contain the truth about 95 percent of the time. Third, a pre-registered prospective evaluation of the coming transmission season, in which the protocol, the metrics, and the success criteria are registered publicly in advance and the system issues weekly estimates that are later scored against the final data.

**How it will be proven:** published protocols, open code, and an openly licensed benchmark dataset of the historical report versions, so that any group can reproduce or challenge our numbers.

### Part 4 — Measurable value for a defined public-health decision

**Requirement:** the contribution must be tied to a specific decision, not to general "usefulness".

**The defined decision:** blood safety. European legislation — Commission Directive 2014/110/EU, under the Blood Directive 2004/33/EC — requires Member States to defer donors, or to test donations, in areas where West Nile virus transmission is ongoing, and the accompanying EU case definition (Commission Implementing Decision 2018/945) specifies which cases count. These are precisely the legal instruments that the official ECDC surveillance report itself references, which makes the decision formally defined and externally auditable rather than convenient. The clinical stake is real: transfusion-transmitted West Nile virus is uncommon but can cause severe neuroinvasive disease in immunocompromised and transplanted recipients, which is the reason the legislation exists.

**Contribution and how it will be proven:** using the corrected estimates, we will measure how many days earlier the region-level trigger for deferral or testing would have been crossed, compared with the raw reported counts. Because 27 September is not season end, the Napoli example is a lower bound: the raw data showed 4 cases on 7 August and 72 by late September. We will additionally estimate, with explicit assumptions and sensitivity analysis, how many potentially infectious donations would have fallen inside the earlier-triggered window. This converts a statistical improvement into a quantified patient-safety outcome, which is the form of evidence a clinical audience can act on.

---

## 3. What is already proven, versus what the project will prove

| Claim | Status |
|---|---|
| Official European West Nile virus counts understate the eventual burden several-fold at the time decisions are taken | **Already demonstrated** with the 2025 season comparison above |
| The understatement differs between countries and cannot be predicted from the observed count or corrected by a single factor | **Already demonstrated** in descriptive form |
| A model can recover the missing burden accurately and with honest uncertainty | **To be demonstrated** by the project (Part 3) |
| The corrected estimates would trigger blood-safety measures earlier | **To be measured** by the project (Part 4) |
| Transfusion exposures avoided, in numbers | **To be estimated** with stated assumptions and sensitivity analysis, not asserted as fact |

---

## 4. One-sentence statement of the contribution

This project will provide the first validated system for estimating, in real time and across European countries, how many West Nile virus cases have actually occurred despite incomplete reporting, and it will quantify the value of that correction for the legally defined blood-safety decision — supported by an openly published benchmark dataset, pre-registered prospective validation, and fully reproducible code.
