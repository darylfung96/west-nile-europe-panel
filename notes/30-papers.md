# 30 — The three papers

Authoritative plans: [`../MASTER-PLAN.md`](../MASTER-PLAN.md) and each
`papers/*/PLAN.md`. This page is the index and status view.

| | Paper 1 | Paper 2 | Paper 3 |
|---|---|---|---|
| **Question** | Can we build one trustworthy Europe-wide WNV panel? | Can we predict next season's regional risk — and keep it reliable where the model was never trained? | How many cases already exist but are not yet reported? |
| **Target** | *Scientific Data* | *GeoHealth* / *One Health* / *BMC Infectious Diseases* | *Eurosurveillance*; *PLOS Computational Biology* fallback |
| **Plan** | [PLAN](../papers/paper-1-data-panel/PLAN.md) · [SCOPE](../papers/paper-1-data-panel/SCOPE.md) | [PLAN](../papers/paper-2-transferability/PLAN.md) | [PLAN](../papers/paper-3-nowcasting/PLAN.md) |
| **Status** | Scope updated 2026-10-12; extractor + Italy slice next | Real-data run can start immediately on the public panel | Feasibility verified; capture must run weekly |

## Paper 1 — the data panel

One row per NUTS3 × week, 2015–2025 delivered (2011–2015 only where a verified
source exists, gap documented), combining human cases, climate, water/wetland,
land cover and population, with documented missingness. It adds the features
nobody has shipped for Europe: **seasonal surface-water dynamics**
([22-environment-sources](22-environment-sources.md)). No prediction claims.
Data routes: [21-ecdc-access](21-ecdc-access.md), [23-other-datasets](23-other-datasets.md).

## Paper 2 — transferable seasonal forecasting

Provisional title: *Transferable forecasts of West Nile virus risk in Europe.*
Primary outcome: probability of **at least one reported locally acquired human
case** in a region-season. Design and experiments:
[41-methods-transfer](41-methods-transfer.md). The synthetic prototype lives at
[`../papers/paper-2-transferability/sandbox/`](../papers/paper-2-transferability/sandbox/README.md)
and is never quoted as a finding.

## Paper 3 — delay-aware short-term forecasting

Corrects the reporting delay at region level and measures how many days earlier
an alert threshold fires. Methods: [40-methods-nowcasting](40-methods-nowcasting.md).
Follow-on in the programme's agreed order, with **prospective validation in the
2027 season** — the only hard deadline.

## Programme order and the open decision

The programme email (October 2026) calls the transferable-forecasting paper the
**first publication** and the delay-aware work a follow-on; here they are Paper 2
and Paper 3 because Paper 1 is the dataset they consume. Whether the dataset is
published as its own data descriptor is an **open decision** — tracked in
[05-standing-decisions](05-standing-decisions.md) and
[10-active](10-active.md).
