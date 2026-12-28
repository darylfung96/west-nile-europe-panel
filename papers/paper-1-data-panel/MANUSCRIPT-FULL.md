# A 2016-2026 NUTS3 panel of reported West Nile virus cases in Europe and a two-part hurdle model

## Highlights

- An open panel of 16,654 region-seasons separates a zero from an unobserved one.
- A two-part hurdle places 94.2% of held-out cases in the top fifth of regions.
- A boosted model matches that ranking and has lower count error.
- The ranking advantage reverses without Germany, unless the budget is fixed.
- The model under-predicts the count level by 32%, and that bias is reported.

## Abstract

West Nile virus cases are reported by European region, but an open panel that separates a season with no record from a season with no case has been missing. We describe a panel of 1,514 NUTS3 regions in 37 countries for 2016-2026, with a reporting status for every region-season, and a two-part model that separates whether a region reports a case from how many it reports. The model uses climate, water, land cover and demographic features, and is scored against five alternatives on 1,413 held-out region-seasons from 2022-2023. The design is retrospective: every covariate is a season aggregate, so the scores describe agreement with reported seasons rather than an early-warning forecast. At a 20% budget the model places 94.2% of cases in the top fifth of regions, against 93.6% for a boosted model, 86.8% for climate alone and 72.1% for persistence; the gap to the boosted model is not distinguishable from zero. It predicts 1,187 cases against 1,750 observed, 32% low. The contribution is an auditable panel and an interpretable model that ranks regions at a fixed budget but under-predicts the total.

## 1 Introduction

West Nile virus is a mosquito-borne flavivirus maintained in birds and transmitted to humans by *Culex* mosquitoes. Most infections are mild or silent, and notified cases are a small and variably detected part of the total, dominated by the neuroinvasive fraction that prompts testing [1, 2]. Co-circulation with Usutu virus complicates the serology [3, 4], and imported cases show the virus can arrive anywhere a competent vector exists [5, 6]. One regional outbreak has been reconstructed in enough detail to show what a full investigation looks like [7]. The virus has been recorded in Europe since the 1960s, but the pattern changed after 2010: what had been sporadic outbreaks became an annual seasonal event across a widening set of countries [8, 9]. Birds are the reservoir that carries it between seasons [10], and retrospective testing has found human cases that surveillance missed at the time [11].

The recent European record is one of repeated large seasons rather than a steady trend. In 2018 several countries reported their highest counts on record [12], and 2025 and 2026 again carried unusually high totals [13, 14, 15]. National narratives exist for most of the affected countries: Italy since 2008 [16, 17], with the 2018 season analysed for its drivers [18] and a transitional transmission model fitted there [19]; Greece after 2010 [20]; Romania; Spain [21]; Germany after its first autochthonous cases in 2019 [22]; and the Balkan countries. Lineage 2, first described in central Europe in 2004 [23], now circulates alongside lineage 1 [24]. Each account is locally detailed and none is comparable across borders.

Three literatures explain why a comparable multi-country panel is worth building. The first links transmission to temperature: spring temperature shapes the European season [25], and projections indicate expansion [26, 27, 28, 29], and an attribution splits the European expansion between climate and changing settlement [30]. The mechanism is the extrinsic incubation period, which shortens as temperature rises [31, 32, 33], with mosquito development and survival following the same gradient [34, 35, 36, 37]. The second links transmission to water and land cover, where irrigation, wetlands and urban form change vector habitat at scales finer than climate [38, 39, 40, 41, 42]. Drought can concentrate breeding sites and bring birds and mosquitoes together [43, 44], and vector abundance and species mix respond to landscape composition [45, 46]. The third concerns surveillance: notified counts are a fraction of infections, varying by country and year [47, 48, 49], and the European picture is published monthly rather than at regional resolution [50]. The consequences are clinical and economic, through transfusion safety [51] and the cost of an outbreak season [52]. Two pan-European efforts reach NUTS3: a map of outbreak-risk determinants [53] and suitability models [38, 39].

Each of the three modelling traditions solves its own problem and reports on its own scale. Spatial risk maps identify suitable areas but not expected counts [54, 55, 56], and the species-distribution methods behind them are transferable in principle but calibrated for presence rather than abundance [57, 58]. Outbreak classifiers predict whether a region will report above a threshold, discarding the size of the outbreak [59], and the machine-learning literature for mosquito-borne surveillance is growing without a shared evaluation protocol [60, 61]. Most forecasting studies fit one country at a time [62], and the pan-European models that cross borders predict suitability or relative risk rather than a count.

The consequence is that a reader with a regional decision cannot compare a Greek region with an Italian one on a common count scale, and cannot tell how much of a model's skill would survive in a country it had not seen. Because the pan-European models above report risk rather than counts, they answer the first question in a currency an agency cannot budget against, and this paper reports cases instead.

The vector species matter for interpretation. *Culex pipiens* is the main European vector, and other competent vectors exist that current surveillance does not sample [63]. Sentinel birds and dead-bird reports carry information that human case counts lag [64]. Satellite observation, which supplies the environmental columns here, has an established role in vector-borne modelling [65, 66, 67], and mosquito dynamics models are reviewed elsewhere [68].

Those two gaps set the design. First, a panel needs an explicit statement of what each cell means, because a region that reported no cases and a region that was never observed are different facts and a naive join renders both as zero. Second, a model of counts needs a two-part structure, because the process that determines whether a region reports any case at all is not the process that determines how large an outbreak becomes. Hurdle models formalise exactly that split [69, 70], and the overdispersion typical of case counts is handled by a negative binomial rather than a Poisson component [71, 72].

## 2 Aim, objectives and contribution

**Aim.** To build a reproducible European panel of West Nile virus reports and to test whether a two-part count model fitted to climate, water and land cover ranks regions well enough to be useful, while stating clearly where it fails.

**Objectives.**

1. Assemble a NUTS3-resolution panel for 2016-2026 that records, for every region-season, whether a count exists, whether a zero is an inferred zero of reported cases, and whether the season is complete.
2. Specify and fit a two-part model whose presence component is a binomial generalised linear model and whose count component is a negative binomial regression.
3. Score that model against five alternatives on held-out seasons, on region ranking, on absolute error and on calibration.
4. Test whether the fitted relationships survive refitting without each country in turn.
5. Report the result whichever way it falls.

**Contribution.** The paper contributes four things.

First, a panel that distinguishes absence of cases from absence of observation. The distinction is recorded as data, not inferred later, so any downstream analysis can choose its own treatment and the choice is auditable.

Second, a two-part model with an explicitly decoded likelihood, so that a reader can reproduce the fit from the equations rather than from the code.

Third, a comparison that reports losses as prominently as wins. The model wins on region ranking, loses on absolute count error, and its ranking position depends on how the capture budget is defined when Germany is removed. We report the reversal in the same table as the advantage, and we report which of the two readings the metric supports.

Fourth, a transfer test by country. Refitting without each headline country in turn and scoring the removed country is the test that a pooled metric cannot perform, and it shows how much of the pooled performance is carried by a single country's zeros.

## 3 Data

### 3.1 Panel construction

The panel covers 1,514 NUTS3 regions in 37 countries over the 2016-2026 seasons, giving 16,654 region-seasons and 50 columns. Region identity follows the NUTS 2021 classification, with GAUL codes used for territories outside the EU and EFTA area so that no region is dropped for lacking a European code. Boundaries come from the GISCO distribution.

Four coverage figures are distinct and are not interchangeable, because only the first describes the panel. The panel covers 37 countries and 1,514 regions. The model frame is restricted to the 19 countries that report at NUTS3 in both periods, which is 1,067 regions. Training uses the 16 of those countries with support in 2016-2021. The temporal test is scored on 8 of them, and the country-transfer test holds out a different set of 8. A claim about "37 countries" is therefore a claim about the panel and not about validation.

GAUL1 units are coarser than NUTS3 and are not comparable to them. Serbia is carried at GAUL1, and the Albanian and Kosovo places that appear in the 2024 download are outside the NUTS3 frame altogether. No result in section 5 is computed on GAUL1 units, and section 5.5 reports the transfer test at the resolution each country publishes.

Case counts come from two ECDC products with different geometries. For 2016-2020 the counts are taken from the ECDC Atlas, which reports at a mixed resolution; for 2021 onward they come from the annual regional tables, which report at NUTS3. Where the two overlap they are reconciled on the region code rather than on the region name, because names are transliterated inconsistently across vintages. The 2026 season is recorded in the panel but lies outside the model frame; the only forecast block the model emits is a retrospective one for 2024, described in section 3.3.

The status column takes six values, and the six partition the panel without overlap. The partition is exhaustive and sums to 16,654:

**Table 1. Panel coverage and what each count status means.**

| Status | Region-seasons | Cases held | Meaning |
|---|---:|---:|---|
| not covered | 8,667 | - | Outside the reporting system for this season |
| observed zero | 6,807 | - | Covered, and the region was not flagged affected |
| total and confirmed | 777 | 5,588 | Both a total and a confirmed count are reported |
| total only | 24 | 27 | A total is reported without a confirmed breakdown |
| no counts | 184 | - | Covered in principle, but no count was retrieved |
| incomplete season | 195 | 1,788 | The season was still open when the panel was frozen |
| **Total** | **16,654** | | |

Coverage by period:

| Period | Region-seasons | Covered | Covered share | Regions | Cases |
|---|---:|---:|---:|---:|---:|
| 2016-2020 | 7,570 | 2,663 | 35.2% | 1,514 | 2,542 |
| 2021-2023 | 4,542 | 2,381 | 52.4% | 1,514 | 1,953 |
| 2024-2026 | 4,542 | 2,943 | 64.8% | 1,514 | 2,908 |
| **All** | **16,654** | **7,987** | **48.0%** | **1,514** | **7,403** |

*Counts and shares are computed from the panel. A region-season outside the reporting system is not a zero, and the table keeps the two apart.*

Table 1 gives the six values and their row counts. The distinction between observed zero and not covered is the load-bearing one. A naive join of region codes to case tables produces zero for both, which would teach a model that 8,667 unobserved region-seasons were seasons without transmission. The panel instead carries the difference, and section 4.1 states how the model frame consumes it.

The 2024 season needs a separate statement, because two ECDC products exist for it and only one was used. The weekly page embeds a table whose 2024 rows carry no case counts, and the December 2024 page also links a downloadable dataset. That download was retrieved on 20 November 2026: its 2,694 rows list 214 places for the 2024 season across 19 countries, each with a first-report date, a `new places with human cases` flag and a data-as-of week, and it carries no count column either. So the season has no counts in either product, which is what the panel records; what the download adds is an independent list of affected places to check the one the page embeds.

The flag records a place as newly reported this season, so a place appears once with the flag set and then recurs without it as the data-as-of week advances, and reading an unflagged row as a zero would turn an established focus into an absent one. The panel therefore takes a region as affected if it appears in any vintage of the season, not if it carries the flag in the last one. Of the 1,514 rows for 2024, 184 meet that test and have no obtainable count, 806 do not appear in any vintage and are recorded as observed zeros, and 524 lie outside the frame. The 214 downloaded places reconcile with the 184 as follows: 31 are Serbia, Albania and Kosovo units carried at GAUL1, which the NUTS3 frame does not cover, and the remaining 183 match the flagged rows with one extra panel region whose code differs between the two products. An observed zero for this season is therefore an inference from continued absence across every vintage, not a published zero, which is why the panel records the source field beside the status. Surveillance data of this kind represent reporting as much as transmission, so a risk map built from them carries the same caveat [73].

The reconciliation then runs in three steps over the seasons that carry a retrieved count, which is 2016 to 2023 and 2025. Those seasons hold 6,001 covered rows, of which 5,200 are zeros and 801 carry a positive count. The 801 split into 643 positives from 2016 to 2023 and 158 from 2025. The 2025 season is treated as complete because its last vintage, 2026-03-11, is after the transmission season closed, so a region absent from it was absent for the whole season rather than not yet reported. The 2026 season adds 996 covered rows, 801 of them observed zeros, 195 incomplete and holding 1,788 cases, and those rows are excluded from every split because the season is still being reported at the retrieval date. The 643 positives from 2016 to 2023 split into 418 training and 225 test rows. The 158 from 2025 are not used for fitting or scoring, because the 2024 counts needed for the lag feature were not retrieved. The 225 test positives split into 207 headline rows and 18 held out for the transfer test, being 9 from France, 8 from Croatia and 1 from Slovakia.

The panel's completeness is auditable country by country and season by season, because every region-season carries one of six statuses rather than a bare number. Read the six as three, the 16,654 region-seasons hold 801 with a published count, 6,807 with an inferred zero and 9,046 with neither, being 8,667 outside the reporting system, 184 affected with no number and 195 in a season still being reported, and only the first two support a rate. That audit yields 407 country-season groups across 37 countries and 11 seasons, and it separates two things that a row count alone would merge. Germany is the clearest case: its 401 regions are `not_covered` for 2016, 2017 and 2018 and enter the system in 2019, so its 3,152 zeros are years in which its table listed the region without a case, not years in which nothing was known. Greece by contrast has counts in every season from 2017, and Italy has counts from 2016, so a zero there is a statement the source made.

The same audit gives the size of the 2024 problem. That season has 0 rows carrying a count, 806 observed zeros and 184 `no_counts` rows, where a region was flagged affected and no number was published. Zeros run from 5 to 382 per country and no-count rows from 1 to 38. The four largest no-count contributors are Italy with 38, Greece with 30, Romania with 29 and Germany with 19. Those rows are the reason 2024 cannot serve as a validation season for counts, and the reason section 5.8 uses 2025 instead.

Appendix A lists every panel column with its unit and its source, in the order the parquet carries them.

### 3.2 Environmental features

Climate comes from ERA5-Land, aggregated to the season rather than the calendar year, because the transmission window in Europe runs from spring into late summer. Spring is defined as April to May, which is what the extraction requests, and the summer window as June to September. We carry mean air temperature, precipitation total, mean relative humidity and mean wind speed for spring, and mean temperature for the summer window. Vegetation is summarised by the mean Normalised Difference Vegetation Index over the spring window [74].

Water enters as two products: a long-run surface-water record and a within-season area summary. The JRC Global Surface Water product supplies two of its bands, and they answer different questions [75]. Occurrence is the share of months in which a pixel held water, so it measures how often water is there; recurrence is the share of years in which that water came back, so it measures whether the same site fills again. Both are region means over 2015-2021, the last complete window the product covers, and neither is a maximum extent, which is a separate band. The same product supplies the summer mean water area and its standard deviation, which captures seasonal stability. Land cover comes from CORINE [76, 77, 78] and is expressed as the fraction of each region in wetland, agriculture, irrigated agriculture, rice, urban and forest classes. Terrain enters as mean and minimum elevation from the SRTM product.

