# Frozen metrics changelog

Newest first. Each entry records a deliberate model change and what it moved.
Written by `scripts/freeze_metrics.py`.

## 2026-11-20 14:21 — Add F1 at the training base rate and the majority-class accuracy floor, so the paper answers the accuracy question directly instead of only through threshold-free rules

- rows: 265 -> 284 (+19, -0)
- values changed: 0
- digest: c4832e591edbaf21 -> e0f00b51aee2584a
- data_hash: 389d1eee90dbeaa4
- code_hash: 66866fff0c70c365

## 2026-11-20 11:00 — Refit after review round: dropped jjas_t2m_mean from Part B (r=0.861 with spring, above the 0.85 screen) and added presence metrics for all six models. Part B goes 8 -> 7 features, alpha 0.8198 -> 0.838.

- rows: 235 -> 265 (+30, -0)
- values changed: 74
- digest: d7bfef75d4c6c662 -> a6cd83081a5c9eed
- data_hash: 389d1eee90dbeaa4
- code_hash: c49047f03aa392bb

| Model | Metric | View | Was | Now |
|---|---|---|---:|---:|
| F | DE_deviance_share | all | 0.027432 | 0.028008 |
| F | calibration_slope | all | 1.153019 | 1.129063 |
| F | capture_20pct | IT_EL | 0.639165 | 0.640159 |
| F | capture_20pct | IT_EL | 0.621730 | 0.601610 |
| F | capture_20pct | IT_EL | 0.630448 | 0.620884 |
| F | capture_20pct | all | 0.957038 | 0.963437 |
| F | capture_20pct | all | 0.923780 | 0.920732 |
| F | capture_20pct | all | 0.940409 | 0.942084 |
| F | capture_20pct | no_DE | 0.759740 | 0.756957 |
| F | capture_20pct | no_DE | 0.655385 | 0.616923 |
| F | capture_20pct | no_DE | 0.707562 | 0.686940 |
| F | count_mae | IT_EL | 6.280911 | 6.575533 |
| F | count_mae | IT_EL | 2.741660 | 2.938999 |
| F | count_mae | IT_EL | 4.511285 | 4.757266 |
| F | count_mae | all | 1.591181 | 1.668807 |
| F | count_mae | all | 0.965888 | 1.011263 |
| F | count_mae | all | 1.286279 | 1.348179 |
| F | count_mae | no_DE | 3.498119 | 3.678634 |
| F | count_mae | no_DE | 2.275645 | 2.389439 |
| F | count_mae | no_DE | 2.921896 | 3.070961 |
| F | log1p_mae | IT_EL | 0.813768 | 0.845855 |
| F | log1p_mae | IT_EL | 0.587280 | 0.621965 |
| F | log1p_mae | IT_EL | 0.700524 | 0.733910 |
| F | log1p_mae | all | 0.261380 | 0.270118 |
| F | log1p_mae | all | 0.219975 | 0.226046 |
| F | log1p_mae | all | 0.241190 | 0.248628 |
| F | log1p_mae | no_DE | 0.538322 | 0.563839 |
| F | log1p_mae | no_DE | 0.498071 | 0.516865 |
| F | log1p_mae | no_DE | 0.519349 | 0.541697 |
| F | poisson_deviance | IT_EL | 20.149264 | 20.112779 |
| F | poisson_deviance | IT_EL | 6.000363 | 6.218471 |
| F | poisson_deviance | IT_EL | 13.074814 | 13.165625 |
| F | poisson_deviance | all | 4.885494 | 4.905144 |
| F | poisson_deviance | all | 2.199360 | 2.184446 |
| F | poisson_deviance | all | 3.575695 | 3.578491 |
| F | poisson_deviance | no_DE | 10.668809 | 10.699233 |
| F | poisson_deviance | no_DE | 5.096635 | 5.065743 |
| F | poisson_deviance | no_DE | 8.042318 | 8.043840 |
| climate | calibration_slope | all | 1.019183 | 0.938829 |
| climate | capture_20pct | IT_EL | 0.518887 | 0.515905 |
| … | 34 further rows | | | |

