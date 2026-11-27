"""Leave-one-country-out: refit without a country, then score that country.

This is the transfer test the pooled views are not. `IT_EL` holds out seasons,
not countries, because both Italy and Greece are in training. Here each of the
8 headline countries is removed in turn, the model is refit from scratch, and
the removed country is scored.

24 fits: 8 countries x 3 models. The plan said 16 (hurdle plus climate-only
hurdle), but reporting the transfer result without the challenger would leave
the one comparison the paper runs on every other view. XGBoost is refit on the
same reduced training rows each time, so all three share one training set.

Run: `make loco`.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402
from wnv.models import frame, hurdle, metrics  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)

OUT = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_loco.csv"
SEED = 20261110
K = 0.20
CLIMATE = ["spring_t2m_mean", "jjas_t2m_mean"]
METRICS = ("poisson_deviance", "capture_20pct")


def fit_xgb(train: pd.DataFrame):
    """The same challenger as `run_fit.py`, refit on the reduced training set."""
    import xgboost as xgb

    columns = F.MODEL_C + ["log_pop"]
    model = xgb.XGBRegressor(
        objective="count:poisson", max_depth=3, learning_rate=0.03,
        min_child_weight=5, subsample=0.8, colsample_bytree=0.8,
        reg_lambda=1.0, n_estimators=400, random_state=SEED,
    )
    model.fit(train[columns].astype(float), train["y"].astype(float).to_numpy())
    return model, columns


def score(model_pred: np.ndarray, held: pd.DataFrame) -> dict[str, float]:
    y = held["y"].to_numpy(float)
    return {
        "poisson_deviance": metrics.mean_deviance(y, model_pred),
        "capture_20pct": metrics.capture_at(y, model_pred, K, held["season"].to_numpy()),
    }


def main() -> int:
    df = frame.build()
    rows = []
    for country in F.HEADLINE_COUNTRIES:
        train = df[(df["split"] == "train") & (df["country"] != country)].copy()
        held = df[(df["split"] == "test") & (df["country"] == country)
                  & (df["y"].notna())].copy()
        if held.empty or not (held["y"] > 0).any():
            print(f"{country}: no positive test rows, skipped", file=sys.stderr)
            continue

        presence, size = hurdle.fit(train, F.MODEL_F)
        pred = hurdle.predict_count(presence, size, held)["y_hat"].to_numpy(float)
        climate_p, climate_s = hurdle.fit(train, CLIMATE)
        climate_pred = hurdle.predict_count(climate_p, climate_s, held)["y_hat"].to_numpy(float)
        xgb_model, xgb_cols = fit_xgb(train)
        xgb_pred = xgb_model.predict(held[xgb_cols].astype(float))

        for model_name, values in (("F", pred), ("climate", climate_pred), ("xgb", xgb_pred)):
            for metric, value in score(values, held).items():
                rows.append({
                    "held_out_country": country,
                    "model": model_name,
                    "metric": metric,
                    "value": value,
                    "n_rows": int(len(held)),
                    "n_cases": int(held["y"].sum()),
                    "n_train": int(len(train)),
                })
        block = pd.DataFrame([r for r in rows if r["held_out_country"] == country])
        dev = block[block["metric"] == "poisson_deviance"].set_index("model")["value"]
        cap = block[block["metric"] == "capture_20pct"].set_index("model")["value"]
        print(f"{country}: n={len(held):3d} cases={int(held['y'].sum()):4d}  "
              f"deviance F {dev.get('F', float('nan')):6.2f} xgb {dev.get('xgb', float('nan')):6.2f}  "
              f"capture F {cap.get('F', float('nan')):.3f}")

    table = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(table)} rows, "
          f"{table['held_out_country'].nunique()} countries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