Demography is population, population density and the fraction of residents aged 65 and over, from Eurostat. Age is entered because neuroinvasive disease concentrates in older patients [1, 2]. Its coefficient does not clear zero in the fitted model, so it is retained as a control and section 5.7 does not read it as an effect.

The 21 features fall into four timing groups, and the grouping decides what a prediction issued on a given date could actually use. Ten are static and available for any date: the two Global Surface Water fields, the six CORINE land-cover fractions, and mean and minimum elevation. Two more are slow-moving: population density and the fraction aged 65, which come from Eurostat and change between census vintages rather than within a season. Eight are within-season and split by the month they close, with five describing April to May and complete only on 31 May: mean temperature, precipitation total, relative humidity, wind speed and NDVI. Three close on 30 September and describe June to September: the summer mean water area, its standard deviation and the summer wet fraction derived from the same composite. The twenty-first is the previous season's case count, which is known before the season starts.

That split is why section 6 frames the model as a retrospective benchmark. A prediction issued on 1 May could use the twelve static and slow-moving features and nothing else, and a prediction issued on 1 June could add the five spring aggregates. Neither is the model reported here, which uses all 21 over a season whose outcome is already known.

The screening check behind the 21 features was also re-run inside the training window alone, because a screen computed over every season would let the test rows influence which features enter. Ranking the candidates by Spearman correlation with the binary any-case outcome over 2016-2021 gives the same order at the top: spring mean temperature at 0.304, rice fraction at 0.284, summer mean temperature at 0.257, summer water area at 0.210 and wetland fraction at 0.205. The pooled screen keeps the same five features at the top, with no difference larger than 0.07, though the order among them is not identical.

Standardisation is fitted on training rows and stored with the fit, so the mean and standard deviation that centre each feature come from 2016-2021 and are then applied unchanged to 2022 and 2023; the population centre is the training geometric mean for the same reason. The boosted comparator's settings in section 4.5 were fixed in advance and none of them was chosen on a test season.

The feature set is fixed before any model is fitted. Where two features carry the same information, the more interpretable one is kept and the other dropped; the screen is described in section 4.4.

### 3.3 What the data cannot support

Three limits are properties of the sources rather than of this analysis.

Notified counts are not infections. The ratio of detected to total infections differs by country and season, so a count is a surveillance outcome and not an epidemiological one [49, 79]. Under-reporting is documented for other notifiable diseases, and national systems publish completeness and timeliness assessments rather than a single coverage figure [80, 81, 82, 83, 84], and the completeness of a surveillance system is itself measured on several axes [85, 86].

The 2026 season is incomplete. It was still being reported when the panel was frozen, which is why 195 region-seasons carry the incomplete season status and why they are excluded from every block. The 2025 season had closed before the freeze, but its rows are not scored: the 2024 counts that the lag feature needs were never retrieved, so a 2025 prediction cannot be formed from them.

Regional attribution is imperfect for the earliest years. The 2016-2020 source reports some cases at a coarser geography than NUTS3, and those rows are recorded as not covered rather than assigned to a region by assumption. Case definitions differ between the human and wildlife streams [87], so a count is not the same object across the two.

## 4 Methods

### 4.1 The model frame

Figure 1 shows the completeness of the count record that the frame is built from.

![Figure 1](figures/fig2_completeness.png)

**Figure 1. Completeness of the count record by country and season.** A filled cell means a count exists. The grid shows where the panel is dense, which is not where the cases are: Germany supplies the largest share of the covered region-seasons and under 1% of the cases.

The model frame is the panel restricted to the 19 countries reporting at NUTS3 in both periods: 6,111 rows over 1,067 regions. Seasons assign rows to three blocks. Training is 3,379 rows from 2016-2021, of which 418 are positive. Test is 1,665 rows from 2022-2023. Forecast is 1,067 rows from 2024, held back as a pseudo-forecast: the model is fitted on 2016-2021 and asked for 2024, so the block demonstrates the output without entering any score. Of the 1,665 test rows, 1,413 form the headline set and the remaining 252 are held out of it and scored separately in Supplementary Note 2. The headline set was fixed before fitting by one criterion: the eight countries with training support that also appear in the 2022 source, being Austria, Germany, Greece, Spain, Hungary, Italy, North Macedonia and Romania. Those rows hold 1,750 of the 1,814 test cases and form the evaluation set for every number in section 5.

Two features of that selection need stating because they bound what the set can show. The first is that membership is partly a property of the source rather than of transmission: the annual tables list regions with a human case, so a country with no human cases in a season is absent from the table, and section 3.1 derives coverage from the countries that appear. A country that is absent therefore becomes not covered rather than zero, which makes eligibility for scoring depend on the outcome being predicted, and it raises prevalence by removing the season-countries most likely to be zero. Austria is absent from the 2023 source for exactly this reason, not because its 2023 counts were missing, and Slovakia never enters the set at all, so its rows sit among the 252 that are scored separately.

The correction is to fix the country-season frame from something other than the case tables, and then to read an absent regional record inside that frame as a zero, which is what removes the dependence of eligibility on the outcome being predicted. What the panel does instead is keep the ambiguity visible: a row whose country is absent from the source carries `not_covered` rather than an imputed zero, so the 8,667 unobserved region-seasons can be counted and the evaluation set can be described exactly. The direction of the remaining bias is stated rather than removed, because removing it needs a country roster per season that ECDC does not publish in the annual tables. Section 5.8 builds that roster for the two test seasons and reports it as a bound rather than adopting it. Second, the 252 unscored rows are not a random remainder: they are France, Croatia and Slovakia, and they hold 18 positives and 64 cases. Section 5.6 reports them separately.

### 4.2 The two-part structure

Table 2 sets the two parts side by side, with the rows each is fitted on. Appendix B collects the symbols used here and the definition of each metric.

Let $y_{ij}$ be the reported case count for region $i$ in season $j$. The hurdle writes $y_{ij}$ as two parts. The first decides whether the count is zero or positive:

$$
\Pr(y_{ij} = 0 \mid \mathbf{x}_{ij}) = 1 - \pi_{ij},
\qquad
\Pr(y_{ij} > 0 \mid \mathbf{x}_{ij}) = \pi_{ij}.
\tag{1}
$$

Here $\pi_{ij} \in (0,1)$ is the probability that region $i$ reports at least one case in season $j$, and $\mathbf{x}_{ij}$ is its feature vector. The second part gives the size of a positive count, and its overdispersion parameter is what a Poisson model lacks [88, 89]:

$$
f(k; \mu_{ij}, \alpha)
= \frac{\Gamma(k + \alpha^{-1})}{\Gamma(\alpha^{-1})\,\Gamma(k+1)}
  \left(\frac{\alpha^{-1}}{\alpha^{-1} + \mu_{ij}}\right)^{\alpha^{-1}}
  \left(\frac{\mu_{ij}}{\alpha^{-1} + \mu_{ij}}\right)^{k}
\tag{2}
$$

In equation 2, $\mu_{ij} > 0$ is the mean of the density, $\alpha > 0$ is the negative binomial dispersion, $\Gamma(\cdot)$ is the gamma function, and $k \ge 0$ indexes the count. The mean and variance of this density are

$$
\mathbb{E}[y_{ij}] = \mu_{ij},
\qquad
\operatorname{Var}(y_{ij}) = \mu_{ij} + \alpha\,\mu_{ij}^2 .
\tag{3}
$$

The first term, $\mu_{ij}$, is the Poisson variance, what the variance would be if cases arrived independently at a constant rate. The second, $\alpha\mu_{ij}^2$, is the excess. It grows with the square of the mean, so overdispersion is mild where counts are small and severe where they are large. A larger $\alpha$ means a larger excess, and $\alpha \to 0$ recovers the Poisson variance. The fitted value is $\alpha = 0.838$, so at a mean of 20 the variance is $20 + 0.838 \times 400 = 355$, against 20 under a Poisson model.

**What the estimator is.** The count part is fitted to the positive rows, and equation 2 is the untruncated density, not the density of a positive count conditional on being positive. The two parts combine as a conditional mean rather than as a joint density:

$$
\mathbb{E}[y_{ij} \mid \mathbf{x}_{ij}] = \pi_{ij}\,\mu_{ij}.
\tag{4}
$$

The target of equations 1 to 4 is the expected count, and consistency needs both conditional means to be right. Here $\alpha$ enters as a working variance parameter rather than as a parameter of a likelihood that has been maximised. That distinction matters because a full hurdle model treats the positive part as zero-truncated, so that a zero can arise only from the first part. Doing so requires dividing equation 2 by $1 - f(0; \mu_{ij}, \alpha)$ and replacing $\mu_{ij}$ by $\mu_{ij}/(1-f(0))$ in the conditional mean, and the two forms do not agree on these data. Fitting both to the same 418 positive rows and the same seven features leaves $\alpha$ at 0.8378 with a fitted mean of 9.0877 under the untruncated form, and moves it to 4.0065 with a fitted mean of 5.4782 when the density is truncated, against an observed mean of 6.4139. Truncation therefore brings the level closer to what was observed and multiplies the dispersion parameter by 4.8, and a paper that mixed the two forms would report a variance it had not estimated. This paper reports the conditional-mean form because it is what the reported coefficients estimate, and because the comparison in section 5 is about the expected count, which is the quantity equation 4 targets. A shortfall against reported totals is therefore a statement about the level of expected counts and not an artefact of which likelihood was written down.

### 4.3 Estimation

The presence part is a binomial generalised linear model with a logit link:

$$
\operatorname{logit}(\pi_{ij}) = \log\left(\frac{\pi_{ij}}{1-\pi_{ij}}\right)
= \beta_0 + \sum_{m=1}^{21} \beta_m x_{ijm} + \sum_{c} \delta_c \mathbb{1}\{i \in c\} + \gamma \log\left(\frac{P_i}{\bar{P}}\right),
\tag{5}
$$

where $\beta_0$ is the intercept and $\beta_m$ is the coefficient on the $m$-th of 21 features $x_{ijm}$. The term $\delta_c$ is a separate intercept for country $c$, given to the nine countries that contribute most rows: Germany, Italy, Turkey, Greece, Romania, Spain, Austria, Bulgaria and Hungary. Then $\mathbb{1}\{\cdot\}$ is the indicator function and $\gamma$ is the population elasticity, with $P_i$ the region's population and $\bar{P}$ the geometric mean population across the training rows. Population enters as a free coefficient rather than an offset, because whether a larger population raises the probability of any reported case is the question. The fitted value is $\gamma = 1.083$ (95% CI 0.736 to 1.431), consistent with proportionality but not imposing it.

The count part is a negative binomial regression with a log link and log population as an offset:

$$
\log \mu_{ij} = \beta'_0 + \sum_{m=1}^{7} \beta'_m z_{ijm} + \sum_{c} \delta'_c \mathbb{1}\{i \in c\} + \log P_i ,
\tag{6}
$$

where $\beta'_0$ is the intercept, $\beta'_m$ is the coefficient on the $m$-th of seven features $z_{ijm}$, $\delta'_c$ is the country intercept, and $\log P_i$ enters with a fixed coefficient of one. Only four countries carry an intercept here, being Italy, Romania, Greece and Hungary, because the count part is fitted to positive rows and those four hold 346 of the 418; the remaining twelve countries with a positive row fall into the reference category, and their counts are shrunk toward the pooled mean as a result. Because the offset fixes the elasticity at one, a region twice as populous is taken to expect twice the cases. Section 5.6 reports a variant in which that coefficient is freed; it is estimated at 0.357, with a cluster-robust interval of 0.159 to 0.556 that excludes 1.0. The offset is retained anyway, because a fixed elasticity keeps the count part comparable with published models and it holds the predicted level closer to the observed one, which section 6 treats as the cost it is; the free variant is reported beside it so a reader can see what the choice buys and what it costs.

The count part carries seven features and the presence part 21, because the count part is fitted to 418 positive rows rather than to the full 3,379 and a richer specification would not be identified. The seven are spring temperature, rice fraction, irrigated fraction, forest fraction, minimum elevation, summer wet fraction and the previous season's count, and the omission that matters is summer temperature: it correlates with spring temperature at 0.861 on the training rows, above the 0.85 screen, and the two cannot be separated at this sample size, so the earlier season is kept.

**Table 2. Which features enter which part of the model.**

| Feature | Part A: presence | Part B: count | Variance inflation |
|---|---|---|---|
| Mean spring (Apr-May) air temperature (°C) | yes | yes | 2.5 |
| Total spring precipitation (mm) | yes | - | 3.5 |
| Mean spring relative humidity (%) | yes | - | 2.7 |
| Mean spring wind speed (m s⁻¹) | yes | - | 2.8 |
| Mean spring normalised difference vegetation index (index) | yes | - | 3.7 |
| Share of the months, 2015-2021, in which the region's surface water was present (proportion) | yes | - | 1.8 |
| Share of the years, 2015-2021, in which surface water returned (proportion) | yes | - | 1.8 |
| Share of the region that is wet in summer (proportion) | yes | yes | 2.1 |
| Variation in summer water area (source units) | yes | - | 1.9 |
| Surface water area in summer (km²) | yes | - | 1.8 |
| Share of the region under inland wetland (proportion) | yes | - | 1.4 |
| Share of the region under agriculture (proportion) | yes | - | 8.3 |
| Share of the region under irrigation (proportion) | yes | yes | 2.1 |
| Share of the region under rice (proportion) | yes | yes | 1.7 |
| Share of the region under urban fabric (proportion) | yes | - | 8.7 |
| Share of the region under forest (proportion) | yes | yes | 7.1 |
| Mean elevation (m) | yes | - | 10.1 |
| Minimum elevation (m) | yes | yes | 3.2 |
| Residents per square kilometre (persons per km²) | yes | - | 4.4 |
| Share of residents aged 65 and over (proportion) | yes | - | 1.7 |
| Previous season's case count | yes | yes | 1.1 |
| Country intercepts | 9 | 4 | - |
| Population | free coefficient | log offset | - |

Part A uses 21 features and Part B uses 7. Part A is fitted to 3,379 rows and Part B to the positive subset.

*Part A decides whether a region reports any case; Part B decides how many. Labels come from the panel codebook in Appendix A. The last column is the variance inflation factor from the training design, which is how much a feature can be rebuilt from the other 20.*

Both parts are fitted by maximum likelihood, with inference on country, because regions within a country share a reporting system and a climate regime, so their residuals are not independent. Dependence does not stop at the border either: with each region linked to its six nearest neighbours by centroid distance, the mean test residual has a Moran's I of 0.2911, which 999 permutations never reach, and a four- or eight-neighbour weight gives 0.3196 and 0.2513. The boosted model's residuals are as clustered at 0.3104, so this is a property of the outcome rather than of one specification, and the country-clustered intervals do not remove it. Adding the neighbours' mean count in the previous season to the presence part gives a coefficient of 0.6004 with an interval from 0.1914 to 1.0094, while the region's own lag keeps 0.4319 (0.1856 to 0.6781). Both intervals exclude zero, so the two carry separate signal and a specification with only one of them is losing the other rather than testing for it.

