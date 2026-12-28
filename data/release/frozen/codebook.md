# Codebook - West Nile virus Europe panel, 2016-2026

16,654 rows, 50 columns, one row per region per season.

The schema file `panel_schema.json` repeats this information as 50 machine-readable entries.

| Column | Type | Non-null | Unit | Description |
|---|---|---:|---|---|
| `code` | str | 16,654 | code | NUTS3 2021 code; every panel unit is a NUTS3 region |
| `name` | str | 16,654 | text | Region name |
| `country` | str | 16,654 | code | ISO 3166-1 alpha-2 country code |
| `country_name` | str | 16,654 | text | Country name |
| `season` | int64 | 16,654 | year | Season year, 2016-2026 |
| `longitude` | float64 | 16,654 | degrees | Longitude of the representative point, WGS84 |
| `latitude` | float64 | 16,654 | degrees | Latitude of the representative point, WGS84 |
| `area_km2` | float64 | 16,654 | km2 | Region area |
| `population` | float64 | 15,150 | persons | Resident population |
| `population_density` | float64 | 15,150 | persons per km2 | Residents per square kilometre |
| `elderly_fraction` | float64 | 15,124 | share | Share of residents aged 65 and over |
| `population_year` | float64 | 15,150 | year | Year the population value refers to |
| `gsw_occurrence` | float64 | 16,643 | percent | Long-term mean percentage of months with surface water, 1984-2021 |
| `gsw_seasonality` | float64 | 16,621 | months | Long-term mean number of months per year with surface water, 1984-2021 |
| `gsw_recurrence` | float64 | 16,643 | percent | Long-term mean percentage of years in which surface water returned, 1984-2021 |
| `summer_wet_fraction` | float64 | 16,654 | proportion | Mean monthly surface-water presence in July-September, 2015-2021 |
| `summer_wet_months` | float64 | 16,654 | months | Mean number of water-present months in July-September across 2015-2021 (maximum 21) |
| `summer_water_std` | float64 | 16,654 | proportion | Interannual standard deviation of July-September surface-water presence, 2015-2021 |
| `summer_water_km2` | float64 | 16,654 | km2 | Mean summer surface-water area (summer wet fraction multiplied by region area) |
| `lc_agriculture_fraction` | float64 | 16,654 | share | Share of the region under agriculture |
| `lc_irrigated_fraction` | float64 | 16,654 | share | Share of the region under irrigation |
| `lc_rice_fraction` | float64 | 16,654 | share | Share of the region under rice |
| `lc_wetland_fraction` | float64 | 16,654 | share | Share of the region under inland wetland |
| `lc_water_fraction` | float64 | 16,654 | share | Share of the region under water bodies |
| `lc_urban_fraction` | float64 | 16,654 | share | Share of the region under urban fabric |
| `lc_forest_fraction` | float64 | 16,654 | share | Share of the region under forest |
| `elevation_mean_m` | float64 | 16,335 | m | Mean elevation |
| `elevation_min_m` | float64 | 16,335 | m | Minimum elevation |
| `spring_t2m_mean` | float64 | 16,643 | degC | Mean spring (Apr-May) air temperature |
| `spring_t2m_max` | float64 | 16,643 | degC | Maximum spring air temperature |
| `spring_precip_sum` | float64 | 16,643 | mm | Total spring precipitation |
| `spring_rh_mean` | float64 | 16,643 | percent | Mean spring relative humidity |
| `spring_wind_mean` | float64 | 16,643 | m s-1 | Mean spring wind speed |
| `jjas_t2m_mean` | float64 | 16,643 | degC | Mean summer (Jun-Sep) air temperature |
| `jjas_t2m_max` | float64 | 16,643 | degC | Maximum summer air temperature |
| `jjas_precip_sum` | float64 | 16,643 | mm | Total summer precipitation |
| `jjas_rh_mean` | float64 | 16,643 | percent | Mean summer relative humidity |
| `jjas_wind_mean` | float64 | 16,643 | m s-1 | Mean summer wind speed |
| `spring_ndvi_mean` | float64 | 16,654 | index | Mean spring (Apr-May) NDVI, MODIS MOD13Q1 Collection 6.1 |
| `jjas_ndvi_mean` | float64 | 16,654 | index | Mean summer (Jun-Sep) NDVI, MODIS MOD13Q1 Collection 6.1 |
| `affected` | float64 | 7,987 | 0/1 | Any human case reported, 1 yes |
| `affected_final` | float64 | 7,987 | 0/1 | Final affected flag from the source |
| `cases_total` | float64 | 996 | cases | Total reported human cases |
| `cases_confirmed` | float64 | 916 | cases | Reported confirmed human cases |
| `first_reported` | str | 1,180 | ISO week | Week the first case was reported, where published |
| `label_source` | str | 16,654 | text | Case source product |
| `label_status` | str | 16,654 | text | Whether the region sits inside the source's coverage |
| `label_complete` | int64 | 16,654 | 0/1 | Coverage completeness flag |
| `count_status` | str | 16,654 | text | Count state: not_covered, observed_zero, total_and_confirmed, total_only, no_counts or incomplete_season |
| `zero_basis` | str | 16,654 | text | How the outcome was read: published, inferred or none |

## Sources

- cases: ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly reports (2024-2026)
- population: Eurostat, joined through GISCO boundaries
- water: JRC Global Surface Water v1.4 (long-term 1984-2021 bands; July-September 2015-2021 monthly history), CORINE
- land: CORINE Land Cover 2018
- terrain: SRTM 30 m, averaged to the NUTS3 polygon
- climate: ERA5-Land aggregated to NUTS3 polygons
- vegetation: MODIS MOD13Q1 Collection 6.1 (250 m, 16-day composites; Google Earth Engine)
