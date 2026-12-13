#!/usr/bin/env python3
"""F1 at a fixed number of flagged regions, which is the operational decision.

The reported F1 comes from a probability threshold, and a threshold does not
tell a programme how many regions it will be asked to inspect. This flags the
top 145 regions in 2022 and the top 138 in 2023, the same fixed budget the
capture metric uses, and reports precision, recall and F1 against presence.

    python scripts/run_f1_budget.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PRED = RESULTS / "hurdle_predictions.csv"
OUT = RESULTS / "hurdle_f1_budget.csv"
HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
BUDGET = {2022: 145, 2023: 138}


def f1_at_budget(y: np.ndarray, score: np.ndarray, budget: int) -> dict[str, float]:
    """Precision, recall and F1 when the top ``budget`` rows are flagged."""
    flagged = np.zeros(len(y), dtype=bool)
    flagged[np.argsort(-score)[:min(budget, len(y))]] = True
    truth = y > 0
    hits = int((flagged & truth).sum())
    precision = hits / flagged.sum() if flagged.sum() else 0.0
    recall = hits / truth.sum() if truth.sum() else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"flagged": int(flagged.sum()), "hits": hits,
            "precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4)}


def main() -> int:
    pred = pd.read_csv(PRED)
    pred = pred[(pred["split"] == "test") & (pred["country"].isin(HEADLINE))]
    pred = pred.dropna(subset=["y_obs", "y_hat"])
    rows = []
    for model in ("F", "xgb", "climate", "carry_forward", "rate_x_pop", "country_mean"):
        block = pred[pred["model"] == model]
        if block.empty:
            continue
        for season, part in block.groupby("season"):
            budget = BUDGET.get(int(season))
            if budget is None:
                continue
            result = f1_at_budget(part["y_obs"].to_numpy(float),
                                  part["y_hat"].to_numpy(float), budget)
            rows.append({"model": model, "season": int(season), **result})
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(table[table["model"].isin(["F", "xgb"])].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