Inference uses two different devices, and arithmetic rather than preference forces the choice: the presence part carries 32 parameters on the 16 countries that contribute training rows, of the 19 in the frame, and a cluster-robust sandwich needs at least as many clusters as parameters to be full rank, so with 16 clusters its covariance has 17 null directions and the standard errors read off it are not a variance estimate. A percentile interval from resampling the 16 countries and refitting makes no such demand, so that is what section 5.7 reports for the presence part, over 400 draws. The count part carries 13 parameters on the same 16 clusters, which is above the limit but close to it, and its interval is the Wald one from the cluster-robust covariance rather than a bootstrap, which the table caption says.

### 4.4 The collinearity screen

Figure 2 plots the outcome screen. The collinearity rule is applied to feature-feature correlations, so the figure does not mark which pairs were dropped.

![Figure 2](figures/fig3_screen.png)

**Figure 2. Feature screen: each candidate against the outcome.** Bars are the Spearman correlation between a feature and the binary any-case outcome (blue) and the season case count (orange), for the 12 features with the largest absolute value; a bar left of zero means the feature lowers the outcome. The screen is descriptive and pooled across countries and seasons, so no coefficient comes from it. Section 3.2 reports the same screen recomputed inside the training window.

Before fitting, each pair of features is screened on its Pearson correlation, and where a pair exceeds 0.85 the more interpretable member is kept. Screening before fitting is the protocol recommended for this kind of data [90], and variable importance in a tree ensemble is biased toward correlated and high-cardinality predictors without a screen [91]. The measure chosen also changes the ranking, which is why one measure is used throughout [92]. A pairwise screen does not bound how far one feature can be rebuilt from all the others, so Table 2 prints the variance inflation factor for each of the 21 features that enter Part A. The screen removed the pair summer wet fraction and mapped water fraction, keeping the former because it measures water at the transmission window rather than at an annual average. Section 5.6 repeats the fit under a Spearman screen, where the pair falls to 0.772 and both survive, and reports the consequence.

### 4.5 Comparison models

Five alternatives are scored on exactly the rows the hurdle is scored on, so a difference is attributable to the model and not to a denominator.

*Climate only* is the same hurdle on two features, spring and summer mean temperature, with no land-cover or demographic terms. It isolates what the fuller set adds.

*XGBoost* is a gradient-boosted Poisson regression [93] on the full feature set with log population as exposure, at depth 3, learning rate 0.03, minimum child weight 5, subsample and column sample 0.8, and 400 trees. The objective is named `count:poisson`, so the model optimises a Poisson likelihood with a log link and assumes that variance rather than learning it; the comparison is therefore between two count likelihoods, not between a count model and a squared-error one.

*Persistence* predicts season $j$ with the same region's count in season $j-1$, which is the baseline a surveillance team already has.

*Country rate* multiplies the country's 2021 case rate by regional population, testing whether regional detail beats a national average.

*Country mean* assigns each country's mean training count to every region in it, testing whether the model beats a national average.

The hurdle is one way to handle excess zeros, not the only one. A zero-inflated model mixes a structural zero with a count distribution [94, 95], which suits a process where some regions can never report a case. A hurdle assumes every region can, and that fits a virus that has reached new regions in every recent season. Random forests are the usual comparator when the functional form is not assumed [96], and it is the form used for European West Nile risk ranking [59].

### 4.6 Scoring rules

Let $\hat{y}_{ij}$ be a model's predicted count and $y_{ij}$ the observed count.

Two of the rules below are strictly proper for a count forecast: the Poisson deviance, which is proper for a mean, and the Brier score, which is proper for a probability [97]. The rest are not proper in that sense, because each scores a different quantity. AUC and F1 describe discrimination and threshold behaviour, capture describes selection within a fixed budget, and absolute error targets a conditional median rather than a mean. Their rankings can therefore disagree without either being wrong, and the results below are read that way.

**Poisson deviance** is

$$
D = \frac{2}{n}\sum_{i,j} \left[ y_{ij}\left(\log y_{ij} - \log \hat{y}_{ij}\right) - (y_{ij} - \hat{y}_{ij}) \right],
\tag{7}
$$

where $n$ is the number of scored rows, the difference of logs is zero when $y = 0$, and $\hat{y}$ is floored at $10^{-3}$ so that a predicted zero does not send the logarithm to negative infinity. The floor is not neutral between models, and it is disclosed here for that reason: 90.7% of the persistence model's predictions sit exactly on it, against 18.1% of the hurdle's and none of the boosted model's. Persistence's deviance is therefore a joint statement about that model and the floor, and the interval in Table 4 is how far the difference could run either way. The hurdle and boosted models are affected far less, and their comparison barely moves across floors from $10^{-1}$ to $10^{-9}$. The average rather than the sum makes views with different row counts comparable. Dropping the persistence row leaves the ordering unchanged, because the next largest is 4.9684 against the hurdle's 3.5785. Lower is better; a perfect prediction gives zero.

*A worked row.* Take region ITH36 in 2022, one of the 1,413 scored rows. It reported $y = 217$ cases and the model predicted $\hat{y} = 7.9358$. The first bracket is $217 \times \log(217 / 7.9358) = 217 \times 3.3086 = 717.95$. The second bracket is $217 - 7.9358 = 209.06$. Subtracting gives $717.95 - 209.06 = 508.88$, and doubling gives this row's deviance, 1,017.77. The mean over all 1,413 rows is 3.5785, so this single row contributes 1,017.77 to a total of $3.5785 \times 1413 = 5056.4$: it carries 20.1% of the total deviance on its own. That concentration is why the mean deviance is sensitive to the largest outbreaks, and why capture is reported alongside it.

**log1p mean absolute error** is

$$
\mathrm{MAE}_{\log} = \frac{1}{n}\sum_{i,j} \left| \log(1 + y_{ij}) - \log(1 + \hat{y}_{ij}) \right|,
\tag{8}
$$

which compresses large outbreaks and is where persistence is strongest. Lower is better.

**Count mean absolute error** is

$$
\mathrm{MAE} = \frac{1}{n}\sum_{i,j} \left| y_{ij} - \hat{y}_{ij} \right|,
\tag{9}
$$

in cases per region-season. Lower is better.

**Capture at 20%** ranks regions within each season by predicted count and asks what share of that season's cases falls in the top fifth:

$$
C_{20} = \frac{1}{|J|}\sum_{j \in J}
\frac{\sum_{i \in T_j} y_{ij}}{\sum_{i} y_{ij}},
\qquad
|T_j| = \left\lceil 0.20 \cdot n_j \right\rceil,
\tag{10}
$$

where $J$ is the set of scored seasons, $n_j$ is the number of regions scored in season $j$, $T_j$ is the set of top-ranked regions in that season and $\lceil \cdot \rceil$ rounds up. The share is computed within season, then averaged, so one large season cannot dominate. Ties are broken by region code, which is the order the scoring frame carries. That choice matters for one model only: the country historic mean gives every region in a country the same prediction, so its capture is partly a statement about which regions sort first rather than which are most likely. Higher is better; the ideal is 1.0.

**AUC** is the area under the receiver operating characteristic curve for the binary presence outcome, from the predicted presence probability. Higher is better; 0.5 is chance.

**Brier score** is

$$
B = \frac{1}{n}\sum_{i,j} \left( p_{ij} - \mathbb{1}\{y_{ij} > 0\} \right)^2,
\tag{11}
$$

where $p_{ij}$ is the predicted probability of a positive count. Lower is better.

**F1** is the harmonic mean of precision and recall for the presence outcome at a stated cut-off $\tau$:

$$
F_1 = \frac{2 \cdot \mathrm{precision} \cdot \mathrm{recall}}{\mathrm{precision} + \mathrm{recall}},
\qquad \tau = \bar{p}_{\mathrm{train}},
\tag{12}
$$

where precision is the share of flagged regions that carried a case, recall is the share of case-carrying regions that were flagged, and $\tau$ is the training prevalence. The cut-off is fixed from the training seasons rather than from the scored ones, because a threshold chosen on the rows being scored is a peek at the answer; the test prevalence is 0.1465 against the training 0.1237, and moving the cut-off between the two changes F1 by 0.001. Higher is better. Accuracy is also reported, in section 5.5 rather than in Table 3, as the constant-prediction floor it has to beat, because 85.4% of the scored rows are zeros and always saying "no case" already scores 0.8535.

<!-- prose-ok: metric definition, the same shape the other six metric definitions use -->
**Count-scale calibration slope** comes from an ordinary least-squares regression of the
observed count on the expected count, fitted on country-season means. A slope of 1.0 means
the model's level is right; above 1.0 means it under-predicts the large seasons, below 1.0
that it over-predicts them. Because the statistic is computed from expected counts, it is
available for all six models, including those that emit no separate presence probability.

AUC and the Brier score are reported for all six models. The two hurdle variants emit a presence probability directly; the other four emit one expected count, from which a Poisson probability of at least one case follows as $p = 1 - e^{-\hat{y}}$. Table 3 marks the derived values so a reader can tell a fitted probability from a recoded one. The recoding is exact when the count forecast is a Poisson mean and approximate otherwise, because a means-only prediction carries no information about dispersion. No bound follows in either direction, because for an overdispersed count the recoded probability can sit above or below the model's own presence probability depending on where the mean falls. The four count-only rows are therefore marked as recoded and are not read as calibrated probabilities. The presence-scale slopes in the Results use each model's own probability where it has one and the recode where it does not, and the supplement gives the logistic form for the hurdle.

### 4.7 Uncertainty and transfer

Confidence intervals come from a paired bootstrap [98] with the region as the resampling unit, because a region contributing two seasons contributes two rows that move together; resampling clusters rather than rows is the case Field and Welsh treat [99], and with few clusters the wild form is the alternative [100]. Both models in a comparison are scored on the same resampled regions within each draw, so each difference is computed inside the draw. We use 1,000 resamples with seed 20261110 and report percentile intervals.

A draw of 724 regions contains about 458 distinct regions, so a duplicated region carries its cases twice in the capture share, while the budget stays at 145 and 138 rows per season and holds the number of selected slots fixed as the pool it is drawn from grows. The models are not refitted inside a draw either, so an interval is test-set sampling variability for a fixed pair of fits and not the uncertainty of the fitted coefficients.

The country bootstrap behind the coefficient intervals converged in all 400 draws for the presence part. The twenty contrasts carry no multiplicity adjustment, so a reader should expect roughly one interval in twenty to exclude zero by chance, which is why section 5.3 names the comparisons that decide the result rather than counting the intervals.

Transfer is tested by leaving one country out at a time. The design follows the argument that random cross-validation overstates performance when rows are spatially or temporally dependent [101, 102], and transferability has its own literature in other applied fields [103, 104, 105]. A correction for the variance of an estimated generalisation error motivates reporting the spread across held-out countries rather than a single pooled number [106]. For each of the eight headline countries, the model is refitted from scratch without that country's rows, then scored on that country's test rows. This is a stricter test than holding out seasons, because the country intercept that the model would have learned for that country does not exist.

## 5 Results

### 5.1 The panel

Figure 3 maps the covered region-seasons, and Figure 1 shows how the record fills in by season.

The panel holds 16,654 region-seasons, of which 7,987 are covered by the reporting system. Of the covered rows, 6,807 are observed zeros, 996 carry a count or an incomplete-season total, and 184 are flagged affected with no obtainable count. The 8,667 not covered rows are concentrated in the early years and in countries that report only nationally.

![Figure 3](figures/fig1_coverage_map.png)

**Figure 3. Seasons with a reporting status, 2016-2026.** Each region is shaded by how many of the 11 seasons carry a reporting status, whether a count or a zero. The map is the reason the panel needs a status column: 403 of the 1,514 regions never enter the reporting system, and a join to case tables would render every one of them as a zero. Shading records coverage rather than transmission: only 331 regions carry a published number in any season, 290 of them for a complete one.

Coverage is uneven across countries, and the imbalance propagates into the model comparison. Germany alone contributes 3,152 of the 6,807 observed zeros, 46% of the total, because all 401 German regions enter the reporting system in 2019 and only 11 of them carry a count in 2022 and 6 in 2023, so the remaining 390 and 395 record a zero. Italy contributes 808 zeros and Turkey 460.

Those zeros are a reporting status rather than a measured absence: every observed-zero row carries no count in the source, so the panel records that a system reported nothing, not that an entomological or epidemiological survey found nothing. With 46% of the zeros coming from one country, the zero mass is largely a property of how Germany documents its seasons, and section 7 carries that as a limitation.

### 5.2 Model comparison

Table 3 reports the six models on the eight scoring rules over the 1,413 headline rows. No model wins every metric, and the pattern is stable across them. Figure 4 plots the same comparison for the four count-facing rules, one panel each.

**Table 3. Model comparison on the headline rows, the Germany-removed view and the Italy-Greece view.**

**Pooled, all 1,413 headline rows** (n = 1,413).

| Metric | Hurdle, climate + land cover | XGBoost count model | Hurdle, climate only | Persistence | Country rate x population | Country historic mean |
|---|---|---|---|---|---|---|
| Poisson deviance (lower is better) | 3.5785 | 3.2616 | 4.9684 | 8.9231 | 4.7268 | 5.3479 |
| log1p mean absolute error (lower is better) | 0.2486 | 0.2350 | 0.3090 | 0.1872 | 0.3396 | 0.3824 |
| Count mean absolute error (lower is better) | 1.3482 | 1.1205 | 1.5802 | 1.3878 | 1.4439 | 1.5037 |
| Capture at 20% (higher is better) | 0.9421 | 0.9363 | 0.8676 | 0.7208 | 0.7743 | 0.5744 |
| Area under the ROC curve (higher is better) | 0.9077 | 0.9017† | 0.8626 | 0.6997† | 0.8630† | 0.8270† |
| Brier score (lower is better) | 0.0826 | 0.0772† | 0.1042 | 0.1018† | 0.1334† | 0.1677† |
| F1 at the training base rate (higher is better) | 0.6371 | 0.5221† | 0.5414 | 0.5207† | 0.4942† | 0.4645† |
| Calibration slope (1.0 is ideal) | 1.1291 | 2.7184 | 0.9388 | 0.3853 | 1.2131 | 1.1888 |

**Germany removed, 611 rows** (n = 611).

