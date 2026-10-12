# State of the Art in Epidemic Nowcasting (Paper 3) — Review and Implications for the Project

**Date of review:** 8 October 2026.
**Method:** structured searches of Europe PMC (which indexes PubMed, preprints, and open-access full text), GitHub, and general web search, using the terms recorded in the session log. Journals and years are given for every claim.

---

## 1. The dominant method family: Bayesian hierarchical nowcasting on the reporting triangle

Almost all serious operational nowcasting systems in 2026 belong to one family: a Bayesian hierarchical model fitted to a reporting triangle, in which the delay distribution is estimated jointly with the latent (true) incidence.

**The foundational method — NobBS.** "Nowcasting by Bayesian Smoothing" was published by McGough and colleagues in *PLoS Computational Biology* in 2020, and it remains in active operational use, including for the 2024 dengue outbreak in Puerto Rico reported in 2026. Its reference implementation is publicly available (`sarahhbellum/NobBS`). It estimates a smooth latent incidence curve and a delay distribution from the triangle.

**The current community framework — epinowcast.** The `epinowcast` project (MIT licensed, actively maintained, most recent commit October 2026) describes itself as a modular Bayesian framework for real-time infectious disease surveillance, providing nowcasting, reproduction number estimation, delay estimation, and forecasting from data subject to reporting delays, right-truncation, missing data, and incomplete ascertainment. It grew out of the German COVID-19 Nowcast Hub work on semi-mechanistic Bayesian nowcasting of hospital admissions. It is, in practical terms, the default backbone that a new European surveillance nowcasting project should build on, because using it makes our work directly comparable to methods reviewers already know.

**Related implementations.** `covidestim` (Bayesian nowcasting with adjustment for delayed and incomplete reporting) and the German Nowcast Hub baseline model are the other reference points, and the evaluation practice established by the German hub (`epiforecasts/eval-germany-sp-nowcasting`) — rolling-origin evaluation with weighted interval score and coverage — is the standard we should follow.

## 2. The 2026 frontier: four active directions

**Direction one — time-varying delay.** A 2026 paper in *Biometrics*, "Bayesian nowcasting for delay adjustments using time-varying parametric functions of cumulative reporting probability", introduces a Bayesian hierarchical model in which the cumulative reporting proportion is tracked with flexible parametric forms and its parameters evolve as stochastic processes, either random walks (for smoothness) or Ornstein-Uhlenbeck processes (for mean-reverting behaviour). In simulations across six scenarios it outperformed traditional nowcasting methods, and the authors emphasise that combining flexible parametric modelling with time-varying adjustment improves accuracy specifically in dynamic reporting environments. This is the closest published match to the requirement of handling changing reporting patterns.

**Direction two — standardised baselines and benchmarks.** The `epinowcast` team published a 2026 preprint, "Baseline nowcasting methods for handling delays in epidemiological data", together with an R package named `baselinenowcast`. The paper's stated motivation is that nowcasting methods are underused in practice because of complexity and technical barriers, and that methodological progress is hampered by the absence of standardised benchmarks. Their method was validated against the German Nowcast Hub baseline, tested on norovirus data from the UK Health Security Agency, and is explicitly intended to serve both as a straightforward method and as a benchmark against which new methods can be judged.

**Direction three — probabilistic deep learning.** A 2026 paper in *Epidemics*, "Fast and trustworthy nowcasting of dengue fever: a case study using attention-based probabilistic neural networks in São Paulo, Brazil", introduces NowcastPNN. It combines a statistical assumption (the true number of cases follows a negative binomial distribution) with an attention mechanism, and obtains uncertainty intervals by sampling from the predicted distribution and using Monte Carlo dropout. The authors report roughly a thirty percent reduction in proper scoring rule losses compared with the second-best state-of-the-art method. Importantly, they also report the model's main limitation: it requires a large training set, equivalent to two to four years of incidence counts, before it outperforms benchmarks, although it is computationally cheap and works with short input windows once trained.

