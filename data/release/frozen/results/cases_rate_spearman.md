<!-- prose-ok: method note -->
# Cases per 100,000 — Spearman screen

Source: `cases_total_filled.csv`. Rows with population: **5,994**; positive: **801**; zeros: **5,193**. Target is cases per 100,000 people.

<!-- prose-ok: caveat -->
Spearman rho and a two-sided p-value for each feature. q is Benjamini–Hochberg. The positive-only column repeats the screen on the 801 affected rows. Within-country is the median of country-level rho values.

| Feature | rho | p | q | rho positive-only | p positive-only | q positive-only | Within-country median | Countries |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lc_rice_fraction` | +0.299 | 4.6e-124 | 1.4e-122 | +0.176 | 5.1e-07 | 1.3e-06 | +0.190 | 9 |
| `jjas_t2m_mean` | +0.298 | 3.3e-123 | 5e-122 | +0.317 | 3.3e-20 | 3.3e-19 | +0.230 | 18 |
| `spring_t2m_mean` | +0.293 | 9e-119 | 9e-118 | +0.330 | 8e-22 | 2.3e-20 | +0.239 | 18 |
| `jjas_t2m_max` | +0.291 | 4.8e-117 | 3.6e-116 | +0.278 | 1e-15 | 4.5e-15 | +0.244 | 18 |
| `spring_t2m_max` | +0.290 | 8.2e-117 | 4.9e-116 | +0.295 | 1.6e-17 | 9.8e-17 | +0.246 | 18 |
| `summer_water_km2` | +0.212 | 7e-62 | 3.5e-61 | -0.040 | 0.26 | 0.35 | +0.126 | 18 |
| `lc_irrigated_fraction` | +0.207 | 5.9e-59 | 2.5e-58 | +0.300 | 4.5e-18 | 3.4e-17 | +0.154 | 11 |
| `lc_wetland_fraction` | +0.203 | 1.6e-56 | 6e-56 | +0.100 | 0.0045 | 0.0089 | +0.106 | 18 |
| `lc_water_fraction` | +0.180 | 6.2e-45 | 2.1e-44 | -0.012 | 0.73 | 0.76 | +0.200 | 18 |
| `elevation_min_m` | -0.176 | 6.2e-43 | 1.8e-42 | -0.242 | 3.5e-12 | 1.2e-11 | -0.166 | 18 |
| `spring_wind_mean` | -0.168 | 4e-39 | 1.1e-38 | -0.196 | 2.1e-08 | 6.2e-08 | +0.076 | 18 |
| `jjas_wind_mean` | -0.155 | 1.2e-33 | 3e-33 | -0.168 | 1.8e-06 | 4.1e-06 | +0.075 | 18 |
| `jjas_rh_mean` | -0.155 | 2.3e-33 | 5.4e-33 | -0.096 | 0.0063 | 0.012 | -0.173 | 18 |
| `lc_agriculture_fraction` | +0.130 | 3.6e-24 | 7.8e-24 | +0.181 | 2.4e-07 | 6.4e-07 | +0.221 | 18 |
| `summer_wet_fraction` | +0.126 | 1.3e-22 | 2.4e-22 | +0.057 | 0.1 | 0.16 | +0.112 | 18 |

<!-- prose-ok: interpretation -->
All-row rho is dominated by the zeros: it ranks occurrence, not severity. The positive-only column ranks severity among affected areas. A feature that leads both columns is the stronger candidate for a multivariable model. Rates are unstable in small regions, so the within-country median is the fairer check.