| Metric | Hurdle, climate + land cover | XGBoost count model | Hurdle, climate only | Persistence | Country rate x population | Country historic mean |
|---|---|---|---|---|---|---|
| Poisson deviance (lower is better) | 8.0438 | 7.2926 | 11.2361 | 20.2642 | 10.6860 | 12.0750 |
| log1p mean absolute error (lower is better) | 0.5417 | 0.4561 | 0.6848 | 0.3995 | 0.7435 | 0.8405 |
| Count mean absolute error (lower is better) | 3.0710 | 2.4883 | 3.6116 | 3.1538 | 3.2830 | 3.4196 |
| Capture at 20% (higher is better) | 0.6869 | 0.8039 | 0.5131 | 0.7166 | 0.4793 | 0.2657 |
| Area under the ROC curve (higher is better) | 0.8393 | 0.8250† | 0.7024 | 0.6965† | 0.7144† | 0.6330† |
| Brier score (lower is better) | 0.1649 | 0.1520† | 0.2145 | 0.2040† | 0.2825† | 0.3606† |
| F1 at the training base rate (higher is better) | 0.6624 | 0.5568† | 0.5534 | 0.5537† | 0.5027† | 0.4744† |
| Calibration slope (1.0 is ideal) | not estimable | not estimable | not estimable | not estimable | not estimable | not estimable |

**Italy and Greece only, 318 rows** (n = 318).

| Metric | Hurdle, climate + land cover | XGBoost count model | Hurdle, climate only | Persistence | Country rate x population | Country historic mean |
|---|---|---|---|---|---|---|
| Poisson deviance (lower is better) | 13.1656 | 12.0555 | 19.8633 | 33.0080 | 18.6831 | 20.9695 |
| log1p mean absolute error (lower is better) | 0.7339 | 0.5351 | 0.9920 | 0.5045 | 0.9687 | 1.0870 |
| Count mean absolute error (lower is better) | 4.7573 | 3.9355 | 6.0738 | 5.3805 | 5.2693 | 5.4403 |
| Capture at 20% (higher is better) | 0.6209 | 0.7684 | 0.4079 | 0.6974 | 0.2980 | 0.2169 |
| Area under the ROC curve (higher is better) | 0.8295 | 0.8575† | 0.5556 | 0.7508† | 0.6012† | 0.4623† |
| Brier score (lower is better) | 0.1854 | 0.1432† | 0.2840 | 0.1945† | 0.3350† | 0.4424† |
| F1 at the training base rate (higher is better) | 0.6937 | 0.5885† | 0.5237 | 0.6531† | 0.5413† | 0.5413† |
| Calibration slope (1.0 is ideal) | not estimable | not estimable | not estimable | not estimable | not estimable | not estimable |

*Eight metrics, each scored for all six models; 4 are lower-is-better and the other 4 carry their ideal in the row label, those being capture, AUC, F1 and the calibration slope. A cell reading "not estimable" appears only in the calibration-slope row of the two subset views, because the slope is fitted on country-season means and those views hold too few country-seasons to fit one; a blank cell would read as a zero. AUC and the Brier score are reported for all six models, the four count-only ones through the Poisson recoding in section 4.6, and a dagger marks those recoded values so a fitted probability can be told from a derived one.*

![Figure 4](figures/fig4_model_comparison.png)

**Figure 4. Six models on the same 1,413 held-out region-seasons.** Each bar is a point estimate with its region-bootstrap 95% interval, and the best value is in bold. The reported model wins capture and is beaten on deviance, log1p error and count error, though only count error separates it from the boosted model, so no panel can be read alone.

At the 20% budget the hurdle model with climate and land cover places 94.2% of cases in the top fifth of regions. The climate-only hurdle reaches 86.8%, XGBoost 93.6%, persistence 72.1%, the country-rate model 77.4% and the country-mean model 57.4%. The gap to the climate-only model is not an environmental effect, because that model changes the history, population and country terms along with the environmental ones; the matched block comparison later in the Results isolates what the environment adds.

That share is 145 of 724 rows in 2022 and 138 of 689 in 2023, the number of regions a programme can investigate in one season, so the budget sets the share rather than the reverse. Flagging those regions gives precision 0.4621 and 0.6449, recall 0.7283 and 0.7739, and F1 0.5654 and 0.7036, which tells a programme how many regions it will inspect. Walking the budget from 5% to 50% shows where the advantage lives: at 5% the hurdle captures 0.5388 against 0.6461 for XGBoost, at 15% 0.8578 against 0.8947, and at 20% 0.9421 against 0.9363. Ranked inside each country-season the same crossing appears, 0.6838 against 0.6309 at 20%. Integrated over the range, XGBoost scores 0.9318 against 0.9108 pooled. The ranking advantage is therefore specific to the operating point, not a property of the model.

Absolute error orders the six models differently. Persistence has the lowest log1p error at 0.1872 against 0.2486; XGBoost has the lowest count error at 1.1205 against 1.3482 and the lowest deviance at 3.2616 against 3.5785. A reader who wanted counts per region would be better served by XGBoost.

The presence probabilities carry information on their own scale, and because four of the five alternatives emit only an expected count, that comparison needs a recoding. The hurdle's Brier score is 0.0826 and its AUC is 0.9077; XGBoost, which emits no separate presence probability, reaches 0.0772 and 0.9017 from the Poisson recoding p = 1 - e-y. Persistence is weakest on both at 0.1018 and 0.6997.

The reason to lead with AUC and capture rather than with F1 or accuracy is that neither needs a classifier threshold chosen on the scored rows. AUC is computed over every possible cut-off, so it cannot be improved by moving one. Capture is computed at one budget, the top fifth, so it describes that operating point and says nothing about the rest of the curve; section 5.4 reports capture at other budgets for that reason. F1 falls to 0.429 at a cut-off of 0.5 and rises to 0.637 at the base rate, which is a property of the threshold rather than of the model. A paper that reported only the 0.5 figure would look worse than the model is; one that reported only the tuned figure would look better. Section 4.6 fixes the rule in advance.

Two calibration slopes are reported because they answer different questions. The count-scale slope, regressing observed on expected counts at country-season means, is 1.1291 for the hurdle, 0.9388 for the climate-only model and 2.7184 for XGBoost. Above 1.0 means the model under-predicts the large seasons, so the boosted model's expected counts are compressed toward the middle and it under-predicts large seasons by a wider margin than the hurdle does.

That slope says nothing about presence calibration, because it is computed from counts. Two summaries are reported for the presence part, and they answer different questions. On the probability scale, an ordinary least-squares slope of observed presence on the model's probability gives 1.1331 for the hurdle, 0.9752 for XGBoost and 1.0335 for the climate-only model, with 1.0 as perfect and the count-only values taken from the Poisson recode. On the logit scale, the logistic calibration slope for the hurdle is 1.0145 with an intercept of 0.796. The slope near one says the probabilities are not too steep; the intercept says they sit low, so the fitted line implies an observed presence rate of about 0.69 where the model forecasts 0.5, and the reliability table shows the same at the top, where the highest decile is forecast at 0.570 against 0.697 observed. A slope alone would have hidden that. Figure 5 plots the calibration curves behind both summaries, with the right-hand panel binned by the hurdle's own presence probability rather than by a recode of the expected count. Section 6 carries the consequence for use.

![Figure 5](figures/fig8_calibration.png)

**Figure 5. Calibration on the 1,413 headline rows.** Left: predicted against observed count, both offset by one because a zero is not plottable on a log axis; the line is perfect agreement, and the hurdle sits above it where observed counts are large, which is the under-prediction the paper reports. Right: the presence part binned by the hurdle's own presence probability from Part A, not by a Poisson recode of the expected count, because the two are different quantities and only the first is the model's own output; the curve sits above the line, so the hurdle is under-confident where risk is high, and section 5.2 reports both slopes.

### 5.3 Paired differences

![Figure 6](figures/fig5_paired_intervals.png)

**Figure 6. Paired bootstrap differences, computed as the reported model minus the comparator.** For deviance and the two error rules a negative difference favours the reported model; for capture a positive difference does. Points are blue where the reported model is better and the interval excludes zero, orange where the comparator is better, and grey where the interval contains zero; six of the twenty contrasts contain zero, and three of the four against XGBoost are among them.

Table 4 gives the bootstrap differences. Against the climate-only model the hurdle wins on all four count metrics, and every interval excludes zero: deviance −1.390 (−2.003 to −0.808), log1p error −0.060 (−0.074 to −0.046), count error −0.232 (−0.386 to −0.045) and capture +0.075 (+0.025 to +0.160).

**Table 4. Paired bootstrap differences: the hurdle minus each alternative.**

| Alternative | Metric | Difference | 95% interval | Interval excludes zero |
|---|---|---:|---|---|
| Climate only | Deviance | -1.3899 | -2.0025 to -0.8082 | yes |
| Climate only | log-scale error | -0.0604 | -0.0745 to -0.0456 | yes |
| Climate only | Case-count error | -0.2320 | -0.3860 to -0.0445 | yes |
| Climate only | Cases in the top fifth | +0.0745 | +0.0263 to +0.1601 | yes |
| Persistence | Deviance | -5.3446 | -8.1046 to -3.0409 | yes |
| Persistence | log-scale error | +0.0615 | +0.0308 to +0.0924 | yes |
| Persistence | Case-count error | -0.0396 | -0.5467 to +0.3573 | no |
| Persistence | Cases in the top fifth | +0.2212 | +0.1033 to +0.3067 | yes |
| XGBoost | Deviance | +0.3169 | -0.3998 to +0.9761 | no |
| XGBoost | log-scale error | +0.0136 | -0.0085 to +0.0370 | no |
| XGBoost | Case-count error | +0.2277 | +0.0162 to +0.4709 | yes |
| XGBoost | Cases in the top fifth | +0.0058 | -0.0227 to +0.0307 | no |
| Country rate | Deviance | -1.1483 | -2.4080 to -0.1905 | yes |
| Country rate | log-scale error | -0.0910 | -0.1110 to -0.0699 | yes |
| Country rate | Case-count error | -0.0957 | -0.2869 to +0.1680 | no |
| Country rate | Cases in the top fifth | +0.1678 | +0.0830 to +0.2685 | yes |
| Country mean | Deviance | -1.7694 | -3.7362 to -0.3694 | yes |
| Country mean | log-scale error | -0.1338 | -0.1648 to -0.1026 | yes |
| Country mean | Case-count error | -0.1556 | -0.3986 to +0.1188 | no |
| Country mean | Cases in the top fifth | +0.3677 | +0.2279 to +0.5696 | yes |

*Negative differences favour the hurdle on the three error metrics, because each is an error, and positive ones favour it on capture, which is a share of cases found. Intervals come from 1,000 paired bootstrap resamples of the 724 regions, seed 20261110. A difference is called separated only when its interval excludes zero.*

*Each row resamples regions, not rows, so the pairing within a region is kept. An interval that spans zero is reported as not separated rather than as a win, and six of the twenty contrasts fall in that group.*

Persistence beats the hurdle on one metric and loses on two others. The hurdle wins capture by +0.221 (+0.104 to +0.307) and deviance by −5.345 (−8.105 to −3.041), and loses log1p error by +0.061 (+0.031 to +0.092). All three intervals exclude zero, so both statements hold simultaneously: the model is better at finding where cases are and worse at estimating how many.

Twenty contrasts were computed, one for each of the five alternatives on four metrics, and six intervals contain zero, so the paired bootstrap does not rank those pairs. Three of the six are XGBoost contrasts: deviance +0.317 (-0.400 to +0.976) and capture +0.006 (-0.023 to +0.031). Count error is the one XGBoost contrast that excludes zero, 0.228 lower (+0.016 to +0.471), so the boosted model predicts counts better on the count scale while the comparison does not detect a clear difference in region ranking.

Two of the five count-error contrasts exclude zero: the hurdle is worse than the boosted model by 0.228 (+0.016 to +0.471) and better than the climate-only model by 0.232 (-0.386 to -0.045). Against persistence (-0.040), the country rate (-0.096) and the country mean (-0.156) the intervals contain zero, so the ordering is unsettled there.

### 5.4 The ranking advantage depends on Germany

Removing Germany changes the ranking, and the change is a property of the metric rather than of the model. Germany supplies 802 of the 1,413 pooled rows but only 22 of the 1,750 cases. Capture takes the top fifth, so its budget is 145 rows in 2022 and 138 in 2023 for the full pool; without Germany the pool is 611 rows and the budget falls to 65 and 58, while the case mass barely moves.

Holding the budget at the full-pool size is therefore the comparison that isolates the model. On the 611 remaining rows, with a fixed budget of 145 and 138 rows, the hurdle reaches 0.9509 capture, ahead of XGBoost at 0.9473, the climate-only model at 0.8755 and persistence at 0.7750. The margin over XGBoost is 0.004 and over persistence 0.176. These are point estimates: the bootstrap resampled the pooled comparison, and its interval (-0.023 to +0.031) does not carry over to a subset scored at a different budget. Under the model's own default rule, which shrinks the budget with the pool, the same rows give 0.6869 for the hurdle, 0.8039 for XGBoost and 0.7166 for persistence, so the hurdle is third of six on that reading and first on the other.

### 5.5 Transfer by country

Figure 7 shows the per-country result, ordered by the size of the held-out outbreak.

**Table 5. Transfer by country: each country is removed from training, then scored.**

| Held-out country | Rows | Cases | Deviance, hurdle | Deviance, XGBoost | Capture, hurdle | Capture, XGBoost |
|---|---:|---:|---:|---:|---:|---:|
| AT | 35 | 6 | 0.632 | 0.454 | 1.000 | 0.667 |
| DE | 802 | 22 | 0.183 | 0.446 | 0.562 | 0.562 |
| EL | 104 | 444 | 26.318 | 23.935 | 0.579 | 0.665 |
| ES | 118 | 23 | 10.483 | 1.466 | 0.618 | 0.480 |
| HU | 40 | 43 | 2.827 | 2.218 | 0.491 | 0.350 |
| IT | 214 | 1,059 | 21.533 | 18.824 | 0.514 | 0.687 |
| MK | 16 | 3 | 1.099 | 1.118 | 0.500 | 0.500 |
| RO | 84 | 150 | 5.789 | 5.671 | 0.673 | 0.566 |

*Every row is a separate refit, so the country intercept the model would have learned for that country does not exist. Deviance tracks outbreak size rather than model quality, which is why capture is shown beside it.*

![Figure 7](figures/fig6_transfer.png)

**Figure 7. Refitting without each country in turn.** Deviance on a log scale, because it spans two orders of magnitude. The ordering tracks outbreak size rather than model quality, and capture is shown beside it for that reason.

Table 5 reports the leave-one-country-out results. Deviance varies by two orders of magnitude across countries, from 0.183 for Germany to 26.318 for Greece, which tracks the size of the held-out country's outbreak rather than the model's quality. A per-country skill score against an intercept-only fit is what would separate the two, and this table does not report one, so the rows below describe where the model travels badly rather than how much of the degradation is covariate failure.

Italy and Greece account for 1,503 of the 1,750 cases, and they are the two countries where the model performs worst in absolute deviance, at 21.533 and 26.318. XGBoost is better on both, at 18.824 and 23.935. On capture, XGBoost is also better for Italy, at 0.687 against 0.514, and for Greece, at 0.665 against 0.579.

