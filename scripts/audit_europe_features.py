#!/usr/bin/env python3
"""First descriptive feature audit for the Europe NUTS3 panel.

This is a screening table, not a model. It reports Spearman correlations with
the binary outcome and with the season case count, overall and within country.
Country-level correlations are summarised by their median, which removes some of
the cross-country confounding in the pooled number.

    data/interim/europe/results/correlations.csv
    data/interim/europe/results/correlations.md

Usage:
    .venv/bin/python scripts/audit_europe_features.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EUROPE = ROOT / "data" / "interim" / "europe"
PANEL = EUROPE / "panel_2016_2026.csv"
RESULTS = EUROPE / "results"

FEATURES = [
    "population_density", "elderly_fraction",
    "gsw_occurrence", "gsw_seasonality", "gsw_recurrence",
    "summer_wet_fraction", "summer_wet_months", "summer_water_std", "summer_water_km2",
    "lc_agriculture_fraction", "lc_irrigated_fraction", "lc_rice_fraction",
    "lc_wetland_fraction", "lc_water_fraction", "lc_urban_fraction", "lc_forest_fraction",
    "elevation_mean_m", "elevation_min_m",
    "spring_t2m_mean", "spring_t2m_max", "spring_precip_sum", "spring_rh_mean",
    "spring_wind_mean", "spring_ndvi_mean",
    "jjas_t2m_mean", "jjas_t2m_max", "jjas_precip_sum", "jjas_rh_mean",
    "jjas_wind_mean", "jjas_ndvi_mean",
]


def spearman(x: pd.Series, y: pd.Series) -> float:
    pair = pd.concat([x, y], axis=1).dropna()
    if len(pair) < 3 or pair.iloc[:, 0].nunique() < 2 or pair.iloc[:, 1].nunique() < 2:
        return float("nan")
    return float(pair.iloc[:, 0].rank().corr(pair.iloc[:, 1].rank()))


def within_country(df: pd.DataFrame, feature: str, target: str) -> tuple[float, int]:
    values = []
    for _, group in df.groupby("country"):
        pair = group[[feature, target]].dropna()
        if len(pair) < 20 or pair[target].nunique() < 2:
            continue
        corr = spearman(pair[feature], pair[target])
        if pd.notna(corr):
            values.append(float(corr))
    if not values:
        return float("nan"), 0
    return float(pd.Series(values).median()), len(values)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, default=PANEL)
    args = parser.parse_args()

    df = pd.read_csv(args.panel, low_memory=False)
    for col in FEATURES + ["affected", "cases_total", "season"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[df["label_status"].ne("not_covered")].copy()
    df_binary = df[(df["affected"].notna()) & (df["label_complete"] == 1)].copy()
    df_count = df[
        (df["cases_total"].notna())
        & (df["count_status"].isin(["total_and_confirmed", "total_only", "confirmed_only"]))
    ].copy()
    print(f"observed rows: {len(df_binary):,}; count rows: {len(df_count):,}")

    rows = []
    for feature in FEATURES:
        pair = df_binary[[feature, "affected"]].dropna()
        overall_binary = spearman(pair[feature], pair["affected"]) if len(pair) >= 30 else float("nan")
        country_binary, n_countries = within_country(df_binary, feature, "affected")
        count_pair = df_count[[feature, "cases_total"]].dropna()
        overall_count = (
            spearman(count_pair[feature], count_pair["cases_total"])
            if len(count_pair) >= 30
            else float("nan")
        )
        rows.append(
            {
                "feature": feature,
                "n_binary": len(pair),
                "spearman_affected": overall_binary,
                "n_countries": n_countries,
                "median_within_country_affected": country_binary,
                "n_count": len(count_pair),
                "spearman_cases": overall_count,
            }
        )
    out = pd.DataFrame(rows)
    out["abs_affected"] = out["spearman_affected"].abs()
    out = out.sort_values("abs_affected", ascending=False)
    RESULTS.mkdir(parents=True, exist_ok=True)
    out.to_csv(RESULTS / "correlations.csv", index=False)

    lines = [
        "<!-- prose-ok: screening caveat -->",
        "# Europe feature screening — first pass",
        "",
        "<!-- prose-ok: correlation caveat -->",
        "Descriptive Spearman correlations on the observed NUTS3 panel. "
        "Country, season and surveillance coverage differ, and one feature can proxy "
        "for several of them; these are screening numbers, not model results.",
        "",
        f"Observed region-seasons: **{len(df_binary):,}**; "
        f"with a numeric case count: **{len(df_count):,}**. "
        f"Seasons 2016–2026; 2024 has no counts and 2026 is incomplete.",
        "",
        "## Binary outcome: any human case",
        "",
        "| Feature | Spearman | Within-country median | Countries | n |",
        "|---|---:|---:|---:|---:|",
    ]
    top = out.dropna(subset=["spearman_affected"]).head(15)
    for _, r in top.iterrows():
        lines.append(
            f"| `{r['feature']}` | {r['spearman_affected']:+.3f} | "
            f"{r['median_within_country_affected']:+.3f} | {int(r['n_countries'])} | {int(r['n_binary']):,} |"
        )
    lines += [
        "",
        "## Count outcome: season cases",
        "",
        "| Feature | Spearman | n |",
        "|---|---:|---:|",
    ]
    top_counts = out.dropna(subset=["spearman_cases"]).sort_values(
        "spearman_cases", key=lambda s: s.abs(), ascending=False
    ).head(15)
    for _, r in top_counts.iterrows():
        lines.append(f"| `{r['feature']}` | {r['spearman_cases']:+.3f} | {int(r['n_count']):,} |")
    lines += [
        "",
        "## Read this with the panel's limits",
        "",
        "- 2016–2020 is Atlas NUTS3 only; 2021–2023 is annual NUTS3 only; "
        "2024–2026 is vintage NUTS3 only.",
        "- 2024 has no counts; 2025 combines confirmed and probable; 2026 is incomplete.",
        "- Full JJAS climate and NDVI are concurrent with the outcome, not forecast-safe.",
        "- Water is a 2015–2021 climatology; land cover is a 2018 snapshot.",
        "- Correlations are pooled across very different surveillance systems.",
        "",
        "<!-- prose-ok: next step -->",
        "The next step adds country and season structure to a multivariable model. "
        "A forecast-safe pre-season rebuild follows separately.",
        "",
    ]
    (RESULTS / "correlations.md").write_text("\n".join(lines))
    print("wrote data/interim/europe/results/correlations.csv")
    print("wrote data/interim/europe/results/correlations.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
