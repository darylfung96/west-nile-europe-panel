"""Score stage (G3, G4): metrics for every model and baseline on frozen rows.

Loads the artefact written by `run_fit.py` and refuses to run when the frame has
changed, so the 2022-2023 read happens once.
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
from wnv.models import frame, hurdle, metrics

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
OUT = EUROPE / "results" / "count-model"
FRAME = EUROPE / "model_frame.csv"
FIT = EUROPE / "hurdle_fit.pkl"

VIEWS = {
    "all": lambda d: d,
    "IT_EL": lambda d: d[d["country"].isin(["IT", "EL"])],
    "no_DE": lambda d: d[d["country"] != "DE"],
}


def load() -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(FRAME, low_memory=False)
    with FIT.open("rb") as fh:
        payload = pickle.load(fh)
    current = frame.data_hash(df)
    if payload["data_hash"] != current:
        print(f"frame changed ({payload['data_hash']} -> {current}); refit first",
              file=sys.stderr)
        raise SystemExit(3)
    return df, payload


def baseline_frames(df: pd.DataFrame, train: pd.DataFrame) -> dict[str, pd.Series]:
    """The three baselines that need no fit."""
    out: dict[str, pd.Series] = {}

    country_mean = train.groupby("country")["y"].mean()
    pooled = float(train["y"].mean())
    out["country_mean"] = df["country"].map(country_mean).fillna(pooled)

    rate = train.groupby("country").apply(
        lambda g: g["y"].sum() / g["population"].sum() if g["population"].sum() else 0.0,
        include_groups=False,
    )
    out["rate_x_pop"] = df["country"].map(rate).fillna(pooled) * df["population"]

    out["carry_forward"] = df["cases_lag1"].astype(float)
    return out


def main() -> int:
    df, payload = load()
    test = df[df["headline"] == 1].copy()
    train = df[df["split"] == "train"].copy()

    predictions: dict[str, pd.Series] = {}
    for name, parts in payload["models"].items():
        predictions[name] = hurdle.predict_count(parts["presence"], parts["size"], test)["y_hat"]
    predictions.update(baseline_frames(test, train))

    xgb = payload["xgb"]
    predictions["xgb"] = pd.Series(
        xgb["model"].predict(test[xgb["columns"]].astype(float)), index=test.index)

    rows = []
    for model, pred in predictions.items():
        for view, selector in VIEWS.items():
            block = test.loc[selector(test).index]
            y = block["y"].to_numpy(dtype=float)
            mu = np.asarray(pred.loc[block.index], dtype=float)
            for year in ("all", 2022, 2023):
                if year == "all":
                    mask = np.ones(len(block), dtype=bool)
                    n = len(block)
                else:
                    mask = (block["season"] == year).to_numpy()
                    n = int(mask.sum())
                if n == 0:
                    continue
                yy, mm = y[mask], mu[mask]
                rows.append({"model": model, "variant": "F" if model in {"F", "climate", "xgb"} else "baseline",
                             "metric": "poisson_deviance", "view": view, "year": str(year),
                             "value": metrics.mean_deviance(yy, mm), "n": n})
                rows.append({"model": model, "variant": "F" if model in {"F", "climate", "xgb"} else "baseline",
                             "metric": "log1p_mae", "view": view, "year": str(year),
                             "value": metrics.log1p_mae(yy, mm), "n": n})
                rows.append({"model": model, "variant": "F" if model in {"F", "climate", "xgb"} else "baseline",
                             "metric": "count_mae", "view": view, "year": str(year),
                             "value": metrics.count_mae(yy, mm), "n": n})
                rows.append({"model": model, "variant": "F" if model in {"F", "climate", "xgb"} else "baseline",
                             "metric": "capture_20pct", "view": view, "year": str(year),
                             "value": metrics.capture_at(yy, mm, 0.2, block["season"].to_numpy()[mask]),
                             "n": n})

    # Presence metrics for every model. The two hurdle variants emit a fitted
    # probability directly; the other four emit one expected count, from which a
    # Poisson probability of at least one case follows as 1 - exp(-mu). Both
    # forms are stored under the same names so Table 3 can print one column.
    probabilities = {}
    for name in ("F", "climate"):
        probabilities[name] = pd.Series(
            hurdle.predict(payload["models"][name]["presence"], test), index=test.index)
    for name in ("xgb", "carry_forward", "rate_x_pop", "country_mean"):
        mu = predictions[name].loc[test.index].to_numpy(float)
        probabilities[name] = pd.Series(1.0 - np.exp(-np.clip(mu, 0.0, None)),
                                        index=test.index)
    # The F1 cut-off is the training prevalence, fixed before the test seasons
    # are looked at. Choosing it on the scored rows would be a peek, and the
    # gap between the two is 0.001, so nothing is lost by taking the honest one.
    train_prevalence = float((train["y"].to_numpy() > 0).mean())
    rows.append({"model": "none", "variant": "floor", "metric": "majority_accuracy",
                 "view": "all", "year": "all",
                 "value": metrics.majority_accuracy((test["y"].to_numpy() > 0).astype(int)),
                 "n": len(test)})
    for name, p in probabilities.items():
        for view, selector in VIEWS.items():
            block = test.loc[selector(test).index]
            scores = metrics.presence_scores(
                (block["y"].to_numpy() > 0).astype(int),
                p.loc[block.index].to_numpy(), threshold=train_prevalence)
            for metric, value in scores.items():
                rows.append({"model": name,
                             "variant": "F" if name in {"F", "climate", "xgb"} else "baseline",
                             "metric": metric, "view": view,
                             "year": "all", "value": value, "n": len(block)})

    # Presence-scale calibration slope on the same country-season means, so the
    # probability scale has a calibration statistic of its own.
    for name, p in probabilities.items():
        grouped = pd.DataFrame({
            "observed": (test["y"].to_numpy() > 0).astype(float),
            "p": p.loc[test.index].to_numpy(float),
            "g": test["country"].astype(str) + "-" + test["season"].astype(str),
        })
        means = grouped.groupby("g")[["observed", "p"]].mean().dropna()
        slope = (float(np.polyfit(means["p"], means["observed"], 1)[0])
                 if len(means) >= 3 and means["p"].std() > 0 else float("nan"))
        rows.append({"model": name,
                     "variant": "F" if name in {"F", "climate", "xgb"} else "baseline",
                     "metric": "presence_calibration_slope", "view": "all", "year": "all",
                     "value": slope, "n": len(test)})

    # Calibration slope on country-year means.
    for model, pred in predictions.items():
        rows.append({"model": model, "variant": "F" if model in {"F", "climate", "xgb"} else "baseline",
                     "metric": "calibration_slope", "view": "all", "year": "all",
                     "value": metrics.calibration_slope(
                         test["y"].to_numpy(float), pred.loc[test.index].to_numpy(float),
                         test["country"].astype(str) + "-" + test["season"].astype(str)),
                     "n": len(test)})

    # DE share of deviance, for the headline model only.
    f_pred = np.asarray(predictions["F"].loc[test.index], dtype=float)
    de = (test["country"] == "DE").to_numpy()
    rows.append({"model": "F", "variant": "F", "metric": "DE_deviance_share", "view": "all",
                 "year": "all", "value": metrics.deviance_share(test["y"].to_numpy(float), f_pred, de),
                 "n": len(test)})

    table = pd.DataFrame(rows)
    # Provenance columns, so a stale table is detectable from the file itself:
    # `data_hash` says which rows, `code_hash` says which arithmetic.
    dh, ch = frame.data_hash(df), frame.code_hash()
    if not dh or not ch:
        print("refusing to write metrics without provenance hashes", file=sys.stderr)
        raise SystemExit(4)
    table["data_hash"] = dh
    table["code_hash"] = ch
    table.to_csv(OUT / "hurdle_metrics.csv", index=False)

    # The hurdle emits its own presence probability, and the calibration panel
    # has to plot that rather than a Poisson recode of the mean. A recode is a
    # different quantity, so carrying `p_hat` here keeps the figure honest.
    presence_hat = hurdle.predict_count(payload["models"]["F"]["presence"],
                                        payload["models"]["F"]["size"], test)["p_hat"]

    frames = []
    for model, pred in predictions.items():
        block = test[["code", "season", "country", "split", "y"]].copy()
        block["model"] = model
        block["y_hat"] = np.asarray(pred.loc[test.index], dtype=float)
        block["p_hat"] = (np.asarray(presence_hat.loc[test.index], dtype=float)
                          if model in {"F", "F_no_offset"} else np.nan)
        frames.append(block)
    preds = pd.concat(frames, ignore_index=True).rename(columns={"y": "y_obs"})
    preds.to_csv(OUT / "hurdle_predictions.csv", index=False)

    # Forecast rows for 2024, headline model only.
    forecast = df[df["split"] == "forecast"].copy()
    if len(forecast):
        fc = hurdle.predict_count(payload["models"]["F"]["presence"],
                                  payload["models"]["F"]["size"], forecast)
        fc.insert(0, "code", forecast["code"].to_numpy())
        fc.insert(1, "season", forecast["season"].to_numpy())
        fc.insert(2, "country", forecast["country"].to_numpy())
        fc.to_csv(OUT / "hurdle_forecast_2024.csv", index=False)

    print(f"scored  {len(test):,} headline rows -> {OUT.relative_to(ROOT)}")
    head = table[(table.view == "all") & (table.year == "all")]
    for model in ("F", "climate", "xgb", "carry_forward"):
        row = head[(head.model == model) & (head.metric == "poisson_deviance")]
        log = head[(head.model == model) & (head.metric == "log1p_mae")]
        if len(row):
            print(f"  {model:15s} deviance {row.value.iloc[0]:8.3f}   log1p_mae {log.value.iloc[0]:.3f}")
    de_share = head[head.metric == "DE_deviance_share"]
    if len(de_share):
        print(f"  DE share of deviance: {de_share.value.iloc[0]:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
