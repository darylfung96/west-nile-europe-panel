#!/usr/bin/env python3
"""Binned mutual-information check for cases per 100,000 people.

The target is a rate, so this uses a plug-in MI estimator with quantile bins and
a permutation null. It is a secondary nonlinear check, not a replacement for the
Spearman screen.

    data/interim/europe/results/cases_rate_mi.csv
    data/interim/europe/results/cases_rate_mi.md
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
N_PERM = 499
SEED = 20261105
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


def feature_bins(x: pd.Series, q: int = 8) -> np.ndarray:
    try:
        binned = pd.qcut(x, q=q, labels=False, duplicates="drop")
        if binned.nunique() >= 2:
            return binned.to_numpy()
    except ValueError:
        pass
    return pd.qcut(x.rank(method="first"), q=q, labels=False, duplicates="drop").to_numpy()


def target_bins(y: pd.Series, positive_only: bool) -> np.ndarray:
    if positive_only:
        return pd.qcut(y, q=8, labels=False, duplicates="drop").to_numpy()
    bins = np.zeros(len(y), dtype=int)
    positive = y > 0
    if positive.any():
        pos_bins = pd.qcut(y[positive], q=8, labels=False, duplicates="drop")
        bins[positive] = np.asarray(pos_bins, dtype=int) + 1
    return bins


def entropy(bins: np.ndarray) -> float:
    counts = np.bincount(np.asarray(bins, dtype=int))
    p = counts[counts > 0] / counts.sum()
    return float(-np.sum(p * np.log(p)))


def mutual_information(xb: np.ndarray, yb: np.ndarray) -> float:
    xb = np.asarray(xb, dtype=int)
    yb = np.asarray(yb, dtype=int)
    nx, ny = xb.max() + 1, yb.max() + 1
    table = np.zeros((nx, ny), dtype=float)
    np.add.at(table, (xb, yb), 1.0)
    total = table.sum()
    if total == 0:
        return float("nan")
    pxy = table / total
    px = pxy.sum(axis=1, keepdims=True)
    py = pxy.sum(axis=0, keepdims=True)
    expected = px @ py
    mask = pxy > 0
    return float(np.sum(pxy[mask] * np.log(pxy[mask] / expected[mask])))


def screen(df: pd.DataFrame, positive_only: bool, rng: np.random.Generator) -> pd.DataFrame:
    y_all = pd.to_numeric(df[TARGET], errors="coerce")
    rows = []
    for feature in FEATURES:
        x_all = pd.to_numeric(df[feature], errors="coerce")
        keep = x_all.notna() & y_all.notna()
        if positive_only:
            keep &= y_all > 0
        x = x_all[keep]
        y = y_all[keep]
        if len(x) < 30 or x.nunique() < 2:
            continue
        xb = feature_bins(x)
        yb = target_bins(y, positive_only)
        valid = np.isfinite(xb) & np.isfinite(yb)
        xb, yb = xb[valid].astype(int), yb[valid].astype(int)
        observed = mutual_information(xb, yb)
        target_entropy = entropy(yb)
        normalized = observed / target_entropy if target_entropy > 0 else np.nan
        null = np.empty(N_PERM)
        for i in range(N_PERM):
            null[i] = mutual_information(xb, rng.permutation(yb))
        p = (1.0 + np.sum(null >= observed)) / (1.0 + N_PERM)
        z = (observed - null.mean()) / null.std(ddof=1) if null.std(ddof=1) > 0 else np.nan
        rows.append({
            "feature": feature,
            "n": len(xb),
            "mi": observed,
            "mi_norm": normalized,
            "mi_z": z,
            "p": p,
        })
    out = pd.DataFrame(rows)
    out["q"] = bh(out["p"])
    return out


def main() -> int:
    df = pd.read_csv(SOURCE, low_memory=False)
    df[TARGET] = 100_000.0 * pd.to_numeric(df["cases_total"], errors="coerce") / pd.to_numeric(
        df["population"], errors="coerce"
    )
    rng = np.random.default_rng(SEED)
    all_rows = screen(df, False, rng)
    positive = screen(df, True, rng)
    out = all_rows.merge(
        positive[["feature", "n", "mi", "mi_norm", "mi_z", "p", "q"]],
        on="feature",
        suffixes=("_all", "_positive"),
        how="outer",
    )
    out = out.sort_values(["mi_norm_all", "mi_z_all"], ascending=[False, False])
    out.to_csv(RESULTS / "cases_rate_mi.csv", index=False)

    lines = [
        "<!-- prose-ok: method note -->",
        "# Cases per 100,000 — mutual-information check",
        "",
        f"Source: `{SOURCE.name}`. Target is cases per 100,000 people. Binned MI in nats, with {N_PERM} target permutations; "
        "q is Benjamini–Hochberg across features. `mi_z` is the observed MI above the "
        "permutation null in standard deviations.",
        "",
        "<!-- prose-ok: nonlinear check -->",
        "Use this as a secondary nonlinear check.",
        "",
        "| Feature | MI all | MI/H all | z all | q all | MI positive | MI/H positive | z positive | q positive |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in out.head(12).iterrows():
        lines.append(
            f"| `{row['feature']}` | {row['mi_all']:.3f} | {row['mi_norm_all']:.3f} | "
            f"{row['mi_z_all']:+.1f} | {row['q_all']:.2g} | {row['mi_positive']:.3f} | "
            f"{row['mi_norm_positive']:.3f} | {row['mi_z_positive']:+.1f} | {row['q_positive']:.2g} |"
        )
    lines += [
        "",
        "<!-- prose-ok: interpretation -->",
        "High MI with low Spearman would flag a non-monotonic shape. High MI in both "
        "samples is the stronger result; a large drop in the positive-only column means "
        "the signal is mostly zero versus nonzero.",
        "",
    ]
    (RESULTS / "cases_rate_mi.md").write_text("\n".join(lines))
    print(f"wrote {RESULTS / 'cases_rate_mi.csv'}")
    print(f"wrote {RESULTS / 'cases_rate_mi.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
