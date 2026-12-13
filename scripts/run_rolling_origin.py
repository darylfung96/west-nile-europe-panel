#!/usr/bin/env python3
"""Refit at each origin and score the next season, so skill is not one split.

The headline test is a single boundary at 2021. A model that happens to suit
that boundary looks better than it is, so this walks the boundary forward:
train on every season up to the origin, predict the season after it, and refit
both parts and the comparator each time.

2024 is excluded because the panel carries no case counts for it.

    python scripts/run_rolling_origin.py
"""

from __future__ import annotations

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
OUT = RESULTS / "hurdle_rolling_origin.csv"
ORIGINS = [2019, 2020, 2021, 2022]
CLIMATE = [c for c in FT.MODEL_F if c.startswith("spring_t2m") or c.startswith("summer_t2m")]
CLIMATE = [c for c in FT.MODEL_F if c in {
    "spring_t2m_mean", "spring_precip_sum", "spring_rh_mean", "spring_wind_mean",
    "summer_t2m_mean", "spring_ndvi_mean", "country_DE", "country_EL", "country_ES",
    "country_HU", "country_IT", "country_RO", "country_TR", "country_AT", "country_BG"}]


def metrics(y: np.ndarray, y_hat: np.ndarray) -> dict[str, float]:
    mu = np.clip(y_hat, 1e-9, None)
    deviance = float(np.mean(2 * (y * np.log(np.clip(y, 1e-9, None) / mu) - (y - mu))))
    budget = max(1, int(np.ceil(len(y) * 0.20)))
    order = np.argsort(-mu)[:budget]
    positive = y > 0
    ranks = pd.Series(mu).rank().to_numpy()
    n_pos, n_neg = int(positive.sum()), int((~positive).sum())
    auc = float((ranks[positive].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)) \
        if n_pos and n_neg else float("nan")
    return {
        "poisson_deviance": deviance,
        "log1p_mae": float(np.mean(np.abs(np.log1p(y) - np.log1p(mu)))),
        "count_mae": float(np.mean(np.abs(y - mu))),
        "capture_20pct": float(y[order].sum() / y.sum()) if y.sum() else float("nan"),
        "auc": auc,
    }


def main() -> int:
    from xgboost import XGBRegressor

    df = F.build()
    rows = []
    for origin in ORIGINS:
        train = df[(df["season"] <= origin) & df["y"].notna()].copy()
        held = df[(df["season"] == origin + 1) & df["y"].notna()].copy()
        if held.empty:
            continue
        presence, size = H.fit(train, FT.MODEL_F)
        pred_f = H.predict_count(presence, size, held)["y_hat"].to_numpy(float)
        climate_p, climate_s = H.fit(train, CLIMATE)
        pred_c = H.predict_count(climate_p, climate_s, held)["y_hat"].to_numpy(float)
        features = [c for c in FT.MODEL_F if c != "const"]
        xgb = XGBRegressor(objective="count:poisson", max_depth=3, learning_rate=0.03,
                           min_child_weight=5, subsample=0.8, colsample_bytree=0.8,
                           n_estimators=400, random_state=20261110)
        xgb.fit(train[features].astype(float), train["y"].astype(float))
        pred_x = np.clip(xgb.predict(held[features].astype(float)), 1e-9, None)
        pred_p = held["cases_lag1"].fillna(0.0).to_numpy(float)
        y = held["y"].to_numpy(float)
        for name, values in (("F", pred_f), ("climate", pred_c),
                             ("xgb", pred_x), ("carry_forward", pred_p)):
            for metric, value in metrics(y, values).items():
                rows.append({"origin": origin, "test_season": origin + 1,
                             "model": name, "metric": metric,
                             "value": round(float(value), 4),
                             "n_rows": int(len(y)), "n_cases": int(y.sum())})
        print(f"origin {origin}: {len(held)} rows, {int(y.sum())} cases")
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    spread = table[table["model"] == "F"].pivot(index="metric", columns="test_season",
                                                values="value")
    print(spread.round(4).to_string())
    print("capture spread:", spread.loc["capture_20pct"].min(),
          "to", spread.loc["capture_20pct"].max())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
