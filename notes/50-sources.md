# 50 — Source catalogue

One line per source. Deeper reviews live with the papers
([nowcasting review](../papers/paper-3-nowcasting/LITERATURE-REVIEW.md)); data
access details live in [21-ecdc-access](21-ecdc-access.md) and
[22-environment-sources](22-environment-sources.md).

## Data

Data sources have canonical homes — do not duplicate them here:
ECDC access [21-ecdc-access](21-ecdc-access.md) · environment (climate, water,
land, population) [22-environment-sources](22-environment-sources.md) ·
published panels, animals, vectors [23-other-datasets](23-other-datasets.md).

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
| Farooq & Semenza "v2-revision" (2026) | Released and retrieved 2026-10-13 (MIT): 323 first invasions in 1,084 NUTS3 regions, under review at *The Lancet Regional Health – Europe* — the direct competitor, and the reason Paper 2 must move |

## Programme documents (not sources, but the reading order)

[`../MASTER-PLAN.md`](../MASTER-PLAN.md) → [30-papers](30-papers.md) →
[`../papers/paper-1-data-panel/SCOPE.md`](../papers/paper-1-data-panel/SCOPE.md).
