"""Count how many country-bootstrap draws converge, and how many leave a fit unbounded.

The manuscript quotes two counts that no stored table carries: how many presence
draws converged, and how many count-part draws went unbounded. This script
reproduces the resampling in `bootstrap_coefficients.py` with the same seed and
records both counts, so the sentences can be checked against an artefact.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import frame, hurdle as H, features as FT  # noqa: E402

OUT = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_bootstrap_audit.json"
SEED = 20261110
RESAMPLES = 400
UNBOUNDED = 20.0


def resample(train: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    countries = sorted(train["country"].unique())
    pick = rng.choice(countries, size=len(countries), replace=True)
    pieces = []
    for copy, country in enumerate(pick):
        part = train[train["country"] == country].copy()
        part["country"] = f"{country}__{copy}"
        pieces.append(part)
    return pd.concat(pieces, ignore_index=True)


def main() -> int:
    df = frame.variant("F")
    train = df[df["split"] == "train"]
    summary: dict[str, object] = {"resamples": RESAMPLES, "seed": SEED, "unbounded": UNBOUNDED}

    rng = np.random.default_rng(SEED)
    failed = 0
    nonfinite_presence = 0
    for _ in range(RESAMPLES):
        try:
            fitted = H.fit_presence(resample(train, rng), FT.MODEL_F)
        except Exception:
            failed += 1
            continue
        if not np.isfinite(fitted.result.params.to_numpy(float)).all():
            nonfinite_presence += 1
    summary["presence"] = {"failed": failed, "nonfinite": nonfinite_presence,
                           "converged": RESAMPLES - failed}

    rng = np.random.default_rng(SEED)
    failed = 0
    nonfinite_size = 0
    large = {"gt10": 0, "gt20": 0, "gt50": 0}
    for _ in range(RESAMPLES):
        try:
            fitted = H.fit_size(resample(train, rng), FT.PART_B)
        except Exception:
            failed += 1
            continue
        params = fitted.result.params.to_numpy(float)
        if not np.isfinite(params).all():
            nonfinite_size += 1
            continue
        peak = float(np.abs(params).max())
        for key, limit in (("gt10", 10.0), ("gt20", 20.0), ("gt50", 50.0)):
            if peak > limit:
                large[key] += 1
    summary["size"] = {"failed": failed, "nonfinite": nonfinite_size, "large": large,
                       "converged": RESAMPLES - failed}

    OUT.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
