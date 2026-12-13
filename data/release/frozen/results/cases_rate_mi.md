<!-- prose-ok: method note -->
# Cases per 100,000 — mutual-information check

Source: `cases_total_filled.csv`. Target is cases per 100,000 people. Binned MI in nats, with 499 target permutations; q is Benjamini–Hochberg across features. `mi_z` is the observed MI above the permutation null in standard deviations.

<!-- prose-ok: nonlinear check -->
Use this as a secondary nonlinear check.

| Feature | MI all | MI/H all | z all | q all | MI positive | MI/H positive | z positive | q positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `jjas_t2m_mean` | 0.071 | 0.105 | +73.4 | 0.0022 | 0.133 | 0.064 | +16.6 | 0.004 |
| `jjas_t2m_max` | 0.065 | 0.097 | +69.4 | 0.0022 | 0.119 | 0.057 | +12.8 | 0.004 |
| `spring_t2m_mean` | 0.057 | 0.086 | +57.0 | 0.0022 | 0.088 | 0.042 | +8.6 | 0.004 |
| `spring_t2m_max` | 0.054 | 0.080 | +50.9 | 0.0022 | 0.088 | 0.042 | +9.1 | 0.004 |
| `lc_rice_fraction` | 0.042 | 0.063 | +41.1 | 0.0022 | 0.026 | 0.012 | +5.2 | 0.004 |
| `elevation_min_m` | 0.041 | 0.061 | +40.8 | 0.0022 | 0.084 | 0.040 | +8.2 | 0.004 |
| `summer_water_km2` | 0.032 | 0.048 | +30.8 | 0.0022 | 0.038 | 0.018 | +1.3 | 0.12 |
| `lc_irrigated_fraction` | 0.029 | 0.043 | +55.0 | 0.0022 | 0.088 | 0.042 | +14.9 | 0.004 |
| `lc_water_fraction` | 0.027 | 0.041 | +26.6 | 0.0022 | 0.040 | 0.019 | +1.5 | 0.097 |
| `elevation_mean_m` | 0.025 | 0.038 | +23.0 | 0.0022 | 0.071 | 0.034 | +6.0 | 0.004 |
| `lc_wetland_fraction` | 0.023 | 0.035 | +29.5 | 0.0022 | 0.032 | 0.015 | +0.8 | 0.24 |
| `spring_wind_mean` | 0.023 | 0.034 | +20.2 | 0.0022 | 0.072 | 0.035 | +6.4 | 0.004 |

<!-- prose-ok: interpretation -->
High MI with low Spearman would flag a non-monotonic shape. High MI in both samples is the stronger result; a large drop in the positive-only column means the signal is mostly zero versus nonzero.
