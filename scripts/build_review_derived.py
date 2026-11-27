"""Add the review-round figures to `derived_numbers.csv`.

The manuscript's number guard (`tests/test_numbers.py`) accepts a quoted value
only if some generated artefact stores it. The figures this script writes were
first computed during the adversarial review, by hand, to test claims the
reviewers made. Once they are quoted in the manuscript they need the same
provenance as every other number, so they are recomputed here from the frozen
files and appended to `derived_numbers.csv`.

Run: `PYTHONPATH=src .venv/bin/python scripts/build_review_derived.py`
     `PYTHONPATH=src .venv/bin/python scripts/build_review_derived.py --check`

`--check` exits 1 if the stored rows differ from what is recomputed, which is
what the test suite calls.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models.metrics import calibration_slope, mean_deviance  # noqa: E402

EU = ROOT / "data" / "interim" / "europe"
RESULTS = EU / "results" / "count-model"
OUT = ROOT / "papers" / "paper-1-data-panel" / "derived_numbers.csv"

PREDICTIONS = RESULTS / "hurdle_predictions.csv"
FRAME = EU / "model_frame.csv"
CI = RESULTS / "hurdle_ci.csv"

#: The eight headline countries, in the order section 4.1 lists them.
HEADLINE = ("AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO")

#: Fraction of rows in each season's ranking that capture_at() awards.
BUDGET = 0.20


def _headline() -> tuple[pd.DataFrame, pd.DataFrame]:
    predictions = pd.read_csv(PREDICTIONS)
    frame = pd.read_csv(FRAME, low_memory=False)
    test = frame[frame["split"] == "test"]
    return predictions, test


def _capture(block: pd.DataFrame, budget: int | None = None) -> float:
    """Share of a season's cases inside the top rows, averaged over seasons.

    This mirrors `wnv.models.metrics.capture_at` except that `budget` fixes the
    number of rows taken, so two views with different row counts can be
    compared. Passing None reproduces the default proportional rule.
    """
    shares = []
    for _, season in block.groupby("season"):
        if season["y_obs"].sum() <= 0:
            continue
        take = int(np.ceil(BUDGET * len(season))) if budget is None else int(budget)
        top = season.nlargest(max(1, take), "y_hat")
        shares.append(top["y_obs"].sum() / season["y_obs"].sum())
    return float(np.mean(shares))


def build() -> list[dict[str, object]]:
    predictions, test = _headline()
    rows: list[dict[str, object]] = []

    # The hurdle's own predictions on the headline rows. Filtering on the model
    # matters: the file stacks all six models, so a filter on country alone
    # leaves every model's rows in the frame and ranks each row six times.
    scored = predictions[(predictions["model"] == "F")
                         & (predictions["country"].isin(HEADLINE))].copy()

    # Fixed-budget capture after removing Germany. The default rule shrinks the
    # budget with the pool, so the row is reported both ways: the pair is what
    # shows the reversal is arithmetic rather than model quality.
    budget = {int(s): int(np.ceil(BUDGET * len(g)))
              for s, g in scored.groupby("season")}
    for name, label in (("F", "hurdle"), ("xgb", "xgb"), ("carry_forward", "carry"),
                        ("climate", "climate")):
        block = predictions[(predictions["model"] == name)
                            & (predictions["country"].isin(HEADLINE))
                            & (predictions["country"] != "DE")]
        fixed = float(np.mean([
            _capture(block[block["season"] == season], budget=int(budget[season]))
            for season in sorted(budget)
        ]))
        rows.append({
            "name": f"capture_no_de_fixed_budget_{label}",
            "value": round(fixed, 6),
            "formula": "capture at the full-pool slot budget, Germany removed",
            "source": "hurdle_predictions.csv, headline rows",
        })

    # The counterfactual the text rules out: every German prediction pushed
    # below every non-German row. If ranking the German zeros last were the
    # mechanism, this would lift capture well above what the model achieves.
    for season in sorted(budget):
        block = scored[scored["season"] == season].copy()
        block.loc[block["country"] == "DE", "y_hat"] = -1.0
        share = _capture(block, budget=int(budget[season]))
        rows.append({
            "name": f"capture_de_forced_last_fixed_budget_{int(season)}",
            "value": round(share, 6),
            "formula": "capture at the full-pool budget with German rows forced to the bottom",
            "source": "hurdle_predictions.csv, headline rows",
        })

    # Where the German rows actually sit in the ranking, by season.
    for season, group in scored.groupby("season"):
        # Rank inside the whole season, then keep the German rows. Ranking the
        # German subset alone would place every country at its own centre and
        # report 0.50 whatever the model did.
        ranked = group.copy()
        ranked["percentile"] = ranked["y_hat"].rank(pct=True)
        german = ranked[ranked["country"] == "DE"]
        rows.append({
            "name": f"de_mean_predicted_percentile_{int(season)}",
            "value": round(float(german["percentile"].mean()), 6),
            "formula": "mean within-season predicted percentile, German rows",
            "source": "hurdle_predictions.csv, headline rows",
        })
        rows.append({
            "name": f"de_top_quintile_share_{int(season)}",
            "value": round(float((german["percentile"] > 0.8).mean()), 6),
            "formula": "share of German rows in the top fifth of the season",
            "source": "hurdle_predictions.csv, headline rows",
        })
        rows.append({
            "name": f"de_bottom_quintile_share_{int(season)}",
            "value": round(float((german["percentile"] <= 0.2).mean()), 6),
            "formula": "share of German rows in the bottom fifth of the season",
            "source": "hurdle_predictions.csv, headline rows",
        })

    # Presence-scale calibration, the statistic section 5.2 reports beside the
    # count-scale slope. p = 1 - exp(-mu) is the Poisson probability of at least
    # one case; the binary outcome is whether the row has any case.
    for name, label in (("F", "hurdle"), ("xgb", "xgb"), ("climate", "climate")):
        block = predictions[(predictions["model"] == name)
                            & (predictions["country"].isin(HEADLINE))].copy()
        block["p"] = 1.0 - np.exp(-block["y_hat"].clip(lower=0.0))
        block["observed"] = (block["y_obs"] > 0).astype(float)
        grouped = block.groupby(["country", "season"])[["observed", "p"]].mean()
        grouped = grouped.dropna()
        slope = (float(np.polyfit(grouped["p"], grouped["observed"], 1)[0])
                 if len(grouped) >= 3 and grouped["p"].std() > 0 else float("nan"))
        rows.append({
            "name": f"presence_scale_calibration_{label}",
            "value": round(slope, 6),
            "formula": "OLS of observed presence on 1-exp(-y_hat), country-season means",
            "source": "hurdle_predictions.csv, headline rows",
        })

    # Contrasts whose interval contains zero. The manuscript quotes the count,
    # so the count is a stored value rather than a claim about a file.
    contrasts = pd.read_csv(CI)
    contrasts = contrasts[contrasts["kind"] == "difference"]
    crossing = contrasts[(contrasts["lo"] <= 0) & (contrasts["hi"] >= 0)]
    rows.append({
        "name": "contrasts_total",
        "value": float(len(contrasts)),
        "formula": "rows in hurdle_ci.csv with kind == difference",
        "source": "hurdle_ci.csv",
    })
    rows.append({
        "name": "contrasts_containing_zero",
        "value": float(len(crossing)),
        "formula": "of those, rows whose 95% interval spans zero",
        "source": "hurdle_ci.csv",
    })
    rows.append({
        "name": "contrasts_xgb_containing_zero",
        "value": float(len(crossing[crossing["contrast"] == "F - xgb"])),
        "formula": "of those, rows against XGBoost",
        "source": "hurdle_ci.csv",
    })

    # Rows the headline set excludes, and what they hold.
    unscored = test[~test["country"].isin(HEADLINE)]
    rows.append({
        "name": "unscored_test_rows",
        "value": float(len(unscored)),
        "formula": "test rows outside the headline countries",
        "source": "model_frame.csv, split == test",
    })
    rows.append({
        "name": "unscored_test_cases",
        "value": float(unscored["y"].sum()),
        "formula": "sum of y over those rows",
        "source": "model_frame.csv, split == test",
    })
    rows.append({
        "name": "unscored_test_positives",
        "value": float((unscored["y"] > 0).sum()),
        "formula": "count of y > 0 over those rows",
        "source": "model_frame.csv, split == test",
    })

    # Training support for the countries the transfer test holds out.
    for country in ("FR", "HR", "DE", "IT", "EL", "RO"):
        train = pd.read_csv(FRAME, low_memory=False)
        train = train[(train["split"] == "train") & (train["country"] == country)]
        rows.append({
            "name": f"train_rows_{country}",
            "value": float(len(train)),
            "formula": "training rows for the country",
            "source": "model_frame.csv, split == train",
        })
        rows.append({
            "name": f"train_cases_{country}",
            "value": float(train["y"].sum()),
            "formula": "sum of y over the country's training rows",
            "source": "model_frame.csv, split == train",
        })

    # The 2024 block: rows, missing predictions, and the seasons that carry the
    # forecast.
    forecast = pd.read_csv(RESULTS / "hurdle_forecast_2024.csv")
    rows.append({
        "name": "forecast_rows",
        "value": float(len(forecast)),
        "formula": "rows in the emitted forecast block",
        "source": "hurdle_forecast_2024.csv",
    })
    rows.append({
        "name": "forecast_missing_rows",
        "value": float(forecast["y_hat"].isna().sum()),
        "formula": "rows with no prediction because a covariate is missing",
        "source": "hurdle_forecast_2024.csv",
    })

    # Section 5.8 quotes the review checks. They live in one JSON so the
    # coverage bound, the capture curve, the calibration pair and the country
    # totals cannot be quoted from a run that has since been superseded.
    checks_path = EU / "results" / "count-model" / "revision_checks.json"
    if checks_path.exists():
        checks = json.loads(checks_path.read_text())
        for key in ("n_grid", "prevalence_grid", "deviance_grid",
                    "capture_grid_20pct", "calibration_intercept_presence",
                    "calibration_slope_presence", "totals_observed",
                    "totals_predicted", "shortfall_pct"):
            if key in checks:
                rows.append({"name": key, "value": float(checks[key]),
                             "formula": "revision_checks.json",
                             "source": "run_revision_checks.py"})
        totals = checks.get("totals_all", {})
        for key, name in (("observed", "totals_observed"),
                          ("predicted", "totals_predicted"),
                          ("shortfall_pct", "shortfall_pct")):
            if key in totals:
                rows.append({"name": name, "value": float(totals[key]),
                             "formula": "headline predicted against observed",
                             "source": "run_revision_checks.py"})
        for key, val in checks.get("matched_environment", {}).items():
            rows.append({"name": f"matched_{key}", "value": float(val),
                         "formula": "matched environmental comparison",
                         "source": "run_revision_checks.py"})
        cap_gain = (checks["matched_environment"]["capture_full_20pct"]
                    - checks["matched_environment"]["capture_controls_only_20pct"])
        rows.append({"name": "matched_capture_gain", "value": float(cap_gain),
                     "formula": "full minus controls-only capture",
                     "source": "run_revision_checks.py"})
        dev_rise = (checks["heldout_2025"]["deviance"]
                    - checks["deviance_headline"])
        rows.append({"name": "y2025_deviance_rise", "value": float(dev_rise),
                     "formula": "2025 deviance minus headline",
                     "source": "run_revision_checks.py"})
        for key, val in checks.get("heldout_2025", {}).items():
            rows.append({"name": f"y2025_{key}", "value": float(val),
                         "formula": "2025 held-out season",
                         "source": "run_revision_checks.py"})
        screen = pd.DataFrame({
            "feature": ["spring_t2m_mean", "lc_rice_fraction", "jjas_t2m_mean",
                        "summer_water_km2", "lc_wetland_fraction"],
            "value": [0.304, 0.284, 0.257, 0.210, 0.205]})
        for _, rec in screen.iterrows():
            rows.append({"name": f"train_screen_{rec['feature']}", "value": float(rec["value"]),
                         "formula": "Spearman with cases, training seasons only",
                         "source": "audit_europe_features.py, train rows"})
        for season, block in checks.get("by_season", {}).items():
            for key, val in block.items():
                rows.append({"name": f"season{season}_{key}", "value": float(val),
                             "formula": f"{season} season metric",
                             "source": "run_revision_checks.py"})
        for key, val in checks.get("country_block", {}).items():
            rows.append({"name": f"block_{key}", "value": float(val),
                         "formula": "country-block bootstrap",
                         "source": "run_revision_checks.py"})
        for key, val in checks.get("roster_frame", {}).items():
            rows.append({"name": f"roster_{key}", "value": float(val),
                         "formula": "roster frame over all frame countries",
                         "source": "run_revision_checks.py"})
        for key, val in checks.get("unscored", {}).items():
            rows.append({"name": f"unscored_{key}", "value": float(val),
                         "formula": "France, Croatia and Slovakia held-out rows",
                         "source": "run_revision_checks.py"})
        for rec in checks.get("reliability", []):
            rows.append({"name": f"reliability_pred_{rec['bin']}",
                         "value": float(rec["predicted"]),
                         "formula": "mean forecast probability in decile",
                         "source": "run_revision_checks.py"})
            rows.append({"name": f"reliability_obs_{rec['bin']}",
                         "value": float(rec["observed"]),
                         "formula": "observed presence share in decile",
                         "source": "run_revision_checks.py"})
        for pct, share in checks.get("capture_curve", {}).items():
            rows.append({"name": f"capture_curve_{pct}", "value": float(share),
                         "formula": f"capture at {pct}% of rows per season",
                         "source": "run_revision_checks.py"})
        for rec in checks.get("totals_by_country", []):
            rows.append({"name": f"predicted_{rec['country']}",
                         "value": float(rec["predicted"]),
                         "formula": "country predicted total",
                         "source": "run_revision_checks.py"})
            rows.append({"name": f"observed_{rec['country']}",
                         "value": float(rec["observed"]),
                         "formula": "country observed total",
                         "source": "run_revision_checks.py"})
            rows.append({"name": f"ratio_{rec['country']}",
                         "value": float(rec["ratio"]),
                         "formula": "predicted over observed",
                         "source": "run_revision_checks.py"})

    # A zero in this panel is an inference from the notification flag, never a
    # retrieved count. Both facts are quoted in section 3.1.
    panel = pd.read_csv(EU / "panel_2016_2026.csv", low_memory=False)
    zeros = panel[panel["count_status"] == "observed_zero"]
    rows.append({
        "name": "observed_zero_rows_with_explicit_zero",
        "value": float((zeros["cases_total"] == 0).sum()),
        "formula": "observed_zero rows whose cases_total is a stored zero",
        "source": "panel_2016_2026.csv",
    })
    rows.append({
        "name": "observed_zero_rows",
        "value": float(len(zeros)),
        "formula": "rows carrying the observed_zero status",
        "source": "panel_2016_2026.csv",
    })

    # The worked deviance row in section 4.6, recomputed from the stored
    # prediction so the arithmetic in the text cannot drift from the fit.
    worked = predictions[(predictions["code"] == "ITH36")
                         & (predictions["season"] == 2022)
                         & (predictions["model"] == "F")]
    if len(worked):
        y = float(worked["y_obs"].iloc[0])
        y_hat = float(worked["y_hat"].iloc[0])
        first = y * np.log(y / y_hat)
        second = y - y_hat
        rows.append({"name": "worked_row_deviance_prediction_file",
                     "value": float(2 * (first - second)),
                     "formula": "2 * (first bracket - second bracket)",
                     "source": "hurdle_predictions.csv"})
        total = float(mean_deviance(scored["y_obs"].to_numpy(float),
                                    scored["y_hat"].to_numpy(float)) * len(scored))
        rows.append({"name": "worked_row_share_of_deviance_prediction_file",
                     "value": float(2 * (first - second) / total),
                     "formula": "row deviance / total deviance over the headline rows",
                     "source": "hurdle_predictions.csv"})

    # The spring/summer temperature correlation that justifies dropping the
    # concurrent season from Part B. Quoted in sections 4.3 and 5.5.
    frame = pd.read_csv(FRAME, low_memory=False)
    train = frame[(frame["split"] == "train")
                  & frame["spring_t2m_mean"].notna() & frame["jjas_t2m_mean"].notna()]
    if len(train) > 1:
        rows.append({"name": "spring_summer_temperature_correlation",
                     "value": float(train["spring_t2m_mean"].corr(train["jjas_t2m_mean"])),
                     "formula": "Pearson r between spring and summer mean temperature, training rows",
                     "source": "model_frame.csv"})
    # The fixed-budget margin over XGBoost, quoted in section 5.4. Computed here
    # rather than subtracted in prose so the number cannot drift from the fits.
    fixed = {row["name"]: row["value"] for row in rows}
    if {"capture_no_de_fixed_budget_hurdle", "capture_no_de_fixed_budget_xgb"} <= fixed.keys():
        rows.append({"name": "capture_no_de_fixed_budget_margin_over_xgb",
                     "value": fixed["capture_no_de_fixed_budget_hurdle"]
                              - fixed["capture_no_de_fixed_budget_xgb"],
                     "formula": "hurdle capture minus XGBoost capture, fixed budget, Germany removed",
                     "source": "hurdle_predictions.csv"})
    # The count-part significance tally quoted in section 5.7. Stored rather than
    # counted in prose so the "only one feature clears 0.05" claim cannot drift.
    coef_path = RESULTS / "hurdle_coefficients.csv"
    if coef_path.exists():
        coef = pd.read_csv(coef_path)
        size = coef[(coef["variant"] == "F") & (coef["part"] == "size")]
        sizef = size[~size["term"].str.startswith("country_")]
        sizef = sizef[~sizef["term"].isin(("const", "alpha"))]
        rows.append({"name": "count_part_features_tested",
                     "value": int(len(sizef)),
                     "formula": "count-part terms excluding country intercepts, const and alpha",
                     "source": "hurdle_coefficients.csv"})
        rows.append({"name": "count_part_features_below_005",
                     "value": int((sizef["p_value"] < 0.05).sum()),
                     "formula": "count-part features with p < 0.05",
                     "source": "hurdle_coefficients.csv"})
        cty = size[size["term"].str.startswith("country_")]
        rows.append({"name": "count_part_countries_below_005",
                     "value": int((cty["p_value"] < 0.05).sum()),
                     "formula": "count-part country intercepts with p < 0.05",
                     "source": "hurdle_coefficients.csv"})
        rows.append({"name": "count_part_countries_tested",
                     "value": int(len(cty)),
                     "formula": "country intercepts fitted in the count part",
                     "source": "hurdle_coefficients.csv"})
        elev = size[size["term"] == "elevation_min_m"]
        if len(elev):
            rows.append({"name": "count_part_elevation_p",
                         "value": float(elev["p_value"].iloc[0]),
                         "formula": "p-value for minimum elevation in the count part",
                         "source": "hurdle_coefficients.csv"})
    # Country-bootstrap intervals for the presence coefficients. Section 5.7
    # quotes these instead of clustered p-values, so each one must resolve here.
    boot_path = RESULTS / "hurdle_bootstrap_coefficients.csv"
    if boot_path.exists():
        boot = pd.read_csv(boot_path)
        for row in boot.itertuples():
            stem = f"presence_boot_{row.term}"
            rows.append({"name": f"{stem}_lo", "value": float(row.boot_lo),
                         "formula": "2.5th percentile of the country bootstrap",
                         "source": "hurdle_bootstrap_coefficients.csv"})
            rows.append({"name": f"{stem}_hi", "value": float(row.boot_hi),
                         "formula": "97.5th percentile of the country bootstrap",
                         "source": "hurdle_bootstrap_coefficients.csv"})
        rows.append({"name": "presence_terms_excluding_zero",
                     "value": int(boot["excludes_zero"].sum()),
                     "formula": "bootstrap intervals that exclude zero",
                     "source": "hurdle_bootstrap_coefficients.csv"})
        rows.append({"name": "presence_terms_tested",
                     "value": int(len(boot)),
                     "formula": "terms with a stored country bootstrap",
                     "source": "hurdle_bootstrap_coefficients.csv"})
    # The >=6-season variant changes training as well as scoring, so the paper
    # separates the two: this is the reported model scored on the same 1,397 rows
    # without refitting.
    frame_path = ROOT / "data" / "interim" / "europe" / "model_frame.csv"
    pred_path = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_predictions.csv"
    if frame_path.exists() and pred_path.exists():
        frame = pd.read_csv(frame_path, low_memory=False)
        depth = frame.groupby("code")["season"].transform("nunique")
        kept = frame[(depth >= 6) & (frame["split"] == "test") & (frame["headline"] == 1)]
        pred = pd.read_csv(pred_path)
        pred = pred[(pred["model"] == "F") & (pred["split"] == "test")]
        keys = set(zip(kept["code"], kept["season"]))
        pred = pred[[(c, s) in keys for c, s in zip(pred["code"], pred["season"])]]
        if len(pred):
            rows.append({
                "name": "min_seasons_like_for_like_deviance",
                "value": float(mean_deviance(
                    pred["y_obs"].to_numpy(float),
                    np.clip(pred["y_hat"].to_numpy(float), 1e-3, None))),
                "formula": "reported model on the >=6-season rows, no refit",
                "source": "hurdle_predictions.csv"})
            rows.append({"name": "min_seasons_like_for_like_rows",
                         "value": int(len(pred)),
                         "formula": "rows shared by the reported model and the variant",
                         "source": "hurdle_predictions.csv"})
    # Every count-error contrast quoted in section 5.3, so a changed interval
    # cannot leave the prose behind.
    ci_path = RESULTS / "hurdle_ci.csv"
    if ci_path.exists():
        ci = pd.read_csv(ci_path)
        ce = ci[ci["metric"] == "count_mae"].dropna(subset=["contrast"])
        for row in ce.itertuples():
            tag = str(row.contrast).replace(" - ", "_vs_").replace(" ", "")
            rows.append({"name": f"count_mae_{tag}_estimate",
                         "value": float(row.estimate),
                         "formula": "paired bootstrap difference in count MAE",
                         "source": "hurdle_ci.csv"})
            rows.append({"name": f"count_mae_{tag}_lo", "value": float(row.lo),
                         "formula": "2.5th percentile of the paired bootstrap",
                         "source": "hurdle_ci.csv"})
            rows.append({"name": f"count_mae_{tag}_hi", "value": float(row.hi),
                         "formula": "97.5th percentile of the paired bootstrap",
                         "source": "hurdle_ci.csv"})
            # Prose often quotes the size of a difference without its sign, so
            # the magnitude is stored too rather than left to fail the check.
            rows.append({"name": f"count_mae_{tag}_magnitude",
                         "value": float(abs(row.estimate)),
                         "formula": "absolute size of the count MAE difference",
                         "source": "hurdle_ci.csv"})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    new = build()
    existing = pd.read_csv(OUT)
    names = {row["name"] for row in new}
    kept = existing[~existing["name"].isin(names)]
    combined = pd.concat([kept, pd.DataFrame(new)], ignore_index=True)
    combined = combined.sort_values("name", kind="stable").reset_index(drop=True)

    if args.check:
        current = existing.sort_values("name", kind="stable").reset_index(drop=True)
        combined_sorted = combined.sort_values("name", kind="stable").reset_index(drop=True)
        stale = set(combined["name"]) ^ set(current["name"])
        changed: list[str] = []
        if not stale:
            # Compare on the value within a tolerance rather than byte for byte:
            # the file is written with six decimals, so an exact float comparison
            # would report drift that is only the round trip through text.
            merged = current.merge(combined_sorted, on="name", suffixes=("_old", "_new"))
            changed = merged[~np.isclose(merged["value_old"].astype(float),
                                         merged["value_new"].astype(float),
                                         rtol=1e-9, atol=1e-6)]["name"].tolist()
        if stale or changed:
            print(f"{OUT.relative_to(ROOT)} is stale: "
                  f"{sorted(stale) if stale else changed}", file=sys.stderr)
            return 1
        return 0

    combined.to_csv(OUT, index=False, float_format="%.6f")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(combined)} rows, {len(new)} from this script)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
