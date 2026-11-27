"""Region-clustered paired bootstrap for the metric differences.

The unit is the region, not the row: a region contributing 2 seasons is one
unit, and its two rows move together. Resampling rows instead would treat the
same region's 2022 and 2023 as independent and shrink every interval.

The comparison is paired — both models are scored on the same resampled regions
in each draw — because the question is "which model is better on this panel",
not "how variable is each model".

Run: `make bootstrap`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import metrics  # noqa: E402

PREDICTIONS = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_predictions.csv"
OUT = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_ci.csv"

SEED = 20261110
RESAMPLES = 1000
K = 0.20
METRICS = ["poisson_deviance", "log1p_mae", "count_mae", "capture_20pct"]
COMPARE = [("F", "xgb"), ("F", "carry_forward"), ("F", "climate"),
           ("F", "rate_x_pop"), ("F", "country_mean")]


def load() -> pd.DataFrame:
    df = pd.read_csv(PREDICTIONS)
    for column in ("code", "season", "model", "y_obs", "y_hat"):
        if column not in df.columns:
            raise SystemExit(f"predictions file lacks {column!r}; re-run `make hurdle-score`")
    return df


def wide(df: pd.DataFrame) -> pd.DataFrame:
    """One row per region-season, one column per model, so pairs stay aligned."""
    wide_df = df.pivot_table(index=["code", "season"], columns="model",
                             values="y_hat", aggfunc="first")
    truth = df.groupby(["code", "season"])["y_obs"].first()
    return wide_df.join(truth, how="inner")


# Fixed per-season row budgets, set from the design frame. A draw resamples
# regions with replacement, so each season's row count varies between draws and a
# k% rule would select a different number of rows each time. That mixes the
# sampling variability we want with a moving denominator we do not.
BUDGET = {2022: 145, 2023: 138}


def score(y: np.ndarray, mu: np.ndarray, season: np.ndarray, metric: str) -> float:
    if metric == "poisson_deviance":
        return metrics.mean_deviance(y, mu)
    if metric == "log1p_mae":
        return metrics.log1p_mae(y, mu)
    if metric == "count_mae":
        return metrics.count_mae(y, mu)
    if metric == "capture_20pct":
        return metrics.capture_at(y, mu, K, season, budget=BUDGET)
    raise KeyError(metric)


def bootstrap(frame: pd.DataFrame, rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    """Percentile intervals over region bootstrap draws, paired by region.

    Returns the level table and the per-draw matrix. The matrix is what makes a
    paired difference honest: the two models are scored on the *same* resampled
    regions in a given draw, so the difference is computed inside the draw. Taking
    ``estimate_a - upper_b`` instead would discard the pairing and widen every
    interval, which is the defect this return value exists to prevent.
    """
    regions = frame.index.get_level_values("code").unique().to_numpy()
    by_region = {code: frame.xs(code, level="code") for code in regions}
    models = [c for c in frame.columns if c != "y_obs"]

    point = {m: {metric: score(frame["y_obs"].to_numpy(float),
                               frame[m].to_numpy(float),
                               frame.index.get_level_values("season").to_numpy(),
                               metric) for metric in METRICS} for m in models}

    draws = {m: {metric: [] for metric in METRICS} for m in models}
    for _ in range(RESAMPLES):
        pick = rng.choice(regions, size=len(regions), replace=True)
        block = pd.concat([by_region[c] for c in pick])
        y = block["y_obs"].to_numpy(float)
        season = block.index.get_level_values("season").to_numpy()
        for m in models:
            mu = block[m].to_numpy(float)
            for metric in METRICS:
                draws[m][metric].append(score(y, mu, season, metric))

    rows = []
    per_draw: dict[tuple[str, str], np.ndarray] = {}
    for m in models:
        for metric in METRICS:
            values = np.asarray(draws[m][metric], dtype=float)
            per_draw[(m, metric)] = values
            values = values[np.isfinite(values)]
            rows.append({
                "model": m, "metric": metric,
                "estimate": point[m][metric],
                "lo": float(np.percentile(values, 2.5)),
                "hi": float(np.percentile(values, 97.5)),
                "n_regions": len(regions),
                "n_rows": len(frame),
                "resamples": RESAMPLES,
                "seed": SEED,
            })
    return pd.DataFrame(rows), per_draw


def differences(ci: pd.DataFrame, per_draw: dict) -> pd.DataFrame:
    """Paired differences, taken inside each draw so the pairing survives."""
    out = []
    for left, right in COMPARE:
        for metric in METRICS:
            a = ci[(ci["model"] == left) & (ci["metric"] == metric)]
            b = ci[(ci["model"] == right) & (ci["metric"] == metric)]
            if a.empty or b.empty:
                continue
            delta = per_draw[(left, metric)] - per_draw[(right, metric)]
            delta = delta[np.isfinite(delta)]
            out.append({
                "contrast": f"{left} - {right}", "metric": metric,
                "estimate": float(a["estimate"].iloc[0]) - float(b["estimate"].iloc[0]),
                "lo": float(np.percentile(delta, 2.5)),
                "hi": float(np.percentile(delta, 97.5)),
                "share_below_zero": float(np.mean(delta < 0)),
                "n_regions": int(a["n_regions"].iloc[0]),
                "resamples": RESAMPLES, "seed": SEED,
            })
    return pd.DataFrame(out)


def main() -> int:
    df = load()
    frame = wide(df)
    rng = np.random.default_rng(SEED)
    ci, per_draw = bootstrap(frame, rng)
    diff = differences(ci, per_draw)
    both = pd.concat([ci.assign(kind="level"), diff.assign(kind="difference")],
                     ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    both.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(both)} rows, "
          f"{ci['n_regions'].iloc[0]} regions, {RESAMPLES} resamples)")
    for row in diff[diff["metric"].isin(["poisson_deviance", "log1p_mae", "capture_20pct"])] \
            .itertuples():
        print(f"  {row.contrast:<20} {row.metric:<18} {row.estimate:+.4f} "
              f"[{row.lo:+.4f}, {row.hi:+.4f}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
