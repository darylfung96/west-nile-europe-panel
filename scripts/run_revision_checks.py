"""Revision checks the review asked for, in one place.

Four numbers that the manuscript was missing, all computed from the frozen fit
so that none of them can drift from the headline model:

1. Coverage sensitivity. The evaluation set drops a country-season when the
   country is absent from the source, which makes eligibility depend on the
   outcome. This scores the same frozen model on the full regional grid for the
   same countries, reading an absent region as a zero. The two readings bracket
   the bias instead of leaving it unstated.
2. Capture across selection budgets, because a single 20% cut is one point on a
   curve and the review is right that it is not threshold-free.
3. Calibration of the hurdle's own presence probability: intercept and slope of
   the logit of observed presence on the logit of the forecast.
4. Predicted against observed totals by country, because a pooled slope can hide
   within-country error.

Run: `make revision-checks`.
"""

from __future__ import annotations

import json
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

OUT = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PANEL = ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv"
ENV = ROOT / "data" / "interim" / "europe" / "environment"
BUDGETS = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40)


def fit_frozen() -> tuple[frame.__dict__, hurdle.FittedPart, hurdle.FittedPart]:
    df = frame.build()
    train = df[df["split"] == "train"]
    presence, size = hurdle.fit(train, F.MODEL_F, F.PART_B)
    return df, presence, size


def headline_test(df: pd.DataFrame) -> pd.DataFrame:
    return df[(df["headline"] == 1) & (df["y"].notna())].copy()


def coverage_grid(df: pd.DataFrame, seasons: tuple[int, ...] | None = None,
                  countries: tuple[str, ...] | None = None) -> pd.DataFrame:
    """Every region of a frame country in the test seasons, with its y.

    A row that the panel marks `not_covered` gets y = 0, which is the
    assumption this sensitivity is measuring. Rows with an unknown count are
    dropped rather than imputed, so the grid never invents a number.
    """
    panel = pd.read_csv(PANEL, low_memory=False)
    panel["season"] = panel["season"].astype(int)
    if seasons is None:
        seasons = tuple(sorted(df.loc[df["split"] == "test", "season"].unique()))
    if countries is None:
        countries = tuple(sorted(df.loc[df["split"] == "test", "country"].unique()))
    countries = list(countries)

    rows = []
    for season in seasons:
        env = pd.read_csv(ENV / f"{season}.csv", low_memory=False)
        env = env.rename(columns={"region": "code"})
        env_cols = set(env.columns)
        static_cols = ["code", "name", "country", "population", "elderly_fraction"]
        static_cols += [c for c in F.CANDIDATES
                        if c in df.columns and c not in env_cols]
        # `elderly_fraction` is both a named static column and a candidate, so
        # dedupe before selecting or the frame carries it twice and the design
        # matrix sees a two-column block where it expects a Series.
        static_cols = list(dict.fromkeys(static_cols))
        static = df[df["split"] == "forecast"][static_cols].drop_duplicates("code")
        grid = static[static["country"].isin(countries)].merge(env, on="code", how="left")
        grid["season"] = season
        lab = panel[panel["season"] == season][["code", "cases_total", "count_status"]]
        grid = grid.merge(lab, on="code", how="left")
        grid = grid[grid["count_status"].ne("no_counts")]
        grid["y"] = pd.to_numeric(grid["cases_total"], errors="coerce").fillna(0.0)
        rows.append(grid)
    out = pd.concat(rows, ignore_index=True)
    # The lag is a model feature, so it has to be the real previous-season count
    # rather than a placeholder: a NaN lag would propagate through the design
    # matrix and blank every prediction in the grid.
    prior = panel[["code", "season", "cases_total"]].copy()
    prior["season"] = prior["season"] + 1
    prior["cases_lag1"] = pd.to_numeric(prior["cases_total"], errors="coerce")
    out = out.merge(prior[["code", "season", "cases_lag1"]], on=["code", "season"],
                    how="left", suffixes=("", "_prior"))
    if "cases_lag1_prior" in out.columns:
        out["cases_lag1"] = out["cases_lag1_prior"]
        out = out.drop(columns=["cases_lag1_prior"])
    out["lag_gap"] = out["cases_lag1"].isna().astype(int)
    out["cases_lag1"] = out["cases_lag1"].fillna(0.0)
    out["first_season"] = 0
    out = out[out["population"].notna() & (out["population"] > 0)]
    return out