**Direction four — cross-country delay characterisation in arboviruses.** A 2026 paper in the *American Journal of Tropical Medicine and Hygiene*, "Quantifying, Understanding, and Correcting for Delays in Routine Dengue Case Reporting in the Americas", compiled a longitudinal dataset of weekly Pan American Health Organization dengue reports covering 2022 to 2025 for 46 countries and territories, enabling quantification of delays of up to sixty weeks. It found that 91.4 percent of countries exhibit reporting delays; that the average time to reach the final case count was 13.9 weeks, with an interquartile range of 3 to 17 weeks; and that countries with lower disaster risk and smaller populations had fewer delays. Critically, it also found that when both outbreak size and severity are considered, severity exerts the stronger influence, resulting in fewer timely reports. The authors conclude that the marked heterogeneity across countries underscores the need to understand and correct for the causes of reporting delays.

## 3. Adjacent developments worth knowing

Joint or multivariate nowcasting is emerging, for example a 2026 *Statistics in Medicine* paper on jointly nowcasting severe acute respiratory illness and COVID-19 positives in Brazil, which is relevant if we later add animal or vector data streams. Data fusion with digital signals appears in a 2025 *PLoS Neglected Tropical Diseases* study combining official dengue surveillance with Google Trends in Brazil. Nowcasting has even been applied on the vector side, in a 2025 paper on mosquito abundance and malaria epidemics in South Korea. On the evaluation side, the 2026 Puerto Rico dengue preprint reports two lessons directly relevant to our design: that when cases are few, a model in which parameters are estimated jointly across groups outperforms independent estimation, and that years with more variable reporting delays produce higher uncertainty.

## 4. What this means for our project design

The honest conclusion is that we should not invent a new algorithm, and we do not need to. The credible approach is to adopt the established architecture, extend it in the two ways the doctors require, and be the first to apply it to this disease in this region.

| Component | What we adopt | Source to cite |
|---|---|---|
| Backbone model | Semi-mechanistic Bayesian nowcast fitted to the reporting triangle | `epinowcast` framework and the German Nowcast Hub method |
| Baseline for comparison | Standardised baseline nowcasting method plus the unadjusted counts | `baselinenowcast` (2026 preprint and package) |
| Changing reporting patterns | Delay parameters evolving over time as stochastic processes | *Biometrics* 2026 time-varying delay paper |
| Deep learning comparator | Attention-based probabilistic neural network with negative binomial output and Monte Carlo dropout uncertainty | *Epidemics* 2026 NowcastPNN (dengue, São Paulo) |
| Cross-country estimation | Hierarchical model with partial pooling across countries | Justified empirically by the Puerto Rico finding that joint estimation across groups helps when counts are few |
| Evaluation | Rolling-origin backtest with weighted interval score and interval coverage, plus pre-registered prospective evaluation | German Nowcast Hub evaluation practice |

## 5. Correction to an earlier claim, stated plainly

In an earlier discussion I described the "surveillance congestion" hypothesis — that reporting slows down precisely when outbreaks are largest — as a potentially novel scientific finding. **That framing was too strong, and this review corrects it.** The 2026 dengue study in the Americas reports substantially the same phenomenon when it finds that higher severity results in fewer timely reports. The concept is therefore not new.

What remains genuinely open is the following, and it is still worth publishing: this relationship has not been examined for West Nile virus in Europe; the magnitude of the distortion it causes in the *shape* of the European epidemic curve (specifically the apparent timing and height of the peak) has not been quantified; and the consequence for the legally defined blood-safety trigger has not been measured. Our contribution is therefore the first test and the first operational quantification in this setting, not the discovery of the phenomenon.

## 6. The resulting novelty position for Concept B

Stated conservatively, the contribution is: the first nowcasting system for West Nile virus in Europe; the first application of time-varying-delay nowcasting to arbovirus surveillance in Europe; the first cross-country hierarchical nowcasting for this disease using a purpose-built, openly published archive of weekly report versions; and the first quantification of the operational value of correction for the European blood-safety decision. The methods used will be established, citable, and adopted from the sources above, which is a strength rather than a weakness in review: reviewers can verify exactly what we did against work they already know.
