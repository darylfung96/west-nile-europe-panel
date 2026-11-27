"""Scoring rules for the count model.

The primary metric is mean Poisson deviance used as a scoring rule, not as a
likelihood: the hurdle is not a Poisson model, and deviance still punishes a
confident miss. The clip exists because `p_hat * mu_hat` underflows to zero on
confident absences, where the deviance is otherwise infinite.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

CLIP = 1e-3


def poisson_deviance(y: np.ndarray, mu: np.ndarray, clip: float = CLIP) -> np.ndarray:
    """Per-row deviance, term by term, so the mean and the share are both cheap."""
    y = np.asarray(y, dtype=float)
    mu = np.clip(np.asarray(mu, dtype=float), clip, None)
    with np.errstate(divide="ignore", invalid="ignore"):
        term = np.where(y > 0, y * np.log(np.where(y > 0, y, 1.0) / mu), 0.0)
    return 2.0 * (term - (y - mu))


def mean_deviance(y, mu) -> float:
    return float(np.mean(poisson_deviance(y, mu)))


def log1p_mae(y, mu) -> float:
    return float(np.mean(np.abs(np.log1p(np.asarray(y, float)) - np.log1p(np.clip(np.asarray(mu, float), 0, None)))))


def count_mae(y, mu) -> float:
    return float(np.mean(np.abs(np.asarray(y, float) - np.asarray(mu, float))))


def presence_scores(y, p, threshold: float | None = None) -> dict[str, float]:
    """Presence scores, including F1 at a threshold the caller supplies.

    F1 is only meaningful with a stated cut-off, and a cut-off chosen on the
    scored rows is a peek at the answer. `threshold` therefore comes from the
    caller, which passes the training prevalence: a probability above the rate
    the model was trained on is the natural decision rule for an imbalanced
    outcome, and it can be computed without looking at the test seasons.
    """
    y = np.asarray(y, dtype=int)
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    out = {"brier": float(brier_score_loss(y, p))}
    out["auc"] = float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else float("nan")
    if threshold is not None:
        out["f1"] = float(f1_at(y, p, threshold))
    return out


def f1_at(y, p, threshold: float) -> float:
    """F1 with a positive call at or above `threshold`.

    Reported beside the threshold-free rules because accuracy is uninformative
    at a 14.7% base rate: predicting zero everywhere already scores 0.8535, so a
    reader needs the precision and recall that a stated cut-off buys.
    """
    y = np.asarray(y, dtype=int)
    called = (np.asarray(p, dtype=float) >= threshold).astype(int)
    true_positive = int(((called == 1) & (y == 1)).sum())
    false_positive = int(((called == 1) & (y == 0)).sum())
    false_negative = int(((called == 0) & (y == 1)).sum())
    if true_positive == 0:
        return 0.0
    precision = true_positive / (true_positive + false_positive)
    recall = true_positive / (true_positive + false_negative)
    return 2.0 * precision * recall / (precision + recall)


def majority_accuracy(y) -> float:
    """Accuracy of always predicting the more common class.

    A floor, not a result: any accuracy below it is worse than a constant.
    """
    y = np.asarray(y, dtype=int)
    return float(max(y.mean(), 1.0 - y.mean()))


def calibration_slope(y, mu, groups: pd.Series) -> float:
    """OLS slope of observed on predicted, fitted on country-year means.

    A slope near 1 means the model is calibrated on average; above 1 means it
    under-predicts the big years, below 1 that it over-predicts them.
    """
    frame = pd.DataFrame({"y": y, "mu": mu, "g": groups}).dropna()
    if frame.empty:
        return float("nan")
    agg = frame.groupby("g")[["y", "mu"]].mean()
    if len(agg) < 3 or agg["mu"].std() == 0:
        return float("nan")
    slope = np.polyfit(agg["mu"], agg["y"], 1)[0]
    return float(slope)


def capture_at(y, mu, k: float, groups: pd.Series, budget: dict | None = None) -> float:
    """Share of a year's cases inside the top k% of rows ranked by prediction.

    `budget` optionally fixes the number of rows selected per group, keyed by
    group. A bootstrap draw resamples regions with replacement, so a group's
    row count changes between draws and a k% rule selects a different number of
    rows each time. Pinning the budget keeps the estimand fixed: "share of cases
    in the top 145 regions", not "share of cases in whatever 20% happens to be".
    """
    frame = pd.DataFrame({"y": np.asarray(y, float), "mu": np.asarray(mu, float),
                          "g": np.asarray(groups)}).dropna()
    if frame.empty:
        return float("nan")
    shares = []
    for key, block in frame.groupby("g"):
        if block["y"].sum() <= 0:
            continue
        if budget is not None and key in budget:
            n = int(budget[key])
        else:
            n = max(1, int(np.ceil(len(block) * k)))
        n = min(n, len(block))
        top = block.nlargest(n, "mu")
        shares.append(top["y"].sum() / block["y"].sum())
    return float(np.mean(shares)) if shares else float("nan")


def deviance_share(y, mu, mask: np.ndarray) -> float:
    """Fraction of the total deviance contributed by the masked rows."""
    d = poisson_deviance(y, mu)
    total = d.sum()
    return float(d[np.asarray(mask, bool)].sum() / total) if total > 0 else float("nan")
