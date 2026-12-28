"""Write the release artefacts for the Europe panel: Parquet, JSON schema, codebook."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

EU = Path(__file__).resolve().parents[1] / "data/interim/europe"
PANEL = EU / "panel_2016_2026.csv"

GEO = ("NUTS3 2021 code; every panel unit is a NUTS3 region", "code")
SPEC = {
    "code": GEO,
    "name": ("Region name", "text"),
    "country": ("ISO 3166-1 alpha-2 country code", "code"),
    "country_name": ("Country name", "text"),
    "season": ("Season year, 2016-2026", "year"),
    "longitude": ("Longitude of the representative point, WGS84", "degrees"),
    "latitude": ("Latitude of the representative point, WGS84", "degrees"),
    "area_km2": ("Region area", "km2"),
    "population": ("Resident population", "persons"),
    "population_density": ("Residents per square kilometre", "persons per km2"),
    "elderly_fraction": ("Share of residents aged 65 and over", "share"),
    "population_year": ("Year the population value refers to", "year"),
    "gsw_occurrence": ("Long-term mean percentage of months with surface water, 1984-2021", "percent"),
    "gsw_seasonality": ("Long-term mean number of months per year with surface water, 1984-2021", "months"),
    "gsw_recurrence": ("Long-term mean percentage of years in which surface water returned, 1984-2021", "percent"),
    "summer_wet_fraction": ("Mean monthly surface-water presence in July-September, 2015-2021", "proportion"),
    "summer_wet_months": ("Mean number of water-present months in July-September across 2015-2021 (maximum 21)", "months"),
    "summer_water_std": ("Interannual standard deviation of July-September surface-water presence, 2015-2021", "proportion"),
    "summer_water_km2": ("Mean summer surface-water area (summer wet fraction multiplied by region area)", "km2"),
    "lc_agriculture_fraction": ("Share of the region under agriculture", "share"),
    "lc_irrigated_fraction": ("Share of the region under irrigation", "share"),
    "lc_rice_fraction": ("Share of the region under rice", "share"),
    "lc_wetland_fraction": ("Share of the region under inland wetland", "share"),
    "lc_water_fraction": ("Share of the region under water bodies", "share"),
    "lc_urban_fraction": ("Share of the region under urban fabric", "share"),
    "lc_forest_fraction": ("Share of the region under forest", "share"),
    "elevation_mean_m": ("Mean elevation", "m"),
    "elevation_min_m": ("Minimum elevation", "m"),
    "spring_t2m_mean": ("Mean spring (Apr-May) air temperature", "degC"),
    "spring_t2m_max": ("Maximum spring air temperature", "degC"),
    "spring_precip_sum": ("Total spring precipitation", "mm"),
    "spring_rh_mean": ("Mean spring relative humidity", "percent"),
    "spring_wind_mean": ("Mean spring wind speed", "m s-1"),
    "jjas_t2m_mean": ("Mean summer (Jun-Sep) air temperature", "degC"),
    "jjas_t2m_max": ("Maximum summer air temperature", "degC"),
    "jjas_precip_sum": ("Total summer precipitation", "mm"),
    "jjas_rh_mean": ("Mean summer relative humidity", "percent"),
    "jjas_wind_mean": ("Mean summer wind speed", "m s-1"),
    "spring_ndvi_mean": ("Mean spring (Apr-May) NDVI, MODIS MOD13Q1 Collection 6.1", "index"),
    "jjas_ndvi_mean": ("Mean summer (Jun-Sep) NDVI, MODIS MOD13Q1 Collection 6.1", "index"),
    "affected": ("Any human case reported, 1 yes", "0/1"),
    "affected_final": ("Final affected flag from the source", "0/1"),
    "cases_total": ("Total reported human cases", "cases"),
    "cases_confirmed": ("Reported confirmed human cases", "cases"),
    "first_reported": ("Week the first case was reported, where published", "ISO week"),
    "label_source": ("Case source product", "text"),
    "label_status": ("Whether the region sits inside the source's coverage", "text"),
    "label_complete": ("Coverage completeness flag", "0/1"),
    "count_status": ("Count state: not_covered, observed_zero, total_and_confirmed, total_only, no_counts or incomplete_season", "text"),
    "zero_basis": ("How the outcome was read: published, inferred or none", "text"),
}

SOURCE = {
    "cases": "ECDC Atlas (2016-2020), ECDC annual regional tables (2021-2023), archived weekly reports (2024-2026)",
    "population": "Eurostat, joined through GISCO boundaries",
    "water": "JRC Global Surface Water v1.4 (long-term 1984-2021 bands; July-September 2015-2021 monthly history), CORINE",
    "land": "CORINE Land Cover 2018",
    "terrain": "SRTM 30 m, averaged to the NUTS3 polygon",
    "climate": "ERA5-Land aggregated to NUTS3 polygons",
    "vegetation": "MODIS MOD13Q1 Collection 6.1 (250 m, 16-day composites; Google Earth Engine)",
}

def family(col: str) -> str:
    if col.startswith(("cases", "affected", "label", "count")) or col in ("first_reported", "zero_basis"):
        return "cases"
    if col.startswith(("population", "elderly")):
        return "population"
    if col.startswith(("gsw", "summer")):
        return "water"
    if col.startswith("elevation"):
        return "terrain"
    if col.startswith("lc_"):
        return "land"
    if col in ("spring_ndvi_mean", "jjas_ndvi_mean"):
        return "vegetation"
    if col.startswith(("spring", "jjas")):
        return "climate"
    return "identity"

def main() -> None:
    panel = pd.read_csv(PANEL, low_memory=False)
    panel.to_parquet(EU / "panel_2016_2026.parquet", index=False)

    columns = []
    for col in panel.columns:
        desc, unit = SPEC.get(col, (f"{col}, see build", "source units"))
        columns.append({
            "name": col,
            "dtype": str(panel[col].dtype),
            "nullable": bool(panel[col].isna().any()),
            "non_null": int(panel[col].notna().sum()),
            "unit": unit,
            "description": desc,
            "source": SOURCE[family(col)] if family(col) != "identity" else "GISCO boundary file",
        })
    schema = {"title": "West Nile virus Europe panel, 2016-2026", "rows": int(len(panel)),
              "columns": columns}
    (EU / "panel_schema.json").write_text(json.dumps(schema, indent=2) + "\n")

    lines = ["# Codebook - West Nile virus Europe panel, 2016-2026", "",
             f"{len(panel):,} rows, {panel.shape[1]} columns, one row per region per season.", "",
             f"The schema file `panel_schema.json` repeats this information as {len(columns)} machine-readable entries.", "",
             "| Column | Type | Non-null | Unit | Description |", "|---|---|---:|---|---|"]
    for c in columns:
        lines.append(f"| `{c['name']}` | {c['dtype']} | {c['non_null']:,} | {c['unit']} | {c['description']} |")
    lines += ["", "## Sources", ""]
    for k, v in SOURCE.items():
        lines.append(f"- {k}: {v}")
    (EU / "codebook.md").write_text("\n".join(lines) + "\n")
    print("wrote parquet, schema and codebook;", panel.shape)

if __name__ == "__main__":
    main()
