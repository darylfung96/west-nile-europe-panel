<!-- prose-ok: method note -->
# Total cases — Spearman screen

Source: `cases_total_filled.csv`. Rows: **6,001**; positive: **801**; true zeros: **5,200**.

<!-- prose-ok: caveat -->
Spearman rho and a two-sided p-value for each feature. q is Benjamini–Hochberg. The positive-only column repeats the screen on the 801 affected rows. Within-country is the median of country-level rho values.

| Feature | rho | p | q | rho positive-only | p positive-only | q positive-only | Within-country median | Countries |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lc_rice_fraction` | +0.303 | 1.4e-127 | 4.3e-126 | +0.255 | 2.2e-13 | 1.1e-12 | +0.174 | 9 |
| `jjas_t2m_mean` | +0.298 | 6.1e-123 | 9.1e-122 | +0.296 | 1.1e-17 | 1.1e-16 | +0.236 | 18 |
| `spring_t2m_mean` | +0.293 | 2.6e-119 | 2.6e-118 | +0.351 | 1.4e-24 | 4.1e-23 | +0.232 | 18 |
| `spring_t2m_max` | +0.291 | 1.5e-117 | 1.1e-116 | +0.326 | 2.4e-21 | 3.6e-20 | +0.243 | 18 |
| `jjas_t2m_max` | +0.290 | 5.8e-117 | 3.5e-116 | +0.272 | 5.2e-15 | 3.9e-14 | +0.250 | 18 |
| `summer_water_km2` | +0.213 | 2.1e-62 | 1e-61 | -0.006 | 0.86 | 0.86 | +0.123 | 18 |
| `lc_irrigated_fraction` | +0.206 | 9.4e-59 | 4e-58 | +0.270 | 7.3e-15 | 4.4e-14 | +0.124 | 11 |
| `lc_wetland_fraction` | +0.201 | 6.4e-56 | 2.4e-55 | +0.058 | 0.099 | 0.14 | +0.104 | 18 |
| `lc_water_fraction` | +0.181 | 1.6e-45 | 5.3e-45 | +0.034 | 0.33 | 0.37 | +0.199 | 18 |
| `elevation_min_m` | -0.176 | 5.2e-43 | 1.6e-42 | -0.232 | 3e-11 | 1.3e-10 | -0.167 | 18 |
| `spring_wind_mean` | -0.167 | 6.5e-39 | 1.8e-38 | -0.189 | 6.9e-08 | 2.1e-07 | +0.077 | 18 |
| `jjas_wind_mean` | -0.155 | 9.2e-34 | 2.3e-33 | -0.173 | 7.8e-07 | 2.1e-06 | +0.075 | 18 |
| `jjas_rh_mean` | -0.153 | 1.1e-32 | 2.5e-32 | -0.032 | 0.37 | 0.4 | -0.167 | 18 |
| `lc_agriculture_fraction` | +0.129 | 1.1e-23 | 2.4e-23 | +0.139 | 8.3e-05 | 0.00019 | +0.214 | 18 |
| `lc_forest_fraction` | -0.128 | 2.5e-23 | 5e-23 | -0.217 | 5.3e-10 | 2e-09 | -0.236 | 18 |

<!-- prose-ok: interpretation -->
All-row rho is dominated by the 5,200 zeros: it ranks occurrence, not severity. The positive-only column ranks severity among affected areas. A feature that leads both columns is the stronger candidate for a multivariable model.
