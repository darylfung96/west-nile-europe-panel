"""Readable labels for the feature names a figure might print.

A figure axis is read, not parsed. `jjas_t2m_mean` is an identifier that belongs
in a data file and in the appendix codebook; on an axis it should say
"Summer temperature". This module is the single place that translation happens,
so a new figure cannot invent its own wording and drift from the others.

Two lengths are provided:
  * `short(name)` for an axis, where the space is a few characters;
  * `long(name)` for a legend or a table header, where a fuller phrase fits.

The codebook descriptions in `panel_schema.json` are full sentences, which is
right for Appendix A and far too long for a tick label, so they are not used
here. `tests/test_figure_labels.py` checks that every plottable name is covered.
"""

from __future__ import annotations

# Seasonal prefixes and climate variables. Composed rather than listed, because
# the product is small and a table of 36 rows would hide the pattern.
SEASON = {
    "spring": "Spring",
    "jjas": "Summer",
    "summer": "Summer",
    "autumn": "Autumn",
    "winter": "Winter",
    "annual": "Annual",
}

VARIABLE = {
    "t2m_mean": "temperature",
    "t2m_max": "maximum temperature",
    "t2m_min": "minimum temperature",
    "precip_sum": "precipitation",
    "rh_mean": "humidity",
    "wind_mean": "wind speed",
    "ndvi_mean": "vegetation greenness",
    "ndvi_max": "peak greenness",
}

# Land cover, water and terrain: one phrase each, because the season prefix does
# not apply and a composed label would read awkwardly.
LC = {
    "lc_water_fraction": "Water cover",
    "lc_wetland_fraction": "Wetland cover",
    "lc_agriculture_fraction": "Agriculture cover",
    "lc_urban_fraction": "Urban cover",
    "lc_forest_fraction": "Forest cover",
    "lc_rice_fraction": "Rice fields",
    "lc_irrigated_fraction": "Irrigated land",
    "lc_shrub_fraction": "Shrub cover",
    "lc_bare_fraction": "Bare ground",
}

WATER = {
    "gsw_occurrence": "Water present in most months",
    "gsw_recurrence": "Water returns in most years",
    "gsw_seasonality": "Seasonal water",
    "summer_water_km2": "Summer water area",
    "summer_water_std": "Summer water variation",
    "summer_wet_fraction": "Wet in summer",
    "summer_wet_months": "Wet months in summer",
    "water_km2": "Water area",
    "water_std": "Water variation",
    "wet_fraction": "Wet area",
    "wet_months": "Wet months",
}

OTHER = {
    "elevation_min_m": "Lowest elevation, m",
    "elevation_max_m": "Highest elevation, m",
    "elevation_mean_m": "Mean elevation, m",
    "population_density": "Population density",
    "population": "Population",
    "elderly_fraction": "Residents aged 65 and over",
    "cases_lag1": "Previous season's cases",
    "log_pop_c": "Population, centred log",
    "log_pop_size": "Population, log",
    "cases_total": "Reported cases",
    "cases_confirmed": "Confirmed cases",
    "area_km2": "Area, km\u00b2",
    "alpha": "Dispersion",
    "const": "Intercept",
    "population_year": "Year of the population figure",
    "first_reported": "First season reported",
}

# Group names used by the block-level importance plot.
BLOCK = {
    "block:temperature": "Temperature",
    "block:water": "Water",
    "block:land": "Land cover",
    "block:demographic": "Population",
    "block:lag": "Previous season",
}

# A few labels read better with the season folded in than composed word by word.
OVERRIDE = {
    "spring_t2m_mean": "Spring temperature",
    "spring_t2m_max": "Spring maximum temperature",
    "spring_precip_sum": "Spring precipitation",
    "spring_rh_mean": "Spring humidity",
    "spring_wind_mean": "Spring wind speed",
    "spring_ndvi_mean": "Spring greenness",
    "jjas_t2m_mean": "Summer temperature",
    "jjas_t2m_max": "Summer maximum temperature",
    "jjas_precip_sum": "Summer precipitation",
    "jjas_rh_mean": "Summer humidity",
    "jjas_wind_mean": "Summer wind speed",
    "jjas_ndvi_mean": "Summer greenness",
    "summer_water_km2": "Summer water area",
    "summer_water_std": "Summer water variation",
    "summer_wet_fraction": "Wet in summer",
    "summer_wet_months": "Wet months in summer",
}


def short(name: str) -> str:
    """A label short enough for an axis tick."""
    token = str(name).strip()
    if token in OVERRIDE:
        return OVERRIDE[token]
    if token in LC:
        return LC[token]
    if token in WATER:
        return WATER[token]
    if token in OTHER:
        return OTHER[token]
    if token in BLOCK:
        return BLOCK[token]
    # Compose a seasonal variable: jjas_t2m_mean -> Summer temperature.
    season, _, rest = token.partition("_")
    if season in SEASON and rest in VARIABLE:
        return f"{SEASON[season]} {VARIABLE[rest]}"
    # Anything unmapped keeps its underscores replaced, so an unknown name is
    # still readable rather than silently dropped.
    return token.replace("_", " ").replace("block:", "").strip().capitalize()


def long(name: str) -> str:
    """A fuller phrase, for a legend or a caption."""
    token = str(name).strip()
    if token in BLOCK:
        return BLOCK[token]
    label = short(token)
    if token == "population_density":
        return "Population density, persons per square kilometre"
    if token == "elderly_fraction":
        return "Share of residents aged 65 and over"
    if token == "cases_lag1":
        return "Case count in the previous season"
    return label


def labels(names) -> list[str]:
    """`short` applied to a sequence, for `set_yticks`."""
    return [short(name) for name in names]
