#!/usr/bin/env python3
"""Moran's I on the test residuals, with k-nearest neighbours from the centroids.

The model treats a region-season as independent of its neighbours. This asks
whether it is, by correlating each region's mean residual with the mean of its
k nearest neighbours. Weights come from the centroid coordinates in
``regions.csv`` rather than from a polygon library, which keeps the test
reproducible from a released file.

    python scripts/run_spatial.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PRED = RESULTS / "hurdle_predictions.csv"
REGIONS = ROOT / "data" / "release" / "regions.csv"
OUT = RESULTS / "hurdle_spatial.json"
HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
DRAWS = 999
SEED = 20261110


def neighbours(coords: np.ndarray, k: int) -> np.ndarray:
    """Binary weights for the k nearest neighbours, diagonal zero."""
    diff = coords[:, None, :] - coords[None, :, :]
    dist = np.hypot(diff[..., 0], diff[..., 1])
    np.fill_diagonal(dist, np.inf)
    weights = np.zeros_like(dist)
    for i, row in enumerate(dist):
        weights[i, np.argsort(row)[:k]] = 1.0
    return weights


def morans_i(values: np.ndarray, weights: np.ndarray) -> tuple[float, float]:
    """Moran's I and its permutation p-value, over a fixed number of draws."""
    z = values - values.mean()
    denom = float(z @ z)
    if denom == 0:
        return float("nan"), float("nan")
    s0 = float(weights.sum())
    observed = float(len(z) / s0 * (z @ weights @ z) / denom)
    rng = np.random.default_rng(SEED)
    draws = [float(len(z) / s0 * (perm @ weights @ perm) / denom)
             for perm in (rng.permutation(z) for _ in range(DRAWS))]
    draws = np.asarray(draws)
    # Two-sided, counting how often a permutation is as extreme as the observed.
    p_value = float((np.abs(draws) >= abs(observed)).mean())
    return observed, p_value


def neighbour_lag_test() -> dict[str, float | int]:
    """Add a forecast-safe neighbour lag to Part A and refit.

    The lag is the neighbours' mean count in the previous season, taken from
    ``cases_lag1``, so it uses nothing from the season being predicted.
    """
    sys.path.insert(0, str(ROOT / "src"))
    from wnv.models import features as FT
    from wnv.models import frame as F
    from wnv.models import hurdle as H

    df = F.build()
    regions = pd.read_csv(REGIONS).set_index("code")
    codes = [c for c in regions.index if c in set(df["code"])]
    coords = regions.loc[codes, ["longitude", "latitude"]].to_numpy(float)
    weights = neighbours(coords, 6)
    position = {code: i for i, code in enumerate(codes)}
    lag = np.full(len(codes), np.nan)
    previous = (df[df["code"].isin(codes)]
                .groupby(["code", "season"])["cases_lag1"].first())
    for (code, season), value in previous.items():
        if code not in position or pd.isna(value):
            continue
        lag[position[code]] = value
    # Neighbour mean of the previous season's count, own region excluded.
    neigh = np.full(len(codes), np.nan)
    totals = weights @ np.nan_to_num(lag, nan=0.0)
    counts = weights @ (~np.isnan(lag)).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        neigh = np.where(counts > 0, totals / counts, np.nan)
    mapper = dict(zip(codes, neigh))
    df["neighbour_lag"] = df["code"].map(mapper)
    train = df[(df["split"] == "train") & df["neighbour_lag"].notna()]
    fitted = H.fit_presence(train, list(FT.MODEL_F) + ["neighbour_lag"])
    params = fitted.result.params
    ci = fitted.result.conf_int()
    out = {"n_train": int(len(train))}
    for term in ("neighbour_lag", "cases_lag1"):
        out[term] = round(float(params[term]), 4)
        out[f"{term}_lo"] = round(float(ci.loc[term].iloc[0]), 4)
        out[f"{term}_hi"] = round(float(ci.loc[term].iloc[1]), 4)
    return out


def main() -> int:
    pred = pd.read_csv(PRED)
    pred = pred[(pred["split"] == "test") & (pred["country"].isin(HEADLINE))]
    regions = pd.read_csv(REGIONS).set_index("code")
    out: dict[str, object] = {"neighbours": {}, "k": 6, "draws": DRAWS, "seed": SEED}
    for model in ("F", "xgb"):
        block = pred[pred["model"] == model].dropna(subset=["y_obs", "y_hat"])
        residual = (block["y_obs"] - block["y_hat"]).groupby(block["code"]).mean()
        usable = [code for code in residual.index if code in regions.index]
        coords = regions.loc[usable, ["longitude", "latitude"]].to_numpy(float)
        values = residual.loc[usable].to_numpy(float)
        for k in (4, 6, 8):
            weights = neighbours(coords, k)
            i_value, p_value = morans_i(values, weights)
            out["neighbours"][f"{model}_k{k}"] = {
                "model": model, "k": k, "n_regions": len(usable),
                "morans_i": round(i_value, 4), "p_value": round(p_value, 3)}
    out["neighbour_lag"] = neighbour_lag_test()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    import json
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
    for key, block in out["neighbours"].items():
        print(f"{key:12s} n={block['n_regions']:4d} I={block['morans_i']:+.4f} "
              f"p={block['p_value']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
