#!/usr/bin/env python3
"""Part A as a mixed model with a country random intercept.

The reported presence part has a fixed intercept per country, which the
reviewer reads as allowing no pooling between countries. This fits the same
covariates with a country random intercept instead, so a country with few rows
is pulled toward the pooled mean by an estimated amount rather than by zero.

The count part stays a fixed-effects negative binomial: a mixed negative
binomial with 16 groups is not identified well enough to report, and section
5.7 says so rather than showing a fit that would not converge.

    python scripts/run_mixed_hurdle.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as FT  # noqa: E402
from wnv.models import frame as F  # noqa: E402
from wnv.models import hurdle as H  # noqa: E402

RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
OUT = RESULTS / "mixed_hurdle.json"


def main() -> int:
    import statsmodels.api as sm

    df = F.build()
    train = df[(df["split"] == "train") & df["y"].notna()].copy()
    features = [c for c in FT.MODEL_F
                if not c.startswith("country_") and c != "const"]
    design = train[features].astype(float).copy()
    design["const"] = 1.0
    outcome = (train["y"] > 0).astype(float).to_numpy()
    groups = train["country"].nunique()
    # exog_vc is the random-intercept design and ident maps it to a variance
    # component; both are the same country indicator here.
    countries = sorted(train["country"].unique())
    vc = pd.DataFrame({f"c_{code}": (train["country"] == code).astype(float)
                       for code in countries})
    ident = np.zeros(len(countries), dtype=int)
    model = sm.BinomialBayesMixedGLM(outcome, design, vc, ident,
                                    fep_names=list(design.columns),
                                    vcp_names=["country_sd"])
    # VB is the only estimator this class offers, and it warns rather than
    # raising when the tolerance is not met, so the flag is stored.
    import warnings
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fitted = model.fit_vb()
    converged = not any("did not converge" in str(w.message) for w in caught)
    mean = pd.Series(fitted.fe_mean, index=design.columns)
    sd = pd.Series(fitted.fe_sd, index=design.columns)
    z = np.abs(mean / sd)
    table = pd.DataFrame({"term": mean.index, "estimate": mean.to_numpy(),
                          "sd": sd.to_numpy()})
    table["excludes_zero"] = (np.abs(mean) > 1.96 * sd).to_numpy()
    table.to_csv(RESULTS / "mixed_hurdle_coefficients.csv", index=False)
    variance = float(np.var(fitted.vc_mean))
    pooled = H.fit_presence(train, FT.MODEL_F)
    out = {"n_train": int(len(train)), "n_countries": int(groups),
           "random_intercept_sd": round(float(np.exp(fitted.vcp_mean[0])), 4)
           if fitted.vcp_mean is not None and len(fitted.vcp_mean) else None,
           "variance_of_country_means": round(variance, 4),
           "fixed_features": len(features),
           "converged": converged,
           "agrees_with_fixed_fit": int((np.sign(table["estimate"].to_numpy())
                                         == np.sign(pooled.result.params[[c for c in features] + ["const"]].to_numpy())).sum())}
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(json.dumps(out, indent=2))
    print(table.sort_values("sd").head(6).round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
