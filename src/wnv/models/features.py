"""The single feature constant for the count model.

Every list the frame builder, the fitter and the reporters use lives here, so
the counts 30 / 24 / 21 / 25 and the 13 static features cannot drift between
files. The plan is `papers/paper-2-transferability/PLAN-COUNT-MODEL.md`.
"""

from __future__ import annotations

TARGET = "cases_total"

# 30 candidates, grouped. Column names, not prose.
TEMPERATURE = [
    "spring_t2m_mean", "spring_t2m_max", "spring_precip_sum", "spring_rh_mean",
    "spring_wind_mean", "spring_ndvi_mean",
    "jjas_t2m_mean", "jjas_t2m_max", "jjas_precip_sum", "jjas_rh_mean",
    "jjas_wind_mean", "jjas_ndvi_mean",
]
WATER = [
    "gsw_occurrence", "gsw_seasonality", "gsw_recurrence",
    "summer_wet_fraction", "summer_wet_months", "summer_water_std",
    "summer_water_km2", "lc_wetland_fraction", "lc_water_fraction",
]
LAND = [
    "lc_agriculture_fraction", "lc_irrigated_fraction", "lc_rice_fraction",
    "lc_urban_fraction", "lc_forest_fraction", "elevation_mean_m", "elevation_min_m",
]
DEMOGRAPHIC = ["population_density", "elderly_fraction"]

CANDIDATES = TEMPERATURE + WATER + LAND + DEMOGRAPHIC

# Dropped by the training-row Pearson cut at |r| >= 0.85 (section 4.6).
CUT = ["spring_t2m_max", "jjas_t2m_max", "jjas_wind_mean",
       "gsw_seasonality", "summer_wet_months", "lc_water_fraction"]

SURVIVORS = [f for f in CANDIDATES if f not in CUT]

# Concurrent summer weather: measured during the case season, so Model F drops it.
SUMMER = ["jjas_t2m_mean", "jjas_precip_sum", "jjas_rh_mean", "jjas_ndvi_mean"]

LAG = ["cases_lag1"]
FLAGS = ["lag_gap", "first_season"]

MODEL_F = [f for f in SURVIVORS if f not in SUMMER] + LAG
MODEL_C = SURVIVORS + LAG

# Part B sees 418 positives, so it fits a fixed reduced set (section 4.2).
# Summer mean temperature is deliberately absent. It correlates with spring
# temperature at 0.861 on the training rows, above the 0.85 screen the presence
# part applies, and the pair is fitted here on the smallest sample in the paper.
# The two cannot be separated at this sample size, so the earlier of the two
# seasons is kept and the concurrent one is dropped.
PART_B = [
    "spring_t2m_mean", "lc_rice_fraction", "lc_irrigated_fraction",
    "lc_forest_fraction", "elevation_min_m", "summer_wet_fraction", "cases_lag1",
]

# 13 of the 24 survivors never vary inside a region.
STATIC = [
    "gsw_occurrence", "gsw_recurrence", "summer_wet_fraction", "summer_water_std",
    "summer_water_km2", "lc_wetland_fraction", "lc_agriculture_fraction",
    "lc_irrigated_fraction", "lc_rice_fraction", "lc_urban_fraction",
    "lc_forest_fraction", "elevation_mean_m", "elevation_min_m",
]

# Anything that encodes the outcome must never reach a fit.
FORBIDDEN = [
    "affected", "affected_final", "cases_total", "cases_confirmed", "first_reported",
    "label_source", "label_status", "label_complete", "count_status",
]

# Country groups: 9 own intercepts, everything else pooled as "other".
COUNTRY_INTERCEPTS = ["DE", "IT", "TR", "EL", "RO", "ES", "AT", "BG", "HU"]
PART_B_INTERCEPTS = ["IT", "RO", "EL", "HU"]
OTHER = "other"

# Headline set: the 8 countries with training support (section 2.1).
HEADLINE_COUNTRIES = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]

TRAIN_SEASONS = list(range(2016, 2022))
TEST_SEASONS = [2022, 2023]
FORECAST_SEASONS = [2024]
DEFERRED_SEASONS = [2025, 2026]


def groups() -> dict[str, list[str]]:
    """Feature blocks, for the block-ablation importance table."""
    return {
        "temperature": [f for f in MODEL_F if f in TEMPERATURE],
        "water": [f for f in MODEL_F if f in WATER],
        "land": [f for f in MODEL_F if f in LAND],
        "demographic": [f for f in MODEL_F if f in DEMOGRAPHIC],
        "lag": [f for f in MODEL_F if f in LAG],
    }


def check_columns(columns: list[str] | set[str]) -> None:
    """Raise if a forbidden column is offered as a feature."""
    bad = sorted(set(columns) & set(FORBIDDEN))
    if bad:
        raise ValueError(f"forbidden column used as a feature: {bad}")
