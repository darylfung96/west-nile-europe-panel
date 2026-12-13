<!-- prose-ok: screening caveat -->
# Europe feature screening — first pass

<!-- prose-ok: correlation caveat -->
Descriptive Spearman correlations on the observed NUTS3 panel. Country, season and surveillance coverage differ, and one feature can proxy for several of them; these are screening numbers, not model results.

Observed region-seasons: **6,991**; with a numeric case count: **801**. Seasons 2016–2026; 2024 has no counts and 2026 is incomplete.

## Binary outcome: any human case

| Feature | Spearman | Within-country median | Countries | n |
|---|---:|---:|---:|---:|
| `jjas_t2m_mean` | +0.318 | +0.285 | 17 | 6,991 |
| `jjas_t2m_max` | +0.310 | +0.299 | 17 | 6,991 |
| `spring_t2m_max` | +0.307 | +0.264 | 17 | 6,991 |
| `spring_t2m_mean` | +0.305 | +0.256 | 17 | 6,991 |
| `lc_rice_fraction` | +0.290 | +0.154 | 9 | 6,991 |
| `summer_water_km2` | +0.227 | +0.149 | 17 | 6,991 |
| `lc_wetland_fraction` | +0.213 | +0.121 | 17 | 6,991 |
| `lc_irrigated_fraction` | +0.204 | +0.148 | 10 | 6,991 |
| `lc_water_fraction` | +0.188 | +0.217 | 17 | 6,991 |
| `elevation_min_m` | -0.186 | -0.131 | 17 | 6,991 |
| `jjas_rh_mean` | -0.180 | -0.155 | 17 | 6,991 |
| `spring_wind_mean` | -0.155 | +0.061 | 17 | 6,991 |
| `jjas_wind_mean` | -0.142 | +0.059 | 17 | 6,991 |
| `summer_wet_fraction` | +0.136 | +0.134 | 17 | 6,991 |
| `summer_wet_months` | +0.136 | +0.134 | 17 | 6,991 |

## Count outcome: season cases

| Feature | Spearman | n |
|---|---:|---:|
| `spring_t2m_mean` | +0.351 | 801 |
| `spring_t2m_max` | +0.326 | 801 |
| `jjas_t2m_mean` | +0.296 | 801 |
| `jjas_t2m_max` | +0.272 | 801 |
| `lc_irrigated_fraction` | +0.270 | 801 |
| `lc_rice_fraction` | +0.255 | 801 |
| `elevation_min_m` | -0.232 | 801 |
| `lc_forest_fraction` | -0.217 | 801 |
| `spring_ndvi_mean` | -0.191 | 801 |
| `spring_wind_mean` | -0.189 | 801 |
| `jjas_wind_mean` | -0.173 | 801 |
| `population_density` | +0.150 | 801 |
| `lc_agriculture_fraction` | +0.139 | 801 |
| `elevation_mean_m` | -0.137 | 801 |
| `jjas_precip_sum` | +0.121 | 801 |

## Read this with the panel's limits

- 2016–2020 is Atlas NUTS3 only; 2021–2023 is annual NUTS3 only; 2024–2026 is vintage NUTS3 only.
- 2024 has no counts; 2025 combines confirmed and probable; 2026 is incomplete.
- Full JJAS climate and NDVI are concurrent with the outcome, not forecast-safe.
- Water is a 2015–2021 climatology; land cover is a 2018 snapshot.
- Correlations are pooled across very different surveillance systems.

<!-- prose-ok: next step -->
The next step adds country and season structure to a multivariable model. A forecast-safe pre-season rebuild follows separately.
