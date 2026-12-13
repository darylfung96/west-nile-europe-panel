#!/usr/bin/env python3
"""The zero-truncated refit the reviewer asked for, stored rather than described.

The reported count part is the untruncated negative binomial fitted to positive
rows, which targets the conditional mean. A full hurdle model truncates instead:
counts above zero carry the density divided by one minus its mass at zero. This
fits both forms to the same rows and the same features, so the cost of the
choice is a number rather than an assertion.

    python scripts/run_truncated_refit.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as FT  # noqa: E402
from wnv.models import frame as F  # noqa: E402
from wnv.models import hurdle as H  # noqa: E402

RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
OUT = RESULTS / "hurdle_truncated.csv"


def fit(design: np.ndarray, offset: np.ndarray, y: np.ndarray,
        truncated: bool) -> tuple[np.ndarray, float, float]:
    """Maximum likelihood for NB2, with or without the zero truncation."""
    n, k = design.shape

    def unpack(theta: np.ndarray) -> tuple[np.ndarray, float]:
        beta, log_alpha = theta[:k], theta[k]
        return beta, float(np.exp(log_alpha))

    def negative_log_likelihood(theta: np.ndarray) -> float:
        beta, alpha = unpack(theta)
        mu = np.exp(design @ beta + offset)
        size = 1.0 / alpha
        prob = 1.0 / (1.0 + alpha * mu)
        log_pdf = stats.nbinom.logpmf(y, size, prob)
        if truncated:
            log_pdf = log_pdf - np.log1p(-stats.nbinom.pmf(0, size, prob))
        return float(-log_pdf.sum())

    start = np.zeros(k + 1)
    start[:k] = np.linalg.lstsq(design, np.log(y) - offset, rcond=None)[0]
    start[k] = np.log(0.8)
    fitted = optimize.minimize(negative_log_likelihood, start, method="L-BFGS-B",
                               options={"maxiter": 20000, "maxfun": 200000})
    beta, alpha = unpack(fitted.x)
    mu = np.exp(design @ beta + offset)
    return beta, alpha, float(mu.mean())


def main() -> int:
    df = F.build()
    train = df[(df["split"] == "train") & df["y"].notna() & (df["y"] > 0)].copy()
    part = H.fit_size(df[df["split"] == "train"], FT.PART_B)
    design = part.design(train).to_numpy(float)
    offset = np.log(train["population"].astype(float)).to_numpy(float)
    y = train["y"].to_numpy(float)
    rows = []
    for label, truncated in (("untruncated", False), ("truncated", True)):
        beta, alpha, mean_mu = fit(design, offset, y, truncated)
        rows.append({"form": label, "alpha": round(alpha, 4),
                     "mean_fitted": round(mean_mu, 4),
                     "observed_mean": round(float(y.mean()), 4),
                     "n_rows": int(len(y))})
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