### 5.6 Robustness

Table 6 reports the reported model and eight variants, each refitted and rescored on the same headline rows.

**Table 6. Sensitivity of the fit to eight specification choices.**

| Variant | Change from the reported model | Deviance | log1p MAE | Count MAE | Capture | Dispersion | Train rows | Scored rows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Reported model | The reported model | 3.5785 | 0.2486 | 1.3482 | 0.9421 | 0.8379 | 3,379 | 1,413 |
| Without 2020 | Drop 2020 from training | 3.5187 | 0.2478 | 1.3447 | 0.9483 | 0.8049 | 2,630 | 1,413 |
| Without 2021 | Drop 2021 from training | 3.5606 | 0.2520 | 1.3707 | 0.9444 | 0.8239 | 2,663 | 1,413 |
| Six or more seasons | Regions observed in at least six seasons | 4.0463 | 0.2486 | 1.5994 | 0.9386 | 0.7896 | 2,969 | 1,397 |
| Free population scale | Population coefficient freed in Part B | 3.4440 | 0.2388 | 1.2260 | 0.9343 | 0.7104 | 3,379 | 1,413 |
| Mapped water | Mapped water replaces summer wet fraction | 3.5437 | 0.2464 | 1.3283 | 0.9421 | 0.8370 | 3,379 | 1,413 |
| Three cities dropped | Drop Bremerhaven, Ceuta and Melilla | 3.5940 | 0.2497 | 1.3535 | 0.9421 | 0.8379 | 3,370 | 1,407 |
| Spearman screen | Collinearity screen by Spearman | 3.5410 | 0.2476 | 1.3344 | 0.9428 | 0.8379 | 3,379 | 1,413 |
| Confirmed cases only | Outcome and lag restricted to confirmed cases | 3.3480 | 0.2223 | 1.1642 | 0.9417 | 0.7238 | 3,379 | 1,393 |

*Each variant is refitted and rescored on the same held-out seasons, with both the training and the scored row counts printed because 5 variants change a count: dropping a season shortens training, the six-season rule drops regions, three cities are dropped outright, and the confirmed-only variant drops rows without a confirmed breakdown. Dispersion is the negative binomial parameter; under the fitted variance the excess over the mean is the dispersion times the squared mean.*

Excluding 2020, the first COVID season, improves deviance from 3.5785 to 3.5187 and capture from 0.9421 to 0.9483. Excluding 2021 leaves deviance at 3.5606. Restricting to regions observed in at least six seasons raises deviance to 4.0463, the largest degradation in the table, but that variant changes training as well as scoring: it drops 410 training rows and removes Turkey entirely, so training falls from 3,379 rows and 16 countries to 2,969 rows and 8. Applied to the same 1,397 scored rows without refitting, the reported model gives 3.6082, so about a third of the degradation is the row restriction and the rest is the change in training composition. The variant therefore says little about shallow regions on its own, and is reported as a stress test of the fit rather than as evidence about them.

Freeing the population coefficient lowers deviance to 3.4440 and count error to 1.2260. The coefficient is 0.357 (0.159 to 0.556), excluding the offset's implicit 1.0, but the freed variant predicts a mean of 0.5880 against 1.2385 observed, a 53% shortfall where the reported model is 32% short. Restricting the outcome and its lag to confirmed cases leaves capture at 0.9417.

Substituting mapped land-cover water for the summer wet fraction changes deviance to 3.5437, and repeating the screen under Spearman correlation, which retains both water features, gives 3.5410. Dropping Bremerhaven, Ceuta and Melilla changes deviance to 3.5940, and the dispersion estimate stays at 0.8379 because those three regions hold 18 rows and no case in any season, so the count part sees the same 418 training positives either way.

The ninth variant restricts the case definition, and it asks whether the result survives when only confirmed cases count, which is a narrower outcome than the total. The outcome and its lag are cut to the confirmed count, which is present for 777 of the 801 rows that carry a count, so the 20 total-only rows in the scored set lose their outcome and the set falls to 1,393 rows and 1,529 cases. Deviance falls to 3.3480, log-scale error to 0.2223, count error to 1.1642 and dispersion to 0.7238, while capture holds at 0.9417. This variant redefines the outcome rather than only trimming rows, so the lower deviance is expected arithmetic rather than a better fit: the scored cases fall from 1,750 to 1,529 and the training positives from 418 to 331, and a model predicting a smaller target will show a smaller deviance on it. The rows dropped are the 24 that carry a total without a confirmed breakdown, but the count falls by far more than those rows can account for, because the confirmed count is the smaller of the two totals wherever both exist. The variant is therefore a case-definition check on whether the ranking survives, and it does: capture stays at 0.9417. That single number is the variant's whole contribution, because the deviance cannot separate a better fit from a smaller target.

Eight specification variants, refitted and rescored on the same headline rows (Supplementary Table S3 and Note 1), leave capture between 0.9343 and 0.9483, a spread of 0.014, so the ranking is the stable part. Excluding 2020 improves deviance from 3.5785 to 3.5187; restricting to regions observed in six seasons raises it to 4.0463, the largest change, though that variant also removes Turkey from training and most of the change comes from training composition.

### 5.7 Which features carry the signal

Figure 8 plots the fitted coefficients of both parts, one panel per part, with the country intercepts omitted.

Refitting without each of the eight countries in turn shows which of those coefficients survive the change of training set. Spring temperature stays between 1.346 and 1.652, and water recurrence between −0.316 and −0.206, so both hold their sign and rough size in every refit. Mean elevation moves from 0.168 to 1.361 across the same eight refits, which is wider than its own interval and more than the value the pooled fit reports. Elevation is also the feature with the highest variance inflation factor in Table 2, so the two readings agree that its coefficient is the least settled in the model.

![Figure 8](figures/fig7_importance.png)

**Figure 8. Fitted coefficients for the pooled model.** Part A coefficients are log-odds with country-bootstrap 95% intervals. Part B coefficients are log cases with Wald intervals from the cluster-robust covariance, which Table 7 prints and the figure does not draw, because resampling 16 countries made the count fit singular or unbounded in 34 of 400 draws. Country intercepts are controls rather than findings, and the dispersion parameter is a variance term, so neither is drawn.

**Table 7. Coefficients by block, so a reader can see where the signal sits.**

| Block | Feature | Part A coefficient | Part A 95% interval | Part B coefficient | Part B 95% interval |
|---|---|---:|---|---:|---|
| Climate | Mean spring (Apr-May) air temperature (°C) | +1.547 | +0.685 to +1.832 | +0.497 | +0.105 to +0.888 |
| Climate | Total spring precipitation (mm) | +0.366 | -0.260 to +0.767 | not entered | - |
| Climate | Mean spring relative humidity (%) | +0.178 | -0.446 to +0.635 | not entered | - |
| Climate | Mean spring wind speed (m s⁻¹) | -0.451 | -1.113 to +0.319 | not entered | - |
| Climate | Mean spring normalised difference vegetation index (index) | -0.275 | -0.447 to +0.667 | not entered | - |
| Water | Share of the months, 2015-2021, in which the region's surface water was present (proportion) | -0.097 | -0.430 to +0.583 | not entered | - |
| Water | Share of the years, 2015-2021, in which surface water returned (proportion) | -0.297 | -0.548 to -0.157 | not entered | - |
| Water | Share of the region that is wet in summer (proportion) | +0.279 | -0.277 to +0.517 | -0.012 | -0.103 to +0.079 |
| Water | Variation in summer water area (source units) | +0.316 | -0.563 to +0.523 | not entered | - |
| Water | Surface water area in summer (km²) | +0.098 | -0.437 to +0.490 | not entered | - |
| Land cover | Share of the region under inland wetland (proportion) | -0.025 | -0.353 to +0.400 | not entered | - |
| Land cover | Share of the region under agriculture (proportion) | +1.278 | -0.767 to +2.597 | not entered | - |
| Land cover | Share of the region under irrigation (proportion) | +0.224 | -1.085 to +0.473 | +0.176 | -0.450 to +0.802 |
| Land cover | Share of the region under rice (proportion) | -0.094 | -0.437 to +0.862 | -0.079 | -0.540 to +0.382 |
| Land cover | Share of the region under urban fabric (proportion) | +0.891 | -0.829 to +1.926 | not entered | - |
| Land cover | Share of the region under forest (proportion) | +0.936 | -0.910 to +1.878 | +0.048 | -0.073 to +0.169 |
| Terrain | Mean elevation (m) | +0.646 | -1.305 to +1.124 | not entered | - |
| Terrain | Minimum elevation (m) | -0.477 | -0.760 to +0.718 | -0.187 | -0.374 to +0.000 |
| Demography | Residents per square kilometre (persons per km²) | -0.219 | -0.599 to +0.205 | not entered | - |
| Demography | Share of residents aged 65 and over (proportion) | +0.426 | -0.441 to +1.349 | not entered | - |
| Recent history | Previous season's case count | +0.460 | +0.198 to +1.035 | -0.060 | -0.164 to +0.044 |

*Part A coefficients are on the log-odds scale with country-bootstrap 95% intervals; Part B coefficients are on the log-count scale, per standard deviation of the feature as fitted, with Wald intervals from the cluster-robust covariance. "not entered" means the feature was not offered to that part, which is a specification choice and not a null result. No p-value is printed, because with 16 clusters a nominal p is the least trustworthy summary available and section 4.3 says so; an interval that excludes zero does the same work without that assumption.*

Table 7 groups the coefficients by block.

In the count part, spring temperature again leads, at 0.497, and is the only one of the seven features whose nominal p-value clears 0.05; minimum elevation is next at -0.187 (p = 0.050). The country intercepts for Italy (0.978), Romania (0.763), Greece (2.172) and Hungary (0.733) are individually significant. Because the count part is fitted to 418 positive rows, seven features leave little room for a within-country signal, and much of what it explains is between-country. Its interval is Wald, because a country bootstrap did not hold up: twenty of four hundred draws sent the upper limit above 10^3. Null terms are kept so a reader can see how much of the specification is not working. Summer temperature is absent for the collinearity reason given in section 4.4.

### 5.8 What the evaluation set leaves out

Coverage is derived from the case tables, so a country-season with no cases is absent rather than zero (Section 4.1). The effect can be bounded because the panel keeps the absent region- seasons. Scoring the frozen model on the full regional grid for the eight headline countries, reading each absent row as a zero, gives 1,448 rows; prevalence falls from 0.1465 to 0.1430 and capture at 20% is 0.9436 against 0.9421, and deviance from 3.5785 to 3.4940. Defining the roster from the 16 countries that report at NUTS3 in any training season gives 2,018 rows and 217 positives; prevalence falls to 0.1075 and deviance from 3.5785 to 2.7923, while capture holds at 0.9499. The headline prevalence is therefore inflated by about a third by the frame, and the ranking is not (Supplementary Note 2).

The roster correction is larger, because it also has to bring back the countries the headline set drops. Defining the roster from the 16 countries that report at NUTS3 in any training season, and scoring every one of them in both test seasons with an absent region read as zero, gives 2,018 rows and 217 positives. Prevalence falls from 0.1465 to 0.1075 and deviance from 3.5785 to 2.7923, while capture at 20% holds at 0.9499 against 0.9421. The headline prevalence is therefore inflated by about a third by the way the frame is built, and the ranking result is not: the two sets agree on capture to within 0.008.

The 20% budget is one point on a curve, which the numbers below trace. Capture rises with the budget from 0.5388 at 5% to 0.7188 at 10%, 0.9421 at 20%, 0.9634 at 25% and 0.9918 at 40%. The curve is smooth and steepest between 5% and 15%, so the top fifth is not a threshold at which the ordering changes; it is a convenient point on a monotone trade-off between surveillance effort and cases reached.

Two calibration summaries are worth separating, because they answer different questions. On the probability scale, an ordinary least-squares slope of observed presence on the forecast probability is 1.1331 for the hurdle, against 1.0335 for the climate-only hurdle and 0.9752 for the recoded XGBoost. On the logit scale, the logistic calibration slope of observed presence on the forecast logit is 1.0145 with an intercept of 0.796. A slope near one with a positive intercept means the probabilities sit low: the fitted line implies an observed presence rate of about 0.69 where the model forecasts 0.5, and a slope alone would not establish calibration. The reliability table tells a sharper story at the top: the highest decile is forecast at 0.570 and observed at 0.697, and the ninth decile is forecast at 0.201 against an observed 0.390. The model is therefore under-confident exactly where a prioritisation decision is made, which is the opposite of the usual failure and the reason the capture numbers exceed the probability values.

Country totals diverge in both directions, and the pooled figure averages them away, so the headline set is reported here by country. Across the whole headline set the model predicts 1,187 against 1,750 observed, a shortfall of 32.1%. That aggregate is the sum of two very different errors: Italy is predicted at 432 against 1,059 observed, a ratio of 0.41, and Spain at 161 against 23, a ratio of 7.0. Greece is close, at 420 against 444. A single calibration slope fitted to country means cannot represent both directions, which is why the totals are reported rather than summarised.

The environmental block earns its place once the comparison is matched, and section 5.2 cannot show that because it compares the full model with a climate-only one, but that contrast changes the history, population and country terms at the same time. Holding all three fixed and removing only the 18 environmental features gives deviance 4.0995 against 3.5785, capture 0.8658 against 0.9421 and log-scale error 0.2963 against 0.2486. The block is therefore worth 0.521 of deviance and 0.076 of capture on its own, which is the claim section 5.2 could not make.

Pooling the two test seasons hides how differently the model does in each, because in 2022 it scores a deviance of 4.9051 on 724 rows and 92 positives, and captures 0.9634 of cases at 20%. In 2023 it scores 2.1844 on 689 rows and 115 positives, and captures 0.9207. The deviance gap is the Italian 2022 season, which holds 723 of that year's cases in 107 regions; the capture gap runs the other way, so the easier year to predict in level terms is the harder one to rank.

Training to 2019 and testing 2020, then to 2020 and testing 2021, to 2021 and testing 2022, and to 2022 and testing 2023, on the wider nineteen-country frame, the hurdle captures 0.9367, 0.9353, 0.9405 and 0.9035 of cases, against 0.7943, 0.8201, 0.6880 and 0.8184 for persistence and 0.8386, 0.9137, 0.9026 and 0.8823 for the climate-only hurdle. That band holds whichever boundary is chosen, so it is the stable part of the result.

## 6 Discussion

The central result is a split verdict, and we think the split is the finding. A two-part model fitted to climate, water and land cover places 94.2% of cases in the top fifth of regions, but that is one operating point rather than a general ranking advantage: XGBoost leads at 5% and 15%, and the difference at 20% is not distinguishable from zero. Counts are the weaker half: the boosted model scores 3.2616 on deviance against 3.5785 here. Against persistence the hurdle wins on deviance by -5.345 and loses on log1p error by +0.061. What the hurdle adds is two estimable parts and a readable coefficient for each feature, which is a reason to fit it, not a reason to expect better predictions.

