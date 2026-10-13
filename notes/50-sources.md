# 50 — Source catalogue

One line per source. Deeper reviews live with the papers
([nowcasting review](../papers/paper-3-nowcasting/LITERATURE-REVIEW.md)); data
access details live in [21-ecdc-access](21-ecdc-access.md) and
[22-environment-sources](22-environment-sources.md).

## Data

| Source | One line |
|---|---|
| ECDC Atlas REST API | Open NUTS3 × week CSV, human cases + bird/equid counts, 2015–2020 |
| ECDC weekly app (`wnv-weekly`) | 2021–2026 seasonal cumulative counts per region; parsed by our code |
| ECDC weekly snapshot datasets | ECDC's own per-week archived datasets, 2015–2020 — official revision history |
| Farooq & Semenza panel | NUTS3 × year, 2007–2024, 1,084 regions, climate covariates, ECDC-verified |
| Fania et al. 2025, *Scientific Data* | Italy SIR dataset, NUTS-3, 2012–2024 — the data-descriptor precedent |
| JRC Global Surface Water v1.4 | Monthly water 1984–2021; seasonality and summer occurrence |
| Copernicus HRL Water & Wetness | Permanent/temporary water and wetness, 2015/2018/2021 |
| ERA5-Land (Copernicus CDS) | Hourly climate reanalysis, ~9 km, 1940–present |

## Methods and precedents

| Source | One line |
|---|---|
| DeFelice et al. 2019, *JAMA Netw Open* | Reporting delays modelled for WNV in New York State — US precedent for Paper 3 |
| Yi, Cohnstaedt & Scoglio 2024, *R Soc Open Sci* | Real-time WNV estimation system, Colorado — US precedent |
| NobBS (McGough et al. 2020, *PLoS Comput Biol*) | The foundational Bayesian nowcasting method |
| epinowcast | Modular Bayesian nowcasting framework; the comparability backbone |
| *Biometrics* 2026 | Time-varying delay functions — closest published match to changing reporting |
| `baselinenowcast` preprint 2026 | Standardised baselines for delay handling |
| NowcastPNN, *Epidemics* 2026 | Attention-based probabilistic deep learning for dengue nowcasting |
| *AJTMH* 2026 | Dengue reporting delays across 46 countries in the Americas |
| Sambado et al. 2026 (preprint) | Water availability and WNV in California; irrigation decouples local water from rainfall |
| *iScience* 2026 | Spatial role of land cover on WNV in Europe — closest European competitor on land-cover features |

## Competitor watch

| Source | One line |
|---|---|
| EYWA / NOA Greece (e.g. Sainidis et al. 2026, *GeoHealth*) | Greece-scoped explainable risk modelling — nearest group in this space |
| Farooq & Semenza "v2-revision" | Updated panel/analysis in the pipeline; raises urgency on Paper 2 |

## Programme documents (not sources, but the reading order)

[`../MASTER-PLAN.md`](../MASTER-PLAN.md) → [30-papers](30-papers.md) →
[`../papers/paper-1-data-panel/SCOPE.md`](../papers/paper-1-data-panel/SCOPE.md).
