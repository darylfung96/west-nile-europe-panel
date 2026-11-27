"""Fit stage (G2): the headline model, a climate-only baseline and the challenger.

Writes one frozen artefact. Everything downstream loads it, so the single test
read is enforced by `data_hash` rather than by discipline.
"""

from __future__ import annotations

import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from wnv.models import features as F
from wnv.models import frame, hurdle

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
OUT = EUROPE / "results" / "count-model"
FRAME = EUROPE / "model_frame.csv"
FIT = EUROPE / "hurdle_fit.pkl"
SEED = 20261110
CLIMATE = ["spring_t2m_mean", "jjas_t2m_mean"]


def _fit_xgb(train: pd.DataFrame, columns: list[str]):
    """Poisson XGBoost with log population as a feature.

    `base_margin` is not used: in xgboost 3.2 the sklearn predict path adds the
    margin a second time, which inflates every prediction by about three orders
    of magnitude on this panel. Passing `log_pop` as a column keeps the exposure
    inside the model and needs no margin at predict time.
    """
    import xgboost as xgb

    columns = columns + ["log_pop"]
    Xtr = train[columns].astype(float)
    ytr = train["y"].astype(float).to_numpy()
    model = xgb.XGBRegressor(
        objective="count:poisson", max_depth=3, learning_rate=0.03,
        min_child_weight=5, subsample=0.8, colsample_bytree=0.8,
        reg_lambda=1.0, n_estimators=400, random_state=SEED,
    )
    model.fit(Xtr, ytr)
    return model, columns


def main() -> int:
    if not FRAME.exists():
        print("frame missing; run `make hurdle-frame` first", file=sys.stderr)
        return 2
    df = pd.read_csv(FRAME, low_memory=False)
    train = df[df["split"] == "train"].copy()

    presence, size = hurdle.fit(train, F.MODEL_F)
    presence.extra["variant"] = "F"
    size.extra["variant"] = "F"
    climate_p, climate_s = hurdle.fit(train, CLIMATE)
    xgb_model, xgb_columns = _fit_xgb(train, F.MODEL_C)

    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "data_hash": frame.data_hash(df),
        "seed": SEED,
        "models": {
            "F": {"presence": presence, "size": size},
            "climate": {"presence": climate_p, "size": climate_s},
        },
        "xgb": {"model": xgb_model, "columns": xgb_columns},
        "features": {"F": F.MODEL_F, "C": F.MODEL_C, "part_b": F.PART_B},
        "n_train": int(len(train)),
    }
    with FIT.open("wb") as fh:
        pickle.dump(payload, fh)

    coeffs = pd.concat([hurdle.coefficients(presence), hurdle.coefficients(size)],
                       ignore_index=True)
    coeffs.to_csv(OUT / "hurdle_coefficients.csv", index=False)

    alpha = float(size.result.params.iloc[-1])
    meta = {
        "variant": "F",
        "data_hash": payload["data_hash"],
        "seed": SEED,
        "n_train": int(len(train)),
        "alpha": alpha,
        "presence_converged": bool(presence.result.converged),
        "size_converged": bool(size.result.converged),
        "gamma_log_pop": float(presence.result.params["log_pop_c"]),
        "gamma_ci": [float(x) for x in presence.result.conf_int().loc["log_pop_c"]],
        "features_F": F.MODEL_F,
        "features_part_b": F.PART_B,
        "country_groups": F.COUNTRY_INTERCEPTS,
    }
    (OUT / "hurdle_fit.json").write_text(json.dumps(meta, indent=2))

    print(f"fitted   {int(len(train)):,} train rows -> {FIT.relative_to(ROOT)}")
    print(f"  alpha  {alpha:.3f}   gamma_pop {meta['gamma_log_pop']:+.3f} "
          f"[{meta['gamma_ci'][0]:+.3f}, {meta['gamma_ci'][1]:+.3f}]")
    print(f"  Model F {len(F.MODEL_F)} inputs, Part B {len(F.PART_B)} inputs")
    print(f"  data_hash {payload['data_hash']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