The split is the result, and it follows from a design fact: the covariates are whole-season aggregates, so the ranking is retrospective: it says which regions were most suitable for transmission in a season whose totals are already in hand. That supports prioritisation between regions and does not support a forecast issued in May, which would need the covariates available in May. Work that does forecast from seasonal climate is a different design and a different paper [107], and municipal early-warning systems in Greece show what that design requires [108].

For choosing where to intensify vector surveillance and blood-donation screening, the hurdle places 94.2% of held-out cases in the top fifth of regions at that budget, and that share is what a prioritisation decision consumes. For how many cases to expect in a named region, the boosted model is 0.228 lower on absolute count error and persistence is 0.061 lower on log-scale error, so neither ranking nor level has a single best model.

The Germany result is the most important caveat. Pooled capture of 0.9421 falls to 0.6869 when Germany is removed under the default proportional budget, which suggests part of the headline number comes from ranking a large block of German zeros. Germany contributes 802 of 1,413 rows but 22 of 1,750 cases, so the pooled view weights a country with almost no transmission heavily. Holding the budget fixed puts the hurdle first at 0.9509, so the pooled number is not simply inflated: it depends on which question the metric is asked. Both readings are point estimates, and the bootstrap interval belongs to the pooled comparison alone, so neither Germany reading carries an interval of its own.

Two coefficients run against the intuitive direction. The first is surface-water recurrence at -0.297 (-0.548 to -0.157), which excludes zero and suggests that water returning every year is less favourable than water that fills intermittently, consistent with Culex pipiens breeding in small temporary containers and with permanent water supporting more larval predators [109, 110]. The paper records that consistency rather than a mechanism. Summer temperature carries no count coefficient because it was dropped for the collinearity reason given in the Results.

The offset assumption is not supported by the data, and freeing it improves the fit. With the population coefficient fixed at one, dispersion is 0.8379; freed, it falls to 0.7104 and both deviance and count error improve. The fitted coefficient of 0.357 is far from one, which suggests cases scale with population much less than proportionally, plausibly because larger regions contain a dense core and a sparse periphery. The paper keeps the offset anyway: the freed variant lowers the mean prediction from a 32% shortfall to a 53% one, and a fixed elasticity keeps the count part comparable with published models. The assumption is a limitation, stated here and tested in the Results.

## 7 Limitations

The model under-predicts the level by 32%: predicted mean count is 0.8403 against 1.2385 observed, because it learns 2016-2021 and is scored on the larger 2022-2023 seasons, where prevalence is 0.1465 against 0.1237. We tested recalibration and rejected it. A scale fitted on training folds ranged from 0.325 to 1.450, and the one correction that would fix the level, an oracle rescale by 1.4738, improves deviance to 3.4152 but worsens log1p error to 0.2687 and count error to 1.5029. The bias is reported because the only correction that would remove it is estimated from the years being predicted.

**An observed zero is a reporting status, not a measured absence.** Every observed-zero row carries no count in the source, so the panel records that a system reported nothing rather than that no transmission occurred. Germany supplies 3,152 of the 6,807 zeros, 46%, and Italy a further 808, so the zero mass is concentrated in two national documentation practices. A model trained on this panel learns those practices alongside any biology, which is one reason the presence coefficients carry wide intervals.

Inference is limited by 16 clusters. Against a country-level bootstrap, three of the 21 presence features exclude zero; the land-cover block does not, so its large point estimates are not established effects. The count part fits 13 parameters on the same 16 clusters, with a Wald interval.

**Notified counts are surveillance outcomes, not infections.** The ratio of detected to total infections varies by country and season, and nothing in this design estimates it. A region with intensive surveillance will appear to have more transmission than a comparable region with passive surveillance.

**Regional attribution is imperfect before 2021.** Counts reported at a coarser geography are recorded as not covered rather than assigned to a region, which reduces the effective sample for the early seasons and may bias the training set toward countries with good regional reporting.

**The forecast block is a retrospective pseudo-forecast.** It covers 2024, not 2026, and is never scored: the model is fitted on 2016-2021 and emits 1,067 predicted counts for 2024 to demonstrate the output. A further 34 of those rows lack a covariate for the Netherlands, Albania and Germany and are reported as missing rather than imputed. No 2026 prediction exists, because the 2026 environmental covariates were incomplete when the panel was frozen.

**The transfer test covers eight countries.** The headline set is those with a complete 2022-2023 record at NUTS3. Countries outside it, including France and Croatia, are held out of the main evaluation, so the panel is broader than the evaluation.

**The collinearity screen uses Pearson correlation, which measures linear association.** Two features with a strong non-linear relationship would pass the screen, and the Spearman variant in section 5.6 shows the water pair sits close to the threshold.

## 8 Conclusion

We have described an open NUTS3 panel that records not only case counts but whether a count exists, and a two-part model that separates presence from size. At a 20% budget it places 94.2% of cases in the top fifth of regions, not detectably better than a boosted model at that budget and behind it at smaller ones, and its presence output discriminates strongly while spreading its probabilities too narrowly over the observed range. It does not predict counts better than a gradient-boosted alternative, it under-predicts the level by 32%, and its ranking position depends on whether the capture budget is held fixed when Germany is removed.

## Data and code availability

The panel, the model frame, the frozen intermediates, the metrics and every table are released in the project repository at https://github.com/darylfung96/west-nile-europe-panel under version v1.2.0, with a SHA-256 digest for each released file and a codebook for every column. Release follows the FAIR principles [111, 112, 113], and the case for open data and code alongside a paper is well made [114, 115, 116]. The release holds the five derived data files, the frozen intermediates and the code that builds them; code is MIT and the data CC BY 4.0. A reviewer bundle with the same files accompanies this submission, and a DOI will be registered against the tagged release at acceptance.

Reproduction runs from the released files. `make test` restores the frozen intermediates and runs 204 checks, including the one that maps every number quoted here to a row in the frozen metrics fixture. `make hurdle` refits the model and regenerates those metrics. Rebuilding the panel from the cached sources is a longer path, documented in the repository, and is not needed to check the numbers reported here.

**Table 8. Provenance of every quantity the paper reports.**

| Quantity | Value | Source |
|---|---|---|
| Rows in the panel | `16,654` | panel_2016_2026.csv |
| Regions, countries | `1,514, 37` | panel_2016_2026.csv |
| Rows in the model frame | `6,111` | model_frame.csv |
| Training rows, positive | `3,379, 418` | model_frame.csv |
| Headline test rows, cases | `1,413, 1,750` | hurdle_metrics.csv |
| Random seed | `20261110` | hurdle_fit.json |
| Dispersion | `0.837852` | hurdle_fit.json |
| Population elasticity | `1.0832` | hurdle_fit.json |
| Data hash | `389d1eee90dbeaa4` | over code, season, y, split |
| Content hash | `486575566a9a7f99` | over modelled feature values |
| Code hash | `f07585c3e557a249` | over the model modules |
| Metrics fixture | `284 rows` | tests/fixtures/hurdle_metrics_frozen.csv |

*Hashes are SHA-256 digests over the named inputs, so a changed input is detectable. The metrics fixture is committed because the interim directory is not versioned.*

Table 8 lists the provenance values, so a reader can reproduce the fit.

Two hashes record what the frozen fixture was computed from. The data hash covers the row keys and outcomes; the code hash covers every module used in scoring. A change to either is detectable, and a changed number cannot pass the test suite silently.

## Author contributions

To be completed. Placeholder block: author order, contributions and affiliations are settled before submission.

## Funding

To be completed before submission, since a journal requires the statement whether or not money changed hands. The block will name any funder, its grant number and its role, and if the work received no external funding it will say so explicitly.

## Ethics statement

This study analyses aggregate case counts that national public-health authorities have already published, at the resolution of NUTS3 regions. It involves no individual-level records, no identifiable information, no recruitment, no intervention and no contact with human participants, so it required no ethics approval and no informed consent. The counts reach the panel as they were published, so the panel identifies no source beyond the country and region codes those published tables already carry.

## Competing interests

The authors declare no competing interests.

## Acknowledgements

We thank the European Centre for Disease Prevention and Control for publishing the annual regional case tables on which the panel depends, and the national public-health institutes whose reports those tables consolidate. The environmental features derive from the Copernicus Climate Change Service ERA5-Land reanalysis and the JRC Global Surface Water product, both of which are made available free of charge.

## References

<!-- 116 entries, generated from references.md in first-citation order. -->

