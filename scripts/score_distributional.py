#!/usr/bin/env python3
"""Log score and ranked probability score for the hurdle and the boosted model.

The hurdle emits a full predictive distribution: a point mass at zero from the
presence part, and a negative binomial above zero. The boosted model emits a
mean, so its distribution is taken as Poisson at that mean, which is the
likelihood it optimises. Both are scored on the 1,413 headline rows.

    python scripts/score_distributional.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PRED = RESULTS / "hurdle_predictions.csv"
FIT = RESULTS / "hurdle_fit.json"
OUT = RESULTS / "hurdle_distributional.csv"
PIT_OUT = RESULTS / "hurdle_pit.csv"
HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
GRID = np.arange(0, 200)  # counts above the cap are censored to it, which the
# ranked score needs because its sum runs over a finite set of thresholds


def hurdle_pmf(p: np.ndarray, mu: np.ndarray, alpha: float) -> np.ndarray:
    """Point mass at zero, then the zero-truncated negative binomial above it.

    The counts above zero must be renormalised by ``1 - f(0)`` for the whole
    vector to sum to one, which is what a predictive distribution has to do. The
    estimator in section 4.2 is the untruncated form; the predictive distribution
    scored here is not the estimator, and the two differ by that denominator.
    """
    rows = []
    for pi, mi in zip(p, mu):
        above = stats.nbinom.pmf(GRID[1:], 1.0 / alpha, 1.0 / (1.0 + alpha * mi))
        denom = max(1.0 - stats.nbinom.pmf(0, 1.0 / alpha, 1.0 / (1.0 + alpha * mi)), 1e-12)
        rows.append(np.concatenate([[1.0 - pi], pi * above / denom]))
    return np.clip(np.vstack(rows), 1e-12, None)


def poisson_pmf(mu: np.ndarray) -> np.ndarray:
    return np.clip(stats.poisson.pmf(GRID[None, :], np.clip(mu, 1e-9, None)[:, None]), 1e-12, None)


def scores(pmf: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    observed = np.clip(y.astype(int), 0, GRID[-1])
    # The last cell absorbs everything above the cap, so the CDF closes at 1.
    pmf = np.clip(pmf, 1e-12, None)
    pmf[:, -1] = np.clip(1.0 - pmf[:, :-1].sum(axis=1) + pmf[:, -1], 1e-12, None)
    log_score = -float(np.mean(np.log(pmf[np.arange(len(y)), observed])))
    # Ranked probability score over the same grid, cumulative form.
    cum = np.cumsum(pmf, axis=1)
    indicator = (GRID[None, :] >= observed[:, None]).astype(float)
    rps = float(np.mean(np.sum((cum - indicator) ** 2, axis=1)))
    return log_score, rps


def main() -> int:
    pred = pd.read_csv(PRED)
    pred = pred[(pred["split"] == "test") & (pred["country"].isin(HEADLINE))]
    alpha = float(json.loads(FIT.read_text())["alpha"])
    rows = []
    for model in ("F", "climate", "xgb"):
        block = pred[pred["model"] == model].dropna(subset=["y_obs", "y_hat"])
        if block.empty:
            continue
        y = block["y_obs"].to_numpy(float)
        if model == "climate":
            # The climate-only variant stores a mean and no presence probability,
            # so it is scored as a Poisson at that mean, which is the weaker
            # assumption and is labelled that way in the result.
            pmf = poisson_pmf(block["y_hat"].to_numpy(float))
        elif model == "xgb":
            pmf = poisson_pmf(block["y_hat"].to_numpy(float))
        else:
            p_hat = block["p_hat"].to_numpy(float)
            mu = np.clip(block["y_hat"].to_numpy(float) / np.clip(p_hat, 1e-9, None), 1e-9, None)
            pmf = hurdle_pmf(p_hat, mu, alpha)
        log_score, rps = scores(pmf, y)
        rows.append({"model": model, "metric": "log_score", "estimate": round(log_score, 4)})
        rows.append({"model": model, "metric": "rps", "estimate": round(rps, 4)})
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    # Randomised PIT: the probability integral transform, uniformly spread when
    # the predictive distribution is the one that generated the data.
    block = pred[pred["model"] == "F"].dropna(subset=["y_obs", "y_hat"])
    p_hat = block["p_hat"].to_numpy(float)
    mu = np.clip(block["y_hat"].to_numpy(float) / np.clip(p_hat, 1e-9, None), 1e-9, None)
    pmf = hurdle_pmf(p_hat, mu, alpha)
    y = np.clip(block["y_obs"].to_numpy(int), 0, GRID[-1])
    rng = np.random.default_rng(20261110)
    below = np.where(y > 0, np.array([pmf[i, :k].sum() for i, k in enumerate(y)]), 0.0)
    at = pmf[np.arange(len(y)), y]
    pit = below + rng.uniform(0.0, 1.0, len(y)) * at
    pd.DataFrame({"pit": pit}).to_csv(PIT_OUT, index=False)
    counts, _ = np.histogram(pit, bins=10, range=(0.0, 1.0))
    print(f"wrote {PIT_OUT.relative_to(ROOT)}; decile counts {counts.tolist()}")
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
