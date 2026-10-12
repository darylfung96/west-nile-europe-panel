"""
01_generate_synthetic_wnv_data.py

Creates a synthetic but scientifically structured European West Nile virus
region-year dataset for demonstrating the proposed transferability methodology:

    "Transferable and uncertainty-aware forecasting of West Nile virus risk
     across Europe"

IMPORTANT:
    The data are entirely MADE UP. They are for pipeline development,
    demonstration, figures, debugging and methodological prototyping only.
    They must NOT be presented as real epidemiological observations.

Output:
    synthetic_wnv_europe_2011_2025.csv

Each row is a region-year observation. The variables are designed to mimic
the information that could ultimately be assembled from real European data.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 20261008
rng = np.random.default_rng(SEED)

OUT = Path("synthetic_wnv_europe_2011_2025.csv")

# ---------------------------------------------------------------------
# Synthetic European regions
# ---------------------------------------------------------------------
regions = [
    # country, region, lat, lon, climate_group, baseline_risk
    ("Greece", "Attica", 38.0, 23.7, "Mediterranean", 1.20),
    ("Greece", "Central_Macedonia", 40.5, 23.0, "Mediterranean", 1.10),
    ("Greece", "Thrace", 41.1, 25.5, "Mediterranean", 0.90),
    ("Greece", "Crete", 35.2, 24.9, "Mediterranean", 0.75),
    ("Italy", "Lombardy", 45.5, 9.9, "Temperate", 1.05),
    ("Italy", "Veneto", 45.4, 11.8, "Temperate", 1.15),
    ("Italy", "Emilia_Romagna", 44.6, 11.0, "Temperate", 1.20),
    ("Italy", "Sicily", 37.5, 14.0, "Mediterranean", 0.85),
    ("Spain", "Andalusia", 37.4, -4.5, "Mediterranean", 0.90),
    ("Spain", "Catalonia", 41.7, 1.7, "Mediterranean", 0.95),
    ("Spain", "Valencia", 39.5, -0.5, "Mediterranean", 1.00),
    ("Spain", "Extremadura", 39.0, -6.0, "Mediterranean", 0.80),
    ("France", "Occitanie", 43.7, 2.0, "Mediterranean", 0.80),
    ("France", "Provence", 43.8, 6.0, "Mediterranean", 0.90),
    ("France", "Grand_Est", 48.7, 5.5, "Temperate", 0.55),
    ("Germany", "Bavaria", 48.8, 11.5, "Temperate", 0.50),
    ("Germany", "Brandenburg", 52.4, 13.3, "Temperate", 0.45),
    ("Austria", "Lower_Austria", 48.3, 15.8, "Temperate", 0.45),
    ("Hungary", "Central_Hungary", 47.2, 19.1, "Continental", 0.75),
    ("Serbia", "Vojvodina", 45.3, 19.8, "Continental", 0.90),
    ("Romania", "South_East", 44.0, 27.5, "Continental", 0.85),
    ("Bulgaria", "North_East", 43.6, 27.0, "Continental", 0.80),
    ("Croatia", "Eastern_Croatia", 45.5, 18.7, "Continental", 0.75),
    ("Slovenia", "Eastern_Slovenia", 46.2, 15.3, "Temperate", 0.55),
    ("Czechia", "South_Moravia", 49.0, 16.7, "Temperate", 0.40),
    ("Slovakia", "South_West", 48.1, 17.5, "Temperate", 0.45),
    ("Poland", "Mazovia", 52.2, 21.0, "Temperate", 0.30),
    ("Netherlands", "Gelderland", 52.1, 5.9, "Temperate", 0.25),
    ("Belgium", "Flanders", 51.0, 4.3, "Temperate", 0.25),
    ("Portugal", "Alentejo", 38.5, -7.8, "Mediterranean", 0.60),
    ("Cyprus", "Nicosia", 35.2, 33.4, "Mediterranean", 0.70),
    ("Turkey", "Thrace", 41.0, 27.5, "Mediterranean", 0.75),
    ("Switzerland", "Ticino", 46.2, 8.9, "Temperate", 0.35),
    ("Ukraine", "Odesa", 46.5, 30.7, "Continental", 0.70),
]

region_rows = []
for i, (country, region, lat, lon, climate, baseline) in enumerate(regions):
    region_rows.append(
        {
            "region_id": f"R{i+1:03d}",
            "country": country,
            "region": region,
            "latitude": lat,
            "longitude": lon,
            "climate_group": climate,
            "baseline_risk": baseline,
        }
    )

regions_df = pd.DataFrame(region_rows)

# ---------------------------------------------------------------------
# Generate region-year observations
# ---------------------------------------------------------------------
rows = []

# Year-specific European climate shocks.
# These are synthetic common shocks plus regional noise.
year_shocks = {
    2011: -0.10,
    2012: 0.00,
    2013: -0.15,
    2014: 0.10,
    2015: 0.20,
    2016: -0.05,
    2017: 0.25,
    2018: 0.45,
    2019: 0.15,
    2020: 0.10,
    2021: -0.10,
    2022: 0.55,
    2023: 0.35,
    2024: 0.45,
    2025: 0.25,
}

# A few regions are intentionally designated as "emergence" candidates:
# they have low historical risk but become environmentally suitable later.
emergence_regions = {
    "R016",  # Bavaria
    "R017",  # Brandenburg
    "R025",  # Czechia
    "R026",  # Slovakia
    "R027",  # Poland
    "R028",  # Netherlands
    "R029",  # Belgium
}

# Persistent region effects create realistic between-region heterogeneity.
persistent_effect = {
    rid: rng.normal(0, 0.25) for rid in regions_df.region_id
}

for _, r in regions_df.iterrows():
    # Fixed geographic properties
    lat = r.latitude
    base = r.baseline_risk
    climate = r.climate_group

    # Synthetic landscape variables.
    # These are approximately time-invariant or slowly changing.
    if climate == "Mediterranean":
        wetland = np.clip(rng.normal(0.055, 0.018), 0.015, 0.12)
        water = np.clip(rng.normal(0.035, 0.012), 0.008, 0.08)
        agriculture = np.clip(rng.normal(0.30, 0.10), 0.08, 0.60)
    elif climate == "Continental":
        wetland = np.clip(rng.normal(0.070, 0.025), 0.015, 0.15)
        water = np.clip(rng.normal(0.040, 0.015), 0.008, 0.09)
        agriculture = np.clip(rng.normal(0.40, 0.10), 0.15, 0.70)
    else:
        wetland = np.clip(rng.normal(0.045, 0.020), 0.010, 0.12)
        water = np.clip(rng.normal(0.030, 0.012), 0.005, 0.08)
        agriculture = np.clip(rng.normal(0.32, 0.11), 0.08, 0.65)

    urban = np.clip(rng.normal(0.16, 0.07), 0.03, 0.45)
    elevation = np.clip(
        80
        + 600 * abs(lat - 40) / 15
        + rng.normal(0, 100),
        5,
        1800,
    )

    population = np.exp(rng.normal(np.log(1.3e6), 0.65))
    elderly_fraction = np.clip(rng.normal(0.21, 0.035), 0.12, 0.32)

    historical_cases = 0
    ever_detected = False
    years_since_detection = 99

    for year in range(2011, 2026):
        shock = year_shocks[year]

        # Climate variables.
        lat_temp = 27.5 - 0.52 * abs(lat - 35)
        if climate == "Mediterranean":
            lat_temp += 1.5
        elif climate == "Continental":
            lat_temp -= 0.8

        mean_temp = (
            lat_temp
            + 1.1 * shock
            + rng.normal(0, 0.65)
        )
        max_temp = mean_temp + rng.normal(9.0, 1.3)

        precip_base = {
            "Mediterranean": 480,
            "Temperate": 690,
            "Continental": 560,
        }[climate]

        precipitation = np.clip(
            precip_base
            + rng.normal(0, 90)
            - 45 * shock,
            180,
            1100,
        )

        humidity = np.clip(
            63
            + 0.015 * precipitation
            - 0.8 * (mean_temp - 18)
            + rng.normal(0, 4),
            35,
            90,
        )

        wind = np.clip(rng.normal(3.1, 0.8), 0.8, 7.0)

        # Vegetation responds partly to precipitation and temperature.
        ndvi = np.clip(
            0.43
            + 0.00025 * precipitation
            + 0.012 * (mean_temp - 15)
            + rng.normal(0, 0.035),
            0.18,
            0.85,
        )

        # Small trend in population and urbanisation.
        pop_growth = 1 + 0.004 * (year - 2011)
        pop_year = population * pop_growth
        density = pop_year / 15000.0  # synthetic region area proxy
        urban_year = np.clip(urban + 0.002 * (year - 2011), 0.02, 0.50)

        # Synthetic surveillance intensity.
        # It is partly related to population and historical awareness.
        surveillance = np.clip(
            0.35
            + 0.12 * np.log1p(pop_year / 1e6)
            + 0.10 * float(ever_detected)
            + rng.normal(0, 0.06),
            0.15,
            0.95,
        )

        # Environmental suitability score.
        # Nonlinear temperature effect + water/wetland + vegetation.
        temp_suitability = np.exp(
            -((mean_temp - 24.0) ** 2) / (2 * 5.0 ** 2)
        )

        environmental_score = (
            1.10 * temp_suitability
            + 0.90 * wetland
            + 0.55 * water
            + 0.75 * ndvi
            + 0.25 * agriculture
            - 0.00025 * elevation
            + 0.35 * shock
        )

        # Emergence mechanism:
        # historically low-risk regions get a gradual suitability increase
        # in warmer years.
        if r.region_id in emergence_regions and year >= 2018:
            environmental_score += 0.08 * (year - 2017)

        # Historical memory.
        history_score = (
            0.22 * np.log1p(historical_cases)
            + 0.20 * float(ever_detected)
            - 0.012 * min(years_since_detection, 30)
        )

        # Population/surveillance influence reported human cases.
        detection_score = (
            0.30 * np.log1p(pop_year / 1e6)
            + 0.35 * surveillance
        )

        latent_risk = (
            -3.45
            + 0.95 * base
            + 0.85 * environmental_score
            + history_score
            + detection_score
            + persistent_effect[r.region_id]
        )

        # Convert latent risk to expected reported cases.
        expected_cases = np.exp(latent_risk) * 0.55

        # Negative-binomial-like overdispersion using Gamma-Poisson mixture.
        dispersion = 1.0 + 0.8 * expected_cases
        gamma_mean = max(expected_cases, 0.001)
        gamma_shape = max(gamma_mean / max(dispersion, 0.05), 0.25)
        gamma_scale = max(dispersion, 0.05)

        intensity = rng.gamma(
            shape=gamma_shape,
            scale=gamma_scale,
        )

        cases = int(rng.poisson(intensity))

        # Keep some zero inflation, especially in low-risk regions.
        if environmental_score < 0.45 and rng.random() < 0.30:
            cases = 0

        occurrence = int(cases > 0)

        # Synthetic deaths: rare and dependent on case burden.
        deaths = int(rng.binomial(cases, np.clip(0.04 + 0.015 * elderly_fraction, 0.02, 0.10)))

        # Synthetic timing: useful for later weekly models.
        if cases > 0:
            start_day = int(
                np.clip(
                    rng.normal(
                        225 - 1.5 * (mean_temp - 20),
                        15,
                    ),
                    165,
                    280,
                )
            )
            first_case_date = pd.Timestamp(year=year, month=1, day=1) + pd.Timedelta(
                days=start_day - 1
            )
        else:
            first_case_date = pd.NaT

        rows.append(
            {
                "region_id": r.region_id,
                "country": r.country,
                "region": r.region,
                "year": year,
                "latitude": lat,
                "longitude": r.longitude,
                "climate_group": climate,

                # Target/outcomes
                "wnv_cases": cases,
                "wnv_occurrence": occurrence,
                "wnv_deaths": deaths,
                "first_case_date": first_case_date,

                # Epidemiological history
                "cases_previous_year": historical_cases if year > 2011 else 0,
                "ever_detected_before": int(ever_detected),
                "years_since_last_detection": years_since_detection,

                # Weather
                "temperature_mean_c": round(mean_temp, 3),
                "temperature_max_c": round(max_temp, 3),
                "precipitation_mm": round(precipitation, 2),
                "relative_humidity_pct": round(humidity, 2),
                "wind_speed_ms": round(wind, 2),

                # Environment
                "ndvi_mean": round(ndvi, 4),
                "wetland_fraction": round(wetland, 4),
                "surface_water_fraction": round(water, 4),
                "agriculture_fraction": round(agriculture, 4),
                "urban_fraction": round(urban_year, 4),
                "elevation_m": round(elevation, 1),

                # Demography
                "population": int(pop_year),
                "population_density_per_km2": round(density, 2),
                "elderly_fraction": round(elderly_fraction, 4),

                # Surveillance
                "surveillance_intensity": round(surveillance, 4),

                # Useful latent variables for auditing only.
                # These would NOT be available in real data.
                "synthetic_environmental_score": round(environmental_score, 4),
            }
        )

        if cases > 0:
            historical_cases = cases
            ever_detected = True
            years_since_detection = 0
        else:
            years_since_detection += 1

df = pd.DataFrame(rows)

# Add leakage-safe lagged climate/history features AFTER generation.
df = df.sort_values(["region_id", "year"]).reset_index(drop=True)

for col in ["wnv_cases", "temperature_mean_c", "precipitation_mm"]:
    df[f"{col}_lag1"] = df.groupby("region_id")[col].shift(1)

df["cases_previous_3yr_mean"] = (
    df.groupby("region_id")["wnv_cases"]
      .transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
)

# Climate anomalies relative to each region's own historical mean.
for col in ["temperature_mean_c", "precipitation_mm"]:
    clim = df.groupby("region_id")[col].transform("mean")
    df[f"{col}_anomaly"] = df[col] - clim

# A deliberately clean forecast-year indicator.
df["forecast_season"] = df["year"]

# Replace lag NaNs with zero for the first year.
lag_cols = [
    "wnv_cases_lag1",
    "temperature_mean_c_lag1",
    "precipitation_mm_lag1",
    "cases_previous_3yr_mean",
]
df[lag_cols] = df[lag_cols].fillna(0)

# Save.
df.to_csv(OUT, index=False)

print(f"Created: {OUT.resolve()}")
print(f"Rows: {len(df):,}")
print(f"Regions: {df.region_id.nunique()}")
print(f"Countries: {df.country.nunique()}")
print(f"Years: {df.year.min()}-{df.year.max()}")
print(f"Overall occurrence rate: {df.wnv_occurrence.mean():.3f}")
print(f"Total synthetic reported cases: {df.wnv_cases.sum():,}")
print("\nColumns:")
print("\n".join(df.columns))
