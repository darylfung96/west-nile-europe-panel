<!-- prose-ok: method note -->
# Total cases — mutual-information check

Source: `cases_total_filled.csv`. Binned MI in nats, with 499 target permutations; q is Benjamini–Hochberg across features. `mi_z` is the observed MI above the permutation null in standard deviations.

<!-- prose-ok: nonlinear check -->
Use this as a secondary nonlinear check.

| Feature | MI all | MI/H all | z all | q all | MI positive | MI/H positive | z positive | q positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `jjas_t2m_mean` | 0.062 | 0.103 | +67.7 | 0.0021 | 0.079 | 0.057 | +12.4 | 0.005 |
| `jjas_t2m_max` | 0.060 | 0.098 | +67.6 | 0.0021 | 0.070 | 0.051 | +11.0 | 0.005 |
| `spring_t2m_mean` | 0.057 | 0.094 | +64.7 | 0.0021 | 0.082 | 0.060 | +14.0 | 0.005 |
| `spring_t2m_max` | 0.055 | 0.091 | +62.5 | 0.0021 | 0.074 | 0.054 | +12.1 | 0.005 |
| `lc_rice_fraction` | 0.043 | 0.071 | +47.3 | 0.0021 | 0.024 | 0.017 | +7.5 | 0.005 |
| `elevation_min_m` | 0.036 | 0.060 | +40.6 | 0.0021 | 0.056 | 0.041 | +8.2 | 0.005 |
| `summer_water_km2` | 0.032 | 0.053 | +33.7 | 0.0021 | 0.030 | 0.022 | +2.6 | 0.022 |
| `lc_water_fraction` | 0.027 | 0.045 | +28.8 | 0.0021 | 0.025 | 0.018 | +1.4 | 0.13 |
| `lc_wetland_fraction` | 0.024 | 0.040 | +32.8 | 0.0021 | 0.028 | 0.021 | +2.9 | 0.02 |
| `lc_irrigated_fraction` | 0.024 | 0.040 | +53.5 | 0.0021 | 0.053 | 0.039 | +12.1 | 0.005 |
| `elevation_mean_m` | 0.021 | 0.035 | +19.9 | 0.0021 | 0.031 | 0.023 | +2.8 | 0.013 |
| `jjas_wind_mean` | 0.020 | 0.033 | +17.6 | 0.0021 | 0.026 | 0.019 | +1.7 | 0.077 |

<!-- prose-ok: interpretation -->
High MI with low Spearman would flag a non-monotonic shape. High MI in both samples is the stronger result; a large drop in the positive-only column means the signal is mostly zero versus nonzero.
