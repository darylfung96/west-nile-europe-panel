#!/usr/bin/env python3
"""Cluster-robust interval for the population elasticity, offset freed.

The main fit fixes the count part's population elasticity at one, and the
sensitivity table reports what happens when it is freed. A reader needs the
interval as well as the point estimate, which is what this writes:

    python scripts/report_elasticity.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as FT  # noqa: E402
from wnv.models import hurdle as H  # noqa: E402

FRAME = ROOT / "data" / "interim" / "europe" / "model_frame.csv"
OUT = (ROOT / "data" / "interim" / "europe" / "results" / "count-model"
       / "hurdle_elasticity.csv")


def main() -> int:
    frame = pd.read_csv(FRAME, low_memory=False)
    train = frame[frame["split"] == "train"].copy()
    size = H.fit_size(train, FT.PART_B, free_pop_offset=True)
    presence = H.fit_presence(train, FT.MODEL_F)
    rows = []
    for part, fitted, term in (
            ("size", size, "log_pop_c"),
            ("presence", presence, "log_pop_c")):
        if term not in fitted.result.params:
            continue
        estimate = float(fitted.result.params[term])
        low, high = (float(v) for v in fitted.result.conf_int().loc[term])
        rows.append({"part": part, "term": term, "estimate": estimate,
                     "lo": low, "hi": high,
                     "excludes_zero": bool(low > 0 or high < 0)})
    # The level the variant predicts, which the paper previously left unreported.
    headline = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
    test = frame[(frame["split"] == "test") & (frame["country"].isin(headline))]
    predicted = H.predict_count(presence, size, test)
    rows.append({"part": "level", "term": "mean_predicted_test",
                 "estimate": float(predicted["y_hat"].mean()),
                 "lo": float("nan"), "hi": float("nan"),
                 "excludes_zero": False})
    rows.append({"part": "level", "term": "observed_test_mean",
                 "estimate": float(test["y"].fillna(0).mean()),
                 "lo": float("nan"), "hi": float("nan"),
                 "excludes_zero": False})
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