1. Petersen LR. Global Epidemiology of West Nile Virus. West Nile Encephalitis Virus Infection: 1-23. (2009). https://doi.org/10.1007/978-0-387-79840-0_1
2. Sambri V, Capobianchi M, Charrel R, et al. West Nile virus in Europe: emergence, epidemiology, diagnosis, treatment, and prevention. Clinical Microbiology and Infection 19: 699-704. (2013). https://doi.org/10.1111/1469-0691.12211
3. Zannoli S, Sambri V. West Nile Virus and Usutu Virus Co-Circulation in Europe: Epidemiology and Implications. Microorganisms 7: 184. (2019). https://doi.org/10.3390/microorganisms7070184
4. Simonin Y. Circulation of West Nile Virus and Usutu Virus in Europe: Overview and Challenges. Viruses 16: 599. (2024). https://doi.org/10.3390/v16040599
5. Charles P, Zeller H, Bonnotte B, et al. Imported West Nile Virus Infection in Europe. Emerging Infectious Diseases 9: 750-750. (2003). https://doi.org/10.3201/eid0906.020723
6. Gould EA. Implications for Northern Europe of the emergence of West Nile virus in the USA. Epidemiology and Infection 131: 583-589. (2003). https://doi.org/10.1017/s0950268803008707
7. Paz S. The west nile virus outbreak in Israel (2000) from a new perspective: The regional impact of climate change. International Journal of Environmental Health Research 16: 1-13. (2006). https://doi.org/10.1080/09603120500392400
8. Calistri P. Epidemiology of West Nile in Europe and in the Mediterranean Basin. The Open Virology Journal 4: 29-37. (2010). https://doi.org/10.2174/1874357901004010029
9. Martin MF, Simonin Y. West Nile virus historical progression in Europe. Virologie 23: 265-270. (2019). https://doi.org/10.1684/vir.2019.0787
10. Malkinson M, Banet C. The Role of Birds in the Ecology of West Nile Virus in Europe and Africa. Current Topics in Microbiology and Immunology: 309-322. (2002). https://doi.org/10.1007/978-3-642-59403-8_15
11. Stiasny K, Aberle SW, Heinz FX. Retrospective identification of human cases of West Nile virus infection in Austria (2009 to 2010) by serological differentiation from Usutu and other flavivirus infections. Eurosurveillance 18. (2013). https://doi.org/10.2807/1560-7917.es2013.18.43.20614
12. Burki T. Increase of West Nile virus cases in Europe for 2018. The Lancet 392: 1000. (2018). https://doi.org/10.1016/s0140-6736(18)32286-4
13. Bagcchi S. Increase of West Nile virus cases in Europe. The Lancet Infectious Diseases 26: e449. (2026). https://doi.org/10.1016/s1473-3099(26)00540-2
14. Wise J. West Nile virus: Cases rise in parts of Europe. BMJ 394: e100417. (2026). https://doi.org/10.1136/bmj-2026-100417
15. Science News. Europe hit by a record West Nile virus season. Science. (2026). https://doi.org/10.1126/science.z17t5rf
16. Barzon L, Squarzon L, Cattai M, et al. West Nile virus infection in Veneto region, Italy, 2008-2009. Eurosurveillance 14. (2009). https://doi.org/10.2807/ese.14.31.19289-en
17. Delbue S, Ferrante P, Mariotto S, et al. Review of West Nile virus epidemiology in Italy and report of a case of West Nile virus encephalitis. Journal of NeuroVirology 20: 437-441. (2014). https://doi.org/10.1007/s13365-014-0276-0
18. Calistri P, Conte A, Monaco F, et al. Possible drivers for the increased West Nile virus transmission in Italy in 2018. International Journal of Infectious Diseases 79: 27-28. (2019). https://doi.org/10.1016/j.ijid.2018.11.082
19. Calistri P, Savini L, Candeloro L, et al. A Transitional Model for the Evaluation of West Nile Virus Transmission in Italy. Transboundary and Emerging Diseases 63: 485-496. (2016). https://doi.org/10.1111/tbed.12290
20. Christodoulou M, Billinis C, Papagiannis D. West Nile virus in Greece: One Health surveillance for early warning. Academia Global and Public Health 2. (2026). https://doi.org/10.20935/acadphealth8615
21. Sotelo E, Fernandez-Pinero J, Llorente F, et al. Characterization of West Nile virus isolates from Spain: New insights into the distinct West Nile virus eco-epidemiology in the Western Mediterranean. Virology 395: 289-297. (2009). https://doi.org/10.1016/j.virol.2009.09.013
22. Lachmann R, Domingo C, Frank C, et al. West Nile Virus Emergence in Germany 2019: Looking for Hidden Human West Nile Virus Infections. Vector-Borne and Zoonotic Diseases 24: 396-401. (2024). https://doi.org/10.1089/vbz.2023.0103
23. Bakonyi T, Hubálek Z, Rudolf I, et al. Novel Flavivirus or New Lineage of West Nile Virus, Central Europe. Emerging Infectious Diseases 11: 225-231. (2005). https://doi.org/10.3201/eid1102.041028
24. Papa A, Testa T, Papadopoulou E. Detection of West Nile virus lineage 2 in the urine of acute human infections. Journal of Medical Virology 86: 2142-2145. (2014). https://doi.org/10.1002/jmv.23949
25. Marini G, Manica M, Delucchi L, et al. Spring temperature shapes West Nile virus transmission in Europe. Acta Tropica 215: 105796. (2021). https://doi.org/10.1016/j.actatropica.2020.105796
26. Semenza JC, Tran A, Espinosa L, et al. Climate change projections of West Nile virus infections in Europe: implications for blood safety practices. Environmental Health 15. (2016). https://doi.org/10.1186/s12940-016-0105-4
27. Farooq Z, Sjödin H, Semenza JC, et al. European projections of West Nile virus transmission under climate change scenarios. One Health 16: 100509. (2023). https://doi.org/10.1016/j.onehlt.2023.100509
28. Heidecke J, Lavarello Schettini A, Rocklöv J. West Nile virus eco-epidemiology and climate change. PLOS Climate 2: e0000129. (2023). https://doi.org/10.1371/journal.pclm.0000129
29. Fay RL, Keyel AC, Ciota AT. West Nile virus and climate change. Advances in Virus Research 111: 147-193. (2022). https://doi.org/10.1016/bs.aivir.2022.08.002
30. Erazo D, Grant E, Ghisbain G, et al. Contribution of climate change to the spatial expansion of West Nile virus in Europe. Nature Communications 15: 1196. (2024). https://doi.org/10.1038/s41467-024-45290-3
31. Richards SL, Mores CN, Lord CC, et al. Impact of Extrinsic Incubation Temperature and Virus Exposure on Vector Competence of Culex pipiens quinquefasciatus Say (Diptera: Culicidae) for West Nile Virus. Vector-Borne and Zoonotic Diseases 7: 629-636. (2007). https://doi.org/10.1089/vbz.2007.0101
32. Vollans M, Day J, Cant S, et al. Modelling the temperature dependent extrinsic incubation period of West Nile Virus using Bayesian time delay models. Journal of Infection 89: 106296. (2024). https://doi.org/10.1016/j.jinf.2024.106296
33. Heidecke J, Wallin J, Fransson P, et al. Uncovering temperature sensitivity of West Nile virus transmission: novel computational approaches to mosquito-pathogen trait responses. (2024). https://doi.org/10.1101/2024.09.16.613097
34. Becker N. Influence of climate change on mosquito development and mosquito-borne diseases in Europe. Parasitology Research 103: 19-28. (2008). https://doi.org/10.1007/s00436-008-1210-2
35. Dodson BL, Kramer LD, Rasgon JL. Effects of larval rearing temperature on immature development and West Nile virus vector competence of Culex tarsalis. Parasites & Vectors 5. (2012). https://doi.org/10.1186/1756-3305-5-199
36. Yu D, Madras N, Zhu H. Temperature-driven population abundance model for Culex pipiens and Culex restuans (Diptera: Culicidae). Journal of Theoretical Biology 443: 28-38. (2018). https://doi.org/10.1016/j.jtbi.2018.01.024
37. Sauer FG, Timmermann E, Lange U, et al. Effects of Hibernation Site, Temperature, and Humidity on the Abundance and Survival of Overwintering Culex pipiens pipiens and Anopheles messeae (Diptera: Culicidae). Journal of Medical Entomology 59: 2013-2021. (2022). https://doi.org/10.1093/jme/tjac139
38. Tran A, Sudre B, Paz S, et al. Environmental predictors of West Nile fever risk in Europe. International Journal of Health Geographics 13. (2014). https://doi.org/10.1186/1476-072x-13-26
39. Marcantonio M, Rizzoli A, Metz M, et al. Identifying the Environmental Conditions Favouring West Nile Virus Outbreaks in Europe. PLOS ONE 10: e0121158. (2015). https://doi.org/10.1371/journal.pone.0121158
40. Paz S, Semenza J. Environmental Drivers of West Nile Fever Epidemiology in Europe and Western Asia—A Review. International Journal of Environmental Research and Public Health 10: 3543-3562. (2013). https://doi.org/10.3390/ijerph10083543
41. Talbot B, Ardis M, Kulkarni MA. Influence of Demography, Land Use, and Urban Form on West Nile Virus Risk and Human West Nile Virus Incidence in Ottawa, Canada. Vector-Borne and Zoonotic Diseases 19: 533-539. (2019). https://doi.org/10.1089/vbz.2018.2366
42. Kovach TJ, Kilpatrick AM. Irrigation increases and stabilizes mosquito populations and increases West Nile virus incidence. Scientific Reports 14. (2024). https://doi.org/10.1038/s41598-024-70592-3
43. Sambado S, Sipin TJ, Rennie Z, et al. The paradoxical impact of drought on West Nile virus risk: insights from long-term ecological data. Proceedings of the Royal Society B: Biological Sciences 292. (2025). https://doi.org/10.1098/rspb.2025.1365
44. Sambado S, MacDonald AJ, Konings AG, et al. Water availability has stronger effects on West Nile virus dynamics in water-limited regions. (2026). https://doi.org/10.64898/2026.05.29.728787
45. Deichmeister JM, Telang A. Abundance of West Nile virus mosquito vectors in relation to climate and landscape variables. Journal of Vector Ecology 36: 75-85. (2011). https://doi.org/10.1111/j.1948-7134.2011.00143.x
46. Weng Q. Urban Ecology of West Nile Virus. Techniques and Methods in Urban Remote Sensing: 233-265. (2019). https://doi.org/10.1002/9781119307303.ch10
47. Young JJ, Coulombier D, Domanović D, et al. One Health approach for West Nile virus surveillance in the European Union: relevance of equine data for blood safety. Eurosurveillance 24. (2019). https://doi.org/10.2807/1560-7917.es.2019.24.16.1800349
48. Chevalier V, Lecollinet S, Durand B. West Nile Virus in Europe: A Comparison of Surveillance System Designs in a Changing Epidemiological Context. Vector-Borne and Zoonotic Diseases 11: 1085-1091. (2011). https://doi.org/10.1089/vbz.2010.0234
49. Feng H, Vicco A, Marini G, et al. A Systematic Review of West Nile Virus (Wnv) Human Seroprevalence in Europe. (2023). https://doi.org/10.2139/ssrn.4655110
50. Pisani G, Cristiano K, Pupella S, et al. West Nile Virus in Europe and Safety of Blood Transfusion. Transfusion Medicine and Hemotherapy 43: 158-167. (2016). https://doi.org/10.1159/000446219
51. Barrett ADT. Economic Burden of West Nile Virus in the United States. The American Society of Tropical Medicine and Hygiene 90: 389-390. (2014). https://doi.org/10.4269/ajtmh.14-0009
52. EFSA and ECDC. Surveillance of West Nile virus infections in humans and animals in Europe, monthly report. EFSA Journal 23. (2025). https://doi.org/10.2903/j.efsa.2025.9594
53. Gayle AA. Additive Compendium Map of Outbreak Risk Determinants of West Nile Virus in Europe at NUTS3. medRxiv. (2020). https://doi.org/10.1101/2020.08.27.20183194
54. Moua Y, Kotchi SO, Ludwig A, et al. Mapping the Habitat Suitability of West Nile Virus Vectors in Southern Quebec and Eastern Ontario, Canada, with Species Distribution Modeling and Satellite Earth Observation Data. Remote Sensing 13: 1637. (2021). https://doi.org/10.3390/rs13091637
55. Farooq Z, Semenza J. Spatial diffusion and climatic suitability shape West Nile Virus invasion risk across Europe. (2026). https://doi.org/10.21203/rs.3.rs-10383062/v1
56. Hosseini S, Cohnstaedt LW, Marjani M, Scoglio C. A data-parsimonious model for long-term risk assessments of West Nile virus spillover. Scientific Reports 16: 16794. (2026). https://doi.org/10.1038/s41598-026-47413-w
57. Elith J, Phillips SJ, Hastie T, et al. A statistical explanation of MaxEnt for ecologists. Diversity and Distributions 17: 43-57. (2011). https://doi.org/10.1111/j.1472-4642.2010.00725.x
58. Guisan A, Thuiller W. Predicting species distribution: offering more than simple habitat models. Ecology Letters 8: 993-1009. (2005). https://doi.org/10.1111/j.1461-0248.2005.00792.x
59. Farooq Z, Rocklöv J, Wallin J, et al. Artificial intelligence to predict West Nile virus outbreaks with eco-climatic drivers. The Lancet Regional Health - Europe 17: 100370. (2022). https://doi.org/10.1016/j.lanepe.2022.100370
60. Geffroy M, Bogado Machuca JV, Suzán G, et al. Advances in mosquito-borne disease surveillance using machine learning. New Microbes and New Infections 71: 101757. (2026). https://doi.org/10.1016/j.nmni.2026.101757
61. Ohia CM, Jannatkhah M, Ahmad T. Translational applications of artificial intelligence and machine learning for mosquito-borne disease control in low- and middle-income countries. Public Health 258: 106369. (2026). https://doi.org/10.1016/j.puhe.2026.106369
62. Harsita H. Forecasting human West Nile Virus cases using eco-climate and demographic surveillance data. (2026). https://doi.org/10.58445/rars.3959
63. Goossens S, Sohier C, De Regge N. Vector competence of Belgian Anopheles plumbeus mosquitoes for West Nile virus under different temperature conditions. Parasites & Vectors 19. (2026). https://doi.org/10.1186/s13071-026-07346-9
64. Eidson M, Miller J, Kramer L, et al. Dead Crow Densities and Human Cases of West Nile Virus, New York State, 2000. Emerging Infectious Diseases 7: 662-664. (2001). https://doi.org/10.3201/eid0704.017411
65. Parselia E, Kontoes C, Tsouni A, et al. Satellite Earth Observation Data in Epidemiological Modeling of Malaria, Dengue and West Nile Virus: A Scoping Review. Remote Sensing 11: 1862. (2019). https://doi.org/10.3390/rs11161862
66. Liu H, Weng Q. Enhancing temporal resolution of satellite imagery for public health studies: A case study of West Nile Virus outbreak in Los Angeles in 2007. Remote Sensing of Environment 117: 57-71. (2012). https://doi.org/10.1016/j.rse.2011.06.023
67. Yoo EH. Exploring space-time models for West Nile virus mosquito abundance data. Applied Geography 45: 203-210. (2013). https://doi.org/10.1016/j.apgeog.2013.09.007
68. Baafi J, Zhu H. Modeling Mosquito Dynamics and West Nile Virus Risk in Canada: A Systematic Mapping Review of Approaches and Research Gaps. (2026). https://doi.org/10.32942/x2v70s
69. Mullahy J. Specification and testing of some modified count data models. Journal of Econometrics 33: 341-365. (1986). https://doi.org/10.1016/0304-4076(86)90002-3
70. SAFFAR SE, ADNAN R, GREENE W. PARAMETER ESTIMATION ON HURDLE POISSON REGRESSION MODEL WITH CENSORED DATA. Jurnal Teknologi 57. (2012). https://doi.org/10.11113/jt.v57.1533
71. Hilbe JM. Negative Binomial Regression. (2011). https://doi.org/10.1017/cbo9780511973420
72. Cameron AC, Trivedi PK. Regression Analysis of Count Data. (2013). https://doi.org/10.1017/cbo9781139013567
73. Serres K, Erazo D, Despréaux G, et al. Integrating indicator-based and event-based surveillance data for risk mapping of West Nile virus, Europe, 2006 to 2021. Eurosurveillance 29: 2400084. (2024). https://doi.org/10.2807/1560-7917.ES.2024.29.44.2400084
74. Pettorelli N. The Normalized Difference Vegetation Index. (2013). https://doi.org/10.1093/acprof:osobl/9780199693160.001.0001
75. Pekel JF, Cottam A, Gorelick N, et al. High-resolution mapping of global surface water and its long-term changes. Nature 540: 418-422. (2016). https://doi.org/10.1038/nature20584
76. Feranec J. Chapter 2 Project CORINE Land Cover. European Landscape Dynamics: 9-14. (2016). https://doi.org/10.1201/9781315372860-3
77. Feranec J, Hazeu G, Kosztra B, et al. Chapter 3 CORINE Land Cover Nomenclature. European Landscape Dynamics: 15-26. (2016). https://doi.org/10.1201/9781315372860-4
78. Büttner G. Chapter 7 CORINE Land Cover Products. European Landscape Dynamics: 55-58. (2016). https://doi.org/10.1201/9781315372860-8
79. METZ M, Olufemi O, Daly J, et al. Systematic review and meta-analysis of the seroprevalence of West Nile virus in equids in Europe between 2001 and 2018. (2020). https://doi.org/10.22541/au.159835327.72641685
80. Hsieh YH, Kuo MJ, Hsieh TC, et al. Underreporting and underestimation of gonorrhea cases in the Taiwan National Gonorrhea Notifiable Disease System in the Tainan region: evaluation by a pilot physician-based sentinel surveillance on Neisseria gonorrhoeae infection. International Journal of Infectious Diseases 13: e413-e419. (2009). https://doi.org/10.1016/j.ijid.2009.02.006
81. Books SJ. Regarding “The Completeness, Validity, and Timeliness of AIDS Surveillance Data”. Annals of Epidemiology 12: 284. (2002). https://doi.org/10.1016/s1047-2797(02)00249-1
82. NNDSS Annual Report Writing Group. Australia’s notifiable disease status, 2012: Annual report of the National Notifiable Diseases Surveillance System. Communicable Diseases Intelligence 39: 46-136. (2015). https://doi.org/10.33321/cdi.2015.39.7
83. NNDSS Annual Report Writing Group. Australia’s notifiable disease status, 2015: Annual report of the National Notifiable Diseases Surveillance System. Communicable Diseases Intelligence 43. (2019). https://doi.org/10.33321/cdi.2019.43.6
84. NNDSS Annual Report Writing Group. Australia’s notifiable disease status, 2016: Annual report of the National Notifiable Diseases Surveillance System. Communicable Diseases Intelligence 45. (2021). https://doi.org/10.33321/cdi.2021.45.28
85. Rosu ME, Sacco C, Giufrè M, et al. Evaluation of the simplicity, representativeness, data completeness and timeliness of the national surveillance system for invasive Haemophilus influenzae disease in Italy, 2016–2023. Scientific Reports 16. (2026). https://doi.org/10.1038/s41598-026-59945-2
86. Martinot M. The interest and benefits of real-time mapping of notifiable infectious diseases. Infectious Diseases Now 56: 105188. (2026). https://doi.org/10.1016/j.idnow.2025.105188
87. Lair S, Shearn-Bochsler VI, Zimmer M. West Nile virus (avian) case definition for wildlife. Techniques and Methods. (2024). https://doi.org/10.3133/tm19c1
88. Lindsey Jk. Overdispersion and cluster models. Modelling Frequency and Count Data: 231-258. (1995). https://doi.org/10.1093/oso/9780198523314.003.0010
89. VIVES J. OVERDISPERSION TESTS IN COUNT-DATA ANALYSIS. Psychological Reports 103: 145. (2008). https://doi.org/10.2466/pr0.103.5.145-160
90. Zuur AF, Ieno EN, Elphick CS. A protocol for data exploration to avoid common statistical problems. Methods in Ecology and Evolution 1: 3-14. (2009). https://doi.org/10.1111/j.2041-210x.2009.00001.x
91. Strobl C, Boulesteix AL, Zeileis A, et al. Bias in random forest variable importance measures: Illustrations, sources and a solution. BMC Bioinformatics 8. (2007). https://doi.org/10.1186/1471-2105-8-25
92. OLDEN J. An accurate comparison of methods for quantifying variable importance in artificial neural networks using simulated data. Ecological Modelling. (2004). https://doi.org/10.1016/s0304-3800(04)00156-5
93. Chen T, Guestrin C. XGBoost. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining: 785-794. (2016). https://doi.org/10.1145/2939672.2939785
94. Lambert D. Zero-Inflated Poisson Regression, with an Application to Defects in Manufacturing. Technometrics 34: 1. (1992). https://doi.org/10.2307/1269547
95. Adarabioyo MI, Ipinyomi RA. Comparing Zero-inflated Poisson, Zero-inflated Negative Binomial and Zero-inflated Geometric in Count Data with Excess Zero. Asian Journal of Probability and Statistics: 1-10. (2019). https://doi.org/10.9734/ajpas/2019/v4i230113
96. Breiman L. Random Forests. Machine Learning 45: 5-32. (2001). https://doi.org/10.1023/a:1010933404324
97. Gneiting T, Raftery AE. Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association 102: 359-378. (2007). https://doi.org/10.1198/016214506000001437
98. Efron B. Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics 7: 1-26. (1979). https://doi.org/10.1214/aos/1176344552
99. Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society Series B 69: 369-390. (2007). https://doi.org/10.1111/j.1467-9868.2007.00593.x
100. Cameron AC, Gelbach JB, Miller DL. Bootstrap-based improvements for inference with clustered errors. Review of Economics and Statistics 90: 414-427. (2008). https://doi.org/10.1162/rest.90.3.414
101. Roberts DR, Bahn V, Ciuti S, et al. Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40: 913-929. (2017). https://doi.org/10.1111/ecog.02881
102. Ploton P, Mortier F, Réjou-Méchain M, et al. Spatial validation reveals poor predictive performance of large-scale ecological mapping models. Nature Communications 11. (2020). https://doi.org/10.1038/s41467-020-18321-y
103. Mahabir C, Hicks F, Fayek AR. Transferability of a neuro-fuzzy river ice jam flood forecasting model. Cold Regions Science and Technology 48: 188-201. (2007). https://doi.org/10.1016/j.coldregions.2006.12.004
104. Chen W, Olden JD. Evaluating transferability of flow–ecology relationships across space, time and taxonomy. Freshwater Biology 63: 817-830. (2017). https://doi.org/10.1111/fwb.13041
105. Fehr J, Piccininni M, Kurth T, et al. Assessing the transportability of clinical prediction models for cognitive impairment using causal models. (2022). https://doi.org/10.1101/2022.03.01.22271617
106. Nadeau C, Bengio Y. Inference for the Generalization Error. Machine Learning 52: 239-281. (2003). https://doi.org/10.1023/a:1024068626366
107. Pappa A, Kioutsioukis I. An explainable machine-learning framework for seasonal early warning of West Nile virus using predictive climate data. iScience 29: 118062. (2026). https://doi.org/10.1016/j.isci.2026.118062
108. Angelou A, Pappa A, Markov PV, et al. Early warning system of the seasonal West Nile virus infection risk in humans in northern Greece, 2020-2024. Scientific Reports 15: 7129. (2025). https://doi.org/10.1038/s41598-025-91996-9
109. Jackson BT, Paulson SL. Seasonal abundance of Culex restuans and Culex pipiens in southwestern Virginia through ovitrapping. Journal of the American Mosquito Control Association 22: 206-212. (2006). https://doi.org/10.2987/8756-971x(2006)22[206:saocra]2.0.co;2
110. O'Meara GF, Cutwa-Francis M, Rey JR. Seasonal Variation in the Abundance of Culex nigripalpus and Culex quinquefasciatus in Wastewater Ponds at Two Florida Dairies. Journal of the American Mosquito Control Association 26: 160-166. (2010). https://doi.org/10.2987/09-5971.1
111. Wilkinson MD, Dumontier M, Aalbersberg IJ, et al. The FAIR Guiding Principles for scientific data management and stewardship. Scientific Data 3. (2016). https://doi.org/10.1038/sdata.2016.18
112. Dumontier M. A formalization of one of the main claims of “The FAIR Guiding Principles for scientific data management and stewardship” by Wilkinson et al. 2016. Data Science 5: 53-56. (2022). https://doi.org/10.3233/ds-210047
113. Sunami N. Research Data Management towards FAIR. (2024). https://doi.org/10.53962/kr9t-rzak
114. Isbell DR. Open Science, Data Analysis, and Data Sharing. (2021). https://doi.org/10.31219/osf.io/pdj9y
115. Suber P. OA for text, data, and code to make research reproducible. (2007). https://doi.org/10.63485/2w8zh-6te13
116. Bogan A, Platt L. Advancing reproducible and transparent research with practical skills in data and code management. (2025). https://doi.org/10.22541/essoar.176590620.05979262/v1

