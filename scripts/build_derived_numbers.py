#!/usr/bin/env python3
"""Compute the derived quantities the manuscript quotes, and write them with provenance.

These are not metric rows in the fixture: a prevalence, a correlation, an oracle
rescale and the three recalibration scales are computed from the frame and the
fitted model. The Limitations section rests on them, so they get a generator
rather than a hand-typed list, and `tests/test_numbers.py` reads the output.

    python scripts/build_derived_numbers.py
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
warnings.filterwarnings("ignore", category=RuntimeWarning)

OUT = ROOT / "papers" / "paper-1-data-panel" / "derived_numbers.csv"


def rows() -> list[dict]:
    df = frame.build()
    train = df[df["split"] == "train"]
    test = df[(df["headline"] == 1) & (df["y"].notna())]
    y = test["y"].to_numpy(float)

    out: list[dict] = []

    def add(name: str, value: float, formula: str, source: str) -> None:
        out.append({"name": name, "value": float(value), "formula": formula, "source": source})

    add("train_prevalence", (train["y"] > 0).mean(),
        "positive training rows / all training rows", "frame, split == train")
    add("test_prevalence", (test["y"] > 0).mean(),
        "positive headline rows / all headline rows", "frame, headline == 1")

    presence, size = hurdle.fit(train, F.MODEL_F)
    pred = hurdle.predict_count(presence, size, test)["y_hat"].to_numpy(float)
    add("mean_predicted_count", pred.mean(), "mean y_hat over headline rows", "hurdle fit")
    add("mean_observed_count", y.mean(), "mean y over headline rows", "headline rows")
    add("oracle_scale", y.sum() / pred.sum(),
        "sum(y) / sum(y_hat)", "headline rows, unavailable in practice")

    scaled = pred * (y.sum() / pred.sum())
    add("oracle_deviance", metrics.mean_deviance(y, scaled),
        "Poisson deviance after rescaling by the oracle scale", "headline rows")
    add("oracle_log1p_mae", metrics.log1p_mae(y, scaled),
        "log1p MAE after rescaling", "headline rows")
    add("oracle_count_mae", metrics.count_mae(y, scaled),
        "count MAE after rescaling", "headline rows")

    for label, window in (("2020_21", train["season"] >= 2020),
                          ("2018_19", train["season"].between(2018, 2019)),
                          ("2016_17", train["season"] <= 2017)):
        inner_cal = train[window]
        inner_tr = train[~window]
        p_in, s_in = hurdle.fit(inner_tr, F.MODEL_F)
        cal = hurdle.predict_count(p_in, s_in, inner_cal)["y_hat"].to_numpy(float)
        add(f"recal_scale_{label}", inner_cal["y"].to_numpy(float).sum() / cal.sum(),
            "sum(y) / sum(y_hat) on the held-aside window",
            f"fit on the complement, calibrate on {label}")

    # The worked deviance row, so the arithmetic printed in the Methods is
    # computed here rather than typed there. One row cannot show the mean, so
    # both the row's own terms and the total are recorded.
    row = test[test["code"] == "ITH36"]
    if len(row):
        position = test.index.get_loc(row.index[0])
        y_row = float(y[position])
        yhat_row = float(pred[position])
        first = y_row * np.log(y_row / yhat_row)
        second = y_row - yhat_row
        add("worked_row_y", y_row, "observed count for ITH36 in 2022", "headline rows")
        add("worked_row_yhat", yhat_row, "predicted count for the same row", "hurdle fit")
        add("worked_row_log_ratio", np.log(y_row / yhat_row),
            "log(y / y_hat)", "worked row")
        add("worked_row_first_term", first, "y * log(y / y_hat)", "worked row")
        add("worked_row_second_term", second, "y - y_hat", "worked row")
        add("worked_row_deviance", 2.0 * (first - second),
            "2 * (first - second)", "worked row")
        add("worked_row_total_deviance",
            metrics.mean_deviance(y, pred) * len(y),
            "mean deviance * number of rows", "headline rows")
        add("worked_row_share_of_total",
            2.0 * (first - second) / (metrics.mean_deviance(y, pred) * len(y)),
            "row deviance / total deviance", "worked row against all rows")

    # F1 and the calibration deciles the paper quotes, computed here so the
    # number guard can find them. The cut-off is the training prevalence.
    from wnv.models import metrics as M
    present = (test["y"].to_numpy(float) > 0).astype(int)
    probs = hurdle.predict(presence, test)
    cut = float((train["y"].to_numpy(float) > 0).mean())
    add("train_base_rate", cut, "positive training rows / training rows", "frame, split == train")
    add("majority_accuracy", M.majority_accuracy(present),
        "share of the more common presence class", "headline rows")
    add("f1_hurdle_at_base_rate", M.f1_at(present, probs, cut),
        "F1 with a positive call at or above the training prevalence", "hurdle fit")
    called = probs >= cut
    add("f1_flagged_rows", int(called.sum()), "rows the base-rate rule flags", "hurdle fit")
    add("f1_precision", int((called & (present == 1)).sum()) / max(int(called.sum()), 1),
        "true positives / flagged rows", "hurdle fit")
    add("f1_recall", int((called & (present == 1)).sum()) / int(present.sum()),
        "true positives / positive rows", "hurdle fit")
    add("f1_at_half", M.f1_at(present, probs, 0.5),
        "F1 with a positive call at or above 0.5", "hurdle fit")
    decile = pd.qcut(probs, 10, labels=False, duplicates="drop")
    by_decile = (pd.DataFrame({"p": probs, "y": present, "d": decile})
                 .groupby("d")[["p", "y"]].mean())
    add("calibration_top_decile_predicted", by_decile["p"].iloc[-1],
        "mean predicted probability in the highest decile", "hurdle fit")
    add("calibration_top_decile_observed", by_decile["y"].iloc[-1],
        "observed presence share in the same decile", "headline rows")

    wet = train["summer_wet_fraction"].to_numpy(float)
    water = train["lc_water_fraction"].to_numpy(float)
    ok = np.isfinite(wet) & np.isfinite(water)
    add("water_pair_pearson", float(np.corrcoef(wet[ok], water[ok])[0, 1]),
        "Pearson correlation of summer wet fraction and mapped water",
        "training rows")
    from scipy.stats import spearmanr
    add("water_pair_spearman", float(spearmanr(wet[ok], water[ok]).statistic),
        "Spearman correlation of the same pair", "training rows")

    return out


def main() -> int:
    table = pd.DataFrame(rows())
    table["value"] = table["value"].round(6)
    # Merge rather than replace. `derived_numbers.csv` is shared with
    # `build_review_derived.py`, which owns a different set of rows; writing the
    # whole file from one producer silently deletes the other's provenance.
    if OUT.exists():
        existing = pd.read_csv(OUT)
        kept = existing[~existing["name"].isin(table["name"])]
        merged = pd.concat([kept, table], ignore_index=True)
    else:
        merged = table
    merged = merged.sort_values("name", kind="stable").reset_index(drop=True)
    merged.to_csv(OUT, index=False, float_format="%.6f")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(merged)} rows, {len(table)} from this script)")
    for row in table.itertuples():
        print(f"  {row.name:<26} {row.value:>10.4f}  {row.formula[:52]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