def matched_environment(df: pd.DataFrame) -> dict[str, float]:
    """Full model against the same model with the environmental block removed.

    The published full-versus-climate-only contrast changes several things at
    once, so it cannot say whether the environmental block adds information. This
    holds history, population and country terms fixed in both fits and drops only
    the 18 environmental features, which is the comparison the review asks for.
    """
    train = df[df["split"] == "train"]
    test = headline_test(df)
    controls_a = ["cases_lag1", "first_season"]
    full = hurdle.fit(train, F.MODEL_F, F.PART_B)
    bare = hurdle.fit(train, controls_a, ["cases_lag1"])
    y = test["y"].to_numpy(float)
    out = {}
    for name, parts in (("full", full), ("controls_only", bare)):
        pred = hurdle.predict_count(parts[0], parts[1], test)["y_hat"].to_numpy(float)
        out[f"deviance_{name}"] = float(metrics.mean_deviance(y, pred))
        out[f"capture_{name}_20pct"] = float(
            metrics.capture_at(y, pred, 0.20, test["season"]))
        out[f"log1p_{name}"] = float(metrics.log1p_mae(y, pred))
    out["deviance_gain"] = out["deviance_controls_only"] - out["deviance_full"]
    return out


def heldout_2025(df: pd.DataFrame) -> dict[str, float]:
    """Score the frozen model on 2025, which enters no other split."""
    grid = coverage_grid(df, seasons=(2025,))
    presence, size = hurdle.fit(df[df["split"] == "train"], F.MODEL_F, F.PART_B)
    pred = hurdle.predict_count(presence, size, grid)["y_hat"].to_numpy(float)
    y = grid["y"].to_numpy(float)
    return {
        "n": int(len(grid)),
        "positives": int((y > 0).sum()),
        "prevalence": float((y > 0).mean()),
        "deviance": float(metrics.mean_deviance(y, pred)),
        "log1p_mae": float(metrics.log1p_mae(y, pred)),
        "count_mae": float(metrics.count_mae(y, pred)),
        "capture_20pct": float(metrics.capture_at(y, pred, 0.20, grid["season"])),
        "observed_total": float(y.sum()),
        "predicted_total": float(pred.sum()),
    }