## Appendix A. Variable codebook

The panel holds 16,654 rows and 50 columns.

| Column | Unit | Description | Source |
|---|---|---|---|
| `code` | identifier | NUTS3 2021 code, or GAUL code outside the EU/EFTA area | GISCO boundary file |
| `name` | text | Region name | GISCO boundary file |
| `country` | identifier | ISO 3166-1 alpha-2 country code | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `country_name` | text | Country name | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `season` | year | Season year, 2016-2026 | GISCO boundary file |
| `longitude` | degrees | Longitude of the representative point, WGS84 | GISCO boundary file |
| `latitude` | degrees | Latitude of the representative point, WGS84 | GISCO boundary file |
| `area_km2` | km² | Region area | GISCO boundary file |
| `population` | persons | Resident population | Eurostat, joined through GISCO boundaries |
| `population_density` | persons per km² | Residents per square kilometre | Eurostat, joined through GISCO boundaries |
| `elderly_fraction` | proportion | Share of residents aged 65 and over | Eurostat, joined through GISCO boundaries |
| `population_year` | year | Year the population value refers to | Eurostat, joined through GISCO boundaries |
| `gsw_occurrence` | proportion | Share of the months, 2015-2021, in which the region's surface water was present | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `gsw_seasonality` | months | Months per year in which surface water is present, 2015-2021 | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `gsw_recurrence` | proportion | Share of the years, 2015-2021, in which surface water returned | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `summer_wet_fraction` | proportion | Share of the region that is wet in summer | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `summer_wet_months` | source units | Summer wetness duration, product definition | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `summer_water_std` | source units | Variation in summer water area | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `summer_water_km2` | km² | Surface water area in summer | JRC Global Surface Water (2015-2021 climatology), CORINE |
| `lc_agriculture_fraction` | proportion | Share of the region under agriculture | CORINE Land Cover 2018 |
| `lc_irrigated_fraction` | proportion | Share of the region under irrigation | CORINE Land Cover 2018 |
| `lc_rice_fraction` | proportion | Share of the region under rice | CORINE Land Cover 2018 |
| `lc_wetland_fraction` | proportion | Share of the region under inland wetland | CORINE Land Cover 2018 |
| `lc_water_fraction` | proportion | Share of the region under water bodies | CORINE Land Cover 2018 |
| `lc_urban_fraction` | proportion | Share of the region under urban fabric | CORINE Land Cover 2018 |
| `lc_forest_fraction` | proportion | Share of the region under forest | CORINE Land Cover 2018 |
| `elevation_mean_m` | m | Mean elevation | SRTM 30 m, averaged to the NUTS3 polygon |
| `elevation_min_m` | m | Minimum elevation | SRTM 30 m, averaged to the NUTS3 polygon |
| `spring_t2m_mean` | °C | Mean spring (Apr-May) air temperature | ERA5-Land aggregated to NUTS3 polygons |
| `spring_t2m_max` | °C | Maximum spring air temperature | ERA5-Land aggregated to NUTS3 polygons |
| `spring_precip_sum` | mm | Total spring precipitation | ERA5-Land aggregated to NUTS3 polygons |
| `spring_rh_mean` | % | Mean spring relative humidity | ERA5-Land aggregated to NUTS3 polygons |
| `spring_wind_mean` | m s⁻¹ | Mean spring wind speed | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_t2m_mean` | °C | Mean summer (Jun-Sep) air temperature | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_t2m_max` | °C | Maximum summer air temperature | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_precip_sum` | mm | Total summer precipitation | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_rh_mean` | % | Mean summer relative humidity | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_wind_mean` | m s⁻¹ | Mean summer wind speed | ERA5-Land aggregated to NUTS3 polygons |
| `spring_ndvi_mean` | index | Mean spring normalised difference vegetation index | ERA5-Land aggregated to NUTS3 polygons |
| `jjas_ndvi_mean` | index | Mean summer normalised difference vegetation index | ERA5-Land aggregated to NUTS3 polygons |
| `affected` | 0 or 1 | Any human case reported, 1 yes | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `affected_final` | 0 or 1 | Final affected flag from the source | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `cases_total` | cases | Total reported human cases | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `cases_confirmed` | cases | Reported confirmed human cases | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `first_reported` | ISO week | Week the first case was reported, where published | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `label_source` | text | Case source product | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `label_status` | text | Whether the region sits inside the source's coverage | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `label_complete` | 0 or 1 | Coverage completeness flag | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `count_status` | text | Count state: not_covered, observed_zero, total_and_confirmed, total_only, no_counts or incomplete_season | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |
| `zero_basis` | text | How the outcome was read: published, inferred or none | ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly report... |

Two further variables are built in the model code, not in the panel:

| Variable | Unit | Description |
|---|---|---|
| `log_pop_c` | log ratio | log population, centred |
| `y` | cases | reported case count |

## Appendix B. Symbols, acronyms and metrics

### B.1 Symbols used in the equations

| Symbol | Meaning | Unit |
|---|---|---|
| $y_{ij}$ | Reported case count for region i in season j | cases |
| $\hat{y}_{ij}$ | A model's predicted count for the same region-season | cases |
| $\mathbf{x}_{ij}$ | Vector of presence features for region i in season j | - |
| $\mathbf{z}_{ij}$ | Vector of count features for region i in season j | - |
| $\pi_{ij}$ | Probability that the count is positive | 0 to 1 |
| $\mu_{ij}$ | Mean of the untruncated negative binomial, fitted on the positive rows | cases |
| $\alpha$ | Negative binomial dispersion in $\mathrm{Var} = \mu + \alpha\mu^2$; larger means more overdispersed | positive scalar |
| $\Gamma(\cdot)$ | Gamma function | - |
| $k$ | A possible positive count | 1, 2, ... |
| $\beta_0$ | Presence-part intercept | log-odds |
| $\beta_m$ | Coefficient on the m-th presence feature | log-odds |
| $\beta'_0$ | Count-part intercept | log cases |
| $\beta'_m$ | Coefficient on the m-th count feature | log cases |
| $\delta_c$ | Country intercept in the presence part | log-odds |
| $\delta'_c$ | Country intercept in the count part | log cases |
| $\gamma$ | Population elasticity in the presence part | log-odds per log population |
| $\mathbb{1}\{\cdot\}$ | Indicator function, 1 when the condition holds | 0 or 1 |
| $\tau$ | Presence cut-off for F1, set to the training prevalence | 0 to 1 |
| $P_i$ | Population of region i | people |
| $\bar{P}$ | Geometric mean training population | people |
| $n$ | Number of scored rows | count |
| $J$ | Set of scored seasons | - |
| $n_j$ | Regions scored in season j | count |
| $T_j$ | Top-ranked fifth of regions in season j | - |
| $C_{20}$ | Capture at 20% | share |
| $D$ | Mean Poisson deviance | deviance |
| $B$ | Brier score | squared probability |
| $p_{ij}$ | Predicted probability of a positive count | 0 to 1 |
| $\lceil \cdot \rceil$ | Ceiling: round up to the next integer | - |

### B.2 Acronyms

| Acronym | Expansion |
|---|---|
| AUC | Area under the receiver operating characteristic curve |
| CI | Confidence interval |
| CORINE | Coordination of Information on the Environment land cover |
| ECDC | European Centre for Disease Prevention and Control |
| EFSA | European Food Safety Authority |
| ERA5-Land | ECMWF reanalysis of land-surface variables |
| GAUL | Global Administrative Unit Layers |
| GISCO | Geographic Information System of the Commission |
| GLM | Generalised linear model |
| JRC | Joint Research Centre |
| MAE | Mean absolute error |
| NDVI | Normalised Difference Vegetation Index |
| NUTS | Nomenclature of Territorial Units for Statistics |
| SRTM | Shuttle Radar Topography Mission |
| USUV | Usutu virus |
| WNV | West Nile virus |
| XGBoost | Extreme gradient boosting |

### B.3 Metrics and their ideal direction

| Metric | Symbol and equation | Ideal direction |
|---|---|---|
| Poisson deviance | $D$, equation 7 | lower |
| log1p mean absolute error (log1p MAE) | $\mathrm{MAE}_{\log}$, equation 8 | lower |
| Count mean absolute error (count MAE) | $\mathrm{MAE}$, equation 9 | lower |
| Capture at 20% | $C_{20}$, equation 10 | higher |
| AUC | no closed form; rank-based | higher |
| Brier score | $B$, equation 11 | lower |
| F1 | $F_1$, equation 12 | higher |
| Calibration slope | $b$ in $y = a + b\hat{y}$, fitted on country-season means | 1.0 |

## Appendix C. Reconciliation by country

**Table C1. Reconciliation of the panel, by country.** One row per country in the
model frame. `Counted` is a region-season with a published total for the whole
season, `Partial` one with a published count for a season still being reported,
`Zero` a reported zero, `Unknown` a season the country was flagged without a count,
and `Absent` a region-season the source does not cover.

| Country | Regions | Region-seasons | Counted | Partial | Zero | Unknown | Absent |
|---|---:|---:|---:|---:|---:|---:|---:|
| AL | 12 | 132 | 3 | 2 | 19 | 0 | 108 |
| AT | 35 | 385 | 17 | 3 | 255 | 5 | 105 |
| BG | 28 | 308 | 14 | 2 | 205 | 3 | 84 |
| CY | 1 | 11 | 3 | 1 | 0 | 1 | 6 |
| CZ | 14 | 154 | 1 | 0 | 26 | 1 | 126 |
| DE | 401 | 4411 | 34 | 3 | 3152 | 19 | 1203 |
| EL | 52 | 572 | 124 | 25 | 341 | 30 | 52 |
| ES | 59 | 649 | 20 | 7 | 436 | 9 | 177 |
| FR | 101 | 1111 | 28 | 26 | 446 | 6 | 605 |
| HR | 21 | 231 | 11 | 5 | 82 | 7 | 126 |
| HU | 20 | 220 | 82 | 4 | 119 | 15 | 0 |
| IT | 107 | 1177 | 264 | 67 | 808 | 38 | 0 |
| MK | 8 | 88 | 6 | 5 | 35 | 2 | 40 |
| NL | 40 | 440 | 2 | 5 | 73 | 0 | 360 |
| RO | 42 | 462 | 161 | 24 | 248 | 29 | 0 |
| RS | 25 | 275 | 13 | 10 | 27 | 0 | 225 |
| SI | 12 | 132 | 3 | 0 | 18 | 3 | 108 |
| SK | 8 | 88 | 2 | 0 | 19 | 3 | 64 |
| TR | 81 | 891 | 13 | 0 | 460 | 13 | 405 |
| **All 19** | **1067** | **11737** | **801** | **189** | **6769** | **184** | **3794** |

Countries outside the model frame are absent here because they do not report at
NUTS3 in both periods; their rows stay in the panel and are described in section 3.1.
