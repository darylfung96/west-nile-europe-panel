#!/usr/bin/env python3
"""Spearman screen of continuous features against cases per 100,000 people.

Reads the filled target, divides cases by population, and reports the all-row
screen, the positive-only sensitivity, and a within-country median.

    data/interim/europe/results/cases_rate_spearman.csv
    data/interim/europe/results/cases_rate_spearman.md
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EUROPE = ROOT / "data" / "interim" / "europe"
SOURCE = EUROPE / "cases_total_filled.csv"
RESULTS = EUROPE / "results"

TARGET = "cases_rate_100k"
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


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function."""
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 3e-12:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log1p(-x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def spearman_p(x: pd.Series, y: pd.Series) -> tuple[float, float, int]:
    """Spearman rho and two-sided p, using ranks and a t approximation."""
    pair = pd.DataFrame({"x": x, "y": y}).dropna()
    n = len(pair)
    if n < 3 or pair["x"].nunique() < 2 or pair["y"].nunique() < 2:
        return float("nan"), float("nan"), n
    rx = pair["x"].rank(method="average").to_numpy()
    ry = pair["y"].rank(method="average").to_numpy()
    rho = float(np.corrcoef(rx, ry)[0, 1])
    if not np.isfinite(rho) or abs(rho) >= 1.0:
        return rho, 0.0 if abs(rho) >= 1.0 else float("nan"), n
    t = abs(rho) * math.sqrt((n - 2) / (1.0 - rho * rho))
    p = _betai((n - 2) / 2.0, 0.5, (n - 2) / (n - 2 + t * t))
    return rho, float(min(1.0, max(0.0, p))), n


def bh(p_values: pd.Series) -> pd.Series:
    out = pd.Series(np.nan, index=p_values.index, dtype=float)
    valid = p_values.dropna()
    if valid.empty:
        return out
    order = np.argsort(valid.to_numpy())
    ranked = valid.to_numpy()[order]
    m = len(ranked)
    q = ranked * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    adjusted = np.empty(m)
    adjusted[order] = np.minimum(q, 1.0)
    out.loc[valid.index] = adjusted
    return out


def main() -> int:
    df = pd.read_csv(SOURCE, low_memory=False)
    df[TARGET] = 100_000.0 * pd.to_numeric(df["cases_total"], errors="coerce") / pd.to_numeric(
        df["population"], errors="coerce"
    )
    y = pd.to_numeric(df[TARGET], errors="coerce")
    positive = (pd.to_numeric(df["cases_total"], errors="coerce") > 0) & y.notna()
    print(
        f"rows: {len(df):,}; with population: {y.notna().sum():,}; "
        f"positive: {positive.sum():,}; zero: {((~positive) & y.notna()).sum():,}"
    )

    rows = []
    for feature in FEATURES:
        x = pd.to_numeric(df[feature], errors="coerce")
        keep = x.notna() & y.notna()
        rho, p, n_all = spearman_p(x[keep], y[keep])
        pos_keep = keep & positive
        rho_pos, p_pos, n_pos = spearman_p(x[pos_keep], y[pos_keep])

        country_rhos = []
        for _, group in df.loc[keep].groupby("country"):
            if len(group) < 10:
                continue
            gx = pd.to_numeric(group[feature], errors="coerce")
            gy = pd.to_numeric(group[TARGET], errors="coerce")
            sub = gx.notna() & gy.notna()
            if sub.sum() < 10 or gx[sub].nunique() < 2:
                continue
            r, _, _ = spearman_p(gx[sub], gy[sub])
            if np.isfinite(r):
                country_rhos.append(r)

        rows.append({
            "feature": feature,
            "n_all": int(n_all),
            "rho_all": rho,
            "p_all": p,
            "n_positive": int(n_pos),
            "rho_positive": rho_pos,
            "p_positive": p_pos,
            "n_countries": len(country_rhos),
            "median_within_country": float(np.median(country_rhos)) if country_rhos else np.nan,
        })

    out = pd.DataFrame(rows)
    out["q_all"] = bh(out["p_all"])
    out["q_positive"] = bh(out["p_positive"])
    out["abs_all"] = out["rho_all"].abs()
    out = out.sort_values(["abs_all", "rho_all"], ascending=[False, False]).drop(columns="abs_all")

    RESULTS.mkdir(parents=True, exist_ok=True)
    out.to_csv(RESULTS / "cases_rate_spearman.csv", index=False)
    simple_columns = [
        "feature", "rho_all", "q_all", "rho_positive", "q_positive",
        "median_within_country", "n_countries",
    ]
    out[simple_columns].to_csv(
        RESULTS / "cases_rate_spearman_simple.csv", index=False, float_format="%.3g"
    )

    lines = [
        "<!-- prose-ok: method note -->",
        "# Cases per 100,000 — Spearman screen",
        "",
        f"Source: `{SOURCE.name}`. Rows with population: **{y.notna().sum():,}**; "
        f"positive: **{positive.sum():,}**; zeros: **{((~positive) & y.notna()).sum():,}**. "
        "Target is cases per 100,000 people.",
        "",
        "<!-- prose-ok: caveat -->",
        "Spearman rho and a two-sided p-value for each feature. q is Benjamini–Hochberg. "
        "The positive-only column repeats the screen on the 801 affected rows. Within-country "
        "is the median of country-level rho values.",
        "",
        "| Feature | rho | p | q | rho positive-only | p positive-only | q positive-only | Within-country median | Countries |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in out.head(15).iterrows():
        lines.append(
            f"| `{row['feature']}` | {row['rho_all']:+.3f} | {row['p_all']:.2g} | {row['q_all']:.2g} | "
            f"{row['rho_positive']:+.3f} | {row['p_positive']:.2g} | {row['q_positive']:.2g} | "
            f"{row['median_within_country']:+.3f} | {int(row['n_countries'])} |"
        )
    lines += [
        "",
        "<!-- prose-ok: interpretation -->",
        "All-row rho is dominated by the zeros: it ranks occurrence, not severity. "
        "The positive-only column ranks severity among affected areas. A feature that leads "
        "both columns is the stronger candidate for a multivariable model. Rates are "
        "unstable in small regions, so the within-country median is the fairer check.",
        "",
    ]
    (RESULTS / "cases_rate_spearman.md").write_text("\n".join(lines))
    print(f"wrote {RESULTS / 'cases_rate_spearman.csv'}")
    print(f"wrote {RESULTS / 'cases_rate_spearman_simple.csv'}")
    print(f"wrote {RESULTS / 'cases_rate_spearman.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