def main() -> int:
    df, presence, size = fit_frozen()
    test = headline_test(df)
    p = hurdle.predict(presence, test)
    pred = hurdle.predict_count(presence, size, test)["y_hat"].to_numpy(float)
    y = test["y"].to_numpy(float)

    result: dict[str, object] = {}
    result["n_headline"] = int(len(test))
    result["prevalence_headline"] = float((y > 0).mean())

    # 1. Coverage sensitivity on the wider grid.
    grid = coverage_grid(df)
    grid_p = hurdle.predict(presence, grid)
    grid_pred = hurdle.predict_count(presence, size, grid)["y_hat"].to_numpy(float)
    grid_y = grid["y"].to_numpy(float)
    result["n_grid"] = int(len(grid))
    result["prevalence_grid"] = float((grid_y > 0).mean())
    result["deviance_grid"] = float(metrics.mean_deviance(grid_y, grid_pred))
    result["capture_grid_20pct"] = float(
        metrics.capture_at(grid_y, grid_pred, 0.20, grid["season"]))
    result["auc_grid"] = float(
        metrics.presence_scores((grid_y > 0).astype(float), grid_p)["auc"])
    result["deviance_headline"] = float(metrics.mean_deviance(y, pred))
    result["capture_headline_20pct"] = float(
        metrics.capture_at(y, pred, 0.20, test["season"]))

    # 2. Capture across budgets, headline set.
    result["capture_curve"] = {
        f"{int(round(b * 100))}": float(metrics.capture_at(y, pred, b, test["season"]))
        for b in BUDGETS
    }

    # 3. Presence calibration, using the hurdle's own probability.
    pv = np.clip(p, 1e-6, 1 - 1e-6)
    obs = (y > 0).astype(float)
    logit_obs = np.log(pv / (1 - pv))
    logit_obs_y = np.where(obs > 0, 1.0, 0.0)
    # Calibration slope: the coefficient on the forecast logit in a logistic
    # regression of observed presence. A linear probability model would report a
    # different number and is not the standard quantity.
    import statsmodels.api as sm
    Xc = sm.add_constant(logit_obs)
    calib = sm.Logit(logit_obs_y, Xc).fit(disp=0)
    result["calibration_intercept_presence"] = float(calib.params[0])
    result["calibration_slope_presence"] = float(calib.params[1])
    # Reliability by decile of the forecast probability.
    bins = pd.qcut(pd.Series(pv), 10, labels=False, duplicates="drop")
    curve = (pd.DataFrame({"bin": bins, "p": pv, "y": logit_obs_y})
             .groupby("bin").agg(predicted=("p", "mean"), observed=("y", "mean"),
                                 n=("y", "size")).reset_index())
    result["reliability"] = curve.round(4).to_dict(orient="records")

    # 5. Matched environmental comparison and a 2025 held-out season.
    result["matched_environment"] = matched_environment(df)
    result["heldout_2025"] = heldout_2025(df)

    # 6. Performance by season, and a country-block bootstrap.
    by_season = {}
    for season in (2022, 2023):
        m = (test["season"] == season).to_numpy()
        by_season[str(int(season))] = {
            "n": int(m.sum()),
            "positives": int((y[m] > 0).sum()),
            "deviance": float(metrics.mean_deviance(y[m], pred[m])),
            "log1p_mae": float(metrics.log1p_mae(y[m], pred[m])),
            "count_mae": float(metrics.count_mae(y[m], pred[m])),
            "capture_20pct": float(metrics.capture_at(y[m], pred[m], 0.20,
                                                      test.loc[m, "season"])),
        }
    result["by_season"] = by_season

    # Country-block bootstrap: resample the eight countries, not the regions, so
    # the interval carries the between-country variation the region bootstrap
    # cannot see. Eight clusters is few, so the interval is wide by construction.
    rng = np.random.default_rng(20261110)
    blocks = {}
    for c, idx in test.groupby("country").indices.items():
        blocks[c] = idx
    keys = list(blocks)
    dev_draws, cap_draws = [], []
    for _ in range(1000):
        pick = rng.choice(keys, size=len(keys), replace=True)
        idx = np.concatenate([blocks[k] for k in pick])
        yy, pp = y[idx], pred[idx]
        if yy.sum() <= 0:
            continue
        dev_draws.append(metrics.mean_deviance(yy, pp))
        seasons = test["season"].to_numpy()[idx]
        cap_draws.append(metrics.capture_at(yy, pp, 0.20, pd.Series(seasons)))
    result["country_block"] = {
        "deviance_lo": float(np.percentile(dev_draws, 2.5)),
        "deviance_hi": float(np.percentile(dev_draws, 97.5)),
        "capture_lo": float(np.nanpercentile(cap_draws, 2.5)),
        "capture_hi": float(np.nanpercentile(cap_draws, 97.5)),
        "draws": len(dev_draws),
    }

    # 7. The roster frame: every frame country is scored in both seasons whether
    # or not it appears in that season's source, so eligibility no longer depends
    # on the outcome. This is the correction section 4.1 says it does not make.
    roster = tuple(sorted(df.loc[df["split"] == "train", "country"].unique()))
    rg = coverage_grid(df, seasons=(2022, 2023), countries=roster)
    rg_pred = hurdle.predict_count(presence, size, rg)["y_hat"].to_numpy(float)
    rg_y = rg["y"].to_numpy(float)
    result["roster_frame"] = {
        "n": int(len(rg)),
        "positives": int((rg_y > 0).sum()),
        "countries": len(roster),
        "prevalence": float((rg_y > 0).mean()),
        "deviance": float(metrics.mean_deviance(rg_y, rg_pred)),
        "capture_20pct": float(metrics.capture_at(rg_y, rg_pred, 0.20, rg["season"])),
    }

    # The rows section 4.1 sets aside: France, Croatia and Slovakia.
    spare = df[(df["split"] == "test") & (df["y"].notna())
               & (df["country"].isin(["FR", "HR", "SK"]))]
    spare_pred = hurdle.predict_count(presence, size, spare)["y_hat"].to_numpy(float)
    spare_y = spare["y"].to_numpy(float)
    result["unscored"] = {
        "n": int(len(spare)),
        "positives": int((spare_y > 0).sum()),
        "cases": float(spare_y.sum()),
        "deviance": float(metrics.mean_deviance(spare_y, spare_pred)),
        "capture_20pct": float(metrics.capture_at(spare_y, spare_pred, 0.20, spare["season"])),
        "predicted_total": float(spare_pred.sum()),
    }

    # 4. Predicted against observed totals by country.
    by = (pd.DataFrame({"country": test["country"].to_numpy(), "y": y, "pred": pred})
          .groupby("country").agg(observed=("y", "sum"), predicted=("pred", "sum"),
                                  rows=("y", "size")).reset_index())
    by["ratio"] = (by["predicted"] / by["observed"]).round(4)
    result["totals_by_country"] = by.round(2).to_dict(orient="records")
    result["totals_all"] = {
        "observed": float(y.sum()),
        "predicted": float(pred.sum()),
        "shortfall_pct": float(100 * (1 - pred.sum() / y.sum())),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "revision_checks.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"wrote {path}")
    for key in ("n_headline", "prevalence_headline", "n_grid", "prevalence_grid",
                "deviance_headline", "deviance_grid", "capture_headline_20pct",
                "capture_grid_20pct", "calibration_intercept_presence",
                "calibration_slope_presence", "totals_all"):
        print(f"  {key}: {result[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
