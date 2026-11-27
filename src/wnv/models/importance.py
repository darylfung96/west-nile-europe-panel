"""Permutation and block importance, measured on the frozen test rows.

Importance is never read from training fit: the test years are the only place
where a permuted feature has a cost. The sign convention is
`delta = permuted score - frozen score`, so a positive delta means the feature
carried signal.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from wnv.models import features as F
from wnv.models import hurdle, metrics

SEED = 20261110
N_PERM = 20


def _score(part: str, y: np.ndarray, pred: np.ndarray) -> float:
    if part == "presence":
        return metrics.presence_scores(y.astype(int), pred)["auc"]
    return metrics.mean_deviance(y, pred)


def permutation(part: str, fitted, df: pd.DataFrame, columns: list[str],
                rng: np.random.Generator, n_perm: int = N_PERM) -> pd.DataFrame:
    """Shuffle one feature at a time inside country-year strata."""
    y = df["y"].to_numpy(dtype=float)
    base = _score(part, (y > 0).astype(int) if part == "presence" else y,
                  hurdle.predict(fitted, df))
    strata = df["country"].astype(str) + "-" + df["season"].astype(str)
    rows = []
    for col in columns:
        deltas = []
        for _ in range(n_perm):
            shuffled = df.copy()
            values = shuffled[col].to_numpy(dtype=float)
            for _, idx in shuffled.groupby(strata, sort=False).indices.items():
                shuffled.loc[shuffled.index[idx], col] = rng.permutation(values[idx])
            pred = hurdle.predict(fitted, shuffled)
            score = _score(part, (y > 0).astype(int) if part == "presence" else y, pred)
            deltas.append(base - score)
        rows.append({
            "feature": col,
            "block": _block(col),
            "delta": float(np.mean(deltas)),
            "delta_lo": float(np.quantile(deltas, 0.025)),
            "delta_hi": float(np.quantile(deltas, 0.975)),
            "n_perm": n_perm,
        })
    return pd.DataFrame(rows).sort_values("delta", ascending=False)


def _block(col: str) -> str:
    for name, members in F.groups().items():
        if col in members:
            return name
    return "other"


def block_ablation(part: str, df: pd.DataFrame, base_columns: list[str],
                   refit, score) -> pd.DataFrame:
    """Drop a whole block, refit on train rows, score on the test rows."""
    rows = []
    for block, members in F.groups().items():
        cols = [c for c in base_columns if c not in members]
        if not cols:
            continue
        fitted = refit(cols, part)
        y = df["y"].to_numpy(dtype=float)
        pred = hurdle.predict(fitted, df)
        value = score((y > 0).astype(int) if part == "presence" else y, pred) \
            if part == "presence" else score(y, pred)
        rows.append({"block": block, "n_features": len(cols), "value": float(value)})
    return pd.DataFrame(rows)
