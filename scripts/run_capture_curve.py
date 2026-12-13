#!/usr/bin/env python3
"""Capture at every budget from 5% to 50%, pooled and within country.

The headline metric fixes the budget at one fifth of the rows. A single point
cannot show whether the ranking advantage is a property of the model or of that
choice, so this walks the budget and reports two scopes: rows ranked across the
headline countries within a season, and rows ranked inside each country-season.

    python scripts/run_capture_curve.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PRED = RESULTS / "hurdle_predictions.csv"
OUT = RESULTS / "hurdle_capture_curve.csv"
HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
MODELS = ["F", "climate", "xgb", "carry_forward", "rate_x_pop", "country_mean"]
BUDGETS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]


def share(block: pd.DataFrame, budget: float) -> float:
    """Share of a block's cases inside its top-``budget`` rows by prediction."""
    total = block["y_obs"].sum()
    if total <= 0:
        return float("nan")
    n = max(1, int(np.ceil(len(block) * budget)))
    top = block.nlargest(n, "y_hat")
    return float(top["y_obs"].sum() / total)


def main() -> int:
    pred = pd.read_csv(PRED)
    pred = pred[(pred["split"] == "test") & (pred["country"].isin(HEADLINE))]
    pred = pred.dropna(subset=["y_obs", "y_hat"])
    rows = []
    for model in MODELS:
        block = pred[pred["model"] == model]
        if block.empty:
            continue
        for budget in BUDGETS:
            pooled = [share(part, budget) for _, part in block.groupby("season")]
            within = [share(part, budget)
                      for _, part in block.groupby(["country", "season"])]
            rows.append({"model": model, "scope": "pooled", "budget": budget,
                         "capture": round(float(np.nanmean(pooled)), 4)})
            rows.append({"model": model, "scope": "within_country", "budget": budget,
                         "capture": round(float(np.nanmean(within)), 4)})
    table = pd.DataFrame(rows)
    # Area under the capture curve, so a reader can compare two models over the
    # whole budget range instead of at one point. Trapezoid over the ten budgets.
    areas = []
    for (model, scope), part in table.groupby(["model", "scope"]):
        part = part.sort_values("budget")
        area = float(np.trapezoid(part["capture"], part["budget"]) / 0.45)
        areas.append({"model": model, "scope": scope, "budget": float("nan"),
                      "capture": round(area, 4)})
    areas = pd.DataFrame(areas)
    areas["metric"] = "area_under_curve"
    table["metric"] = "capture"
    table = pd.concat([table, areas], ignore_index=True)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    pivot = table[table["model"].isin(["F", "xgb"])].pivot_table(
        index=["scope", "budget"], columns="model", values="capture")
    print(pivot.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
