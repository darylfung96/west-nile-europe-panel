#!/usr/bin/env python3
"""Skill per country, and how far the country intercepts are shrunk.

The reported model gives each country its own intercept, which the reviewer
reads as no pooling. This reports two things that make the choice checkable:
how well the model ranks inside each country, and how much of each intercept is
supported by that country's own rows rather than by the pooled mean.

Shrinkage is the empirical-Bayes weight implied by the intercept's own standard
error and the between-country variance, so a country with few rows is the one
that moves furthest toward zero.

    python scripts/run_country_skill.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PRED = RESULTS / "hurdle_predictions.csv"
COEF = RESULTS / "hurdle_coefficients.csv"
OUT = RESULTS / "country_skill.csv"
HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]


def auc(y: np.ndarray, score: np.ndarray) -> float:
    """Rank-based AUC, ties handled with average ranks."""
    positive = y > 0
    if positive.all() or not positive.any():
        return float("nan")
    ranks = pd.Series(score).rank().to_numpy()
    n_pos = int(positive.sum())
    n_neg = len(y) - n_pos
    return float((ranks[positive].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def main() -> int:
    pred = pd.read_csv(PRED)
    pred = pred[(pred["split"] == "test") & (pred["model"] == "F")]
    pred = pred[pred["country"].isin(HEADLINE)].dropna(subset=["y_obs", "y_hat"])
    rows = []
    for country, block in pred.groupby("country"):
        y = block["y_obs"].to_numpy(float)
        budget = max(1, int(np.ceil(len(block) * 0.20)))
        top = block.nlargest(budget, "y_hat")
        cases = y.sum()
        rows.append({
            "country": country, "n_rows": int(len(block)), "n_cases": int(cases),
            "auc": round(auc(y, block["y_hat"].to_numpy(float)), 4),
            "capture_20pct": round(float(top["y_obs"].sum() / cases), 4) if cases else float("nan"),
        })
    skill = pd.DataFrame(rows)

    coef = pd.read_csv(COEF)
    intercepts = coef[(coef["variant"] == "F") & (coef["part"] == "presence")
                      & coef["term"].str.startswith("country_")].copy()
    intercepts["country"] = intercepts["term"].str.replace("country_", "", regex=False)
    between = float(intercepts["estimate"].var(ddof=1))
    noise = float((intercepts["std_err"] ** 2).mean())
    tau2 = max(between - noise, 1e-9)
    intercepts["weight"] = tau2 / (tau2 + intercepts["std_err"] ** 2)
    intercepts["shrunk"] = intercepts["weight"] * intercepts["estimate"]
    merged = skill.merge(intercepts[["country", "estimate", "std_err", "weight", "shrunk"]],
                         on="country", how="left")
    merged = merged.rename(columns={"estimate": "country_intercept"})
    merged.to_csv(OUT, index=False)
    import json
    (RESULTS / "country_skill_summary.json").write_text(json.dumps({
        "between_variance": round(between, 4),
        "noise_variance": round(noise, 4),
        "tau_squared": round(tau2, 4),
        "min_weight": round(float(intercepts["weight"].min()), 4),
        "max_weight": round(float(intercepts["weight"].max()), 4),
    }, indent=2) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"between-country variance {between:.3f}, noise {noise:.3f}, "
          f"tau^2 {tau2:.3f}")
    print(merged.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
