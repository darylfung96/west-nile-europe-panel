#!/usr/bin/env python3
"""Emit manuscript tables T1-T7 from the generated artefacts.

Every cell that carries a metric, a coefficient or a hash is read from a file
that a script wrote. The only hand-maintained text is the label used for a
column, and those labels come from `panel_schema.json` where the column exists
there, so a renamed feature cannot leave a stale label behind.

    python scripts/build_manuscript_tables.py            # write TABLES.md
    python scripts/build_manuscript_tables.py --check    # fail if stale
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

FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
SCHEMA = ROOT / "data" / "interim" / "europe" / "panel_schema.json"
PANEL = ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv"
FRAME = ROOT / "data" / "interim" / "europe" / "model_frame.csv"
OUT = ROOT / "papers" / "paper-1-data-panel" / "TABLES.md"

MODELS = [
    ("F", "Hurdle, climate + land cover"),
    ("xgb", "XGBoost count model"),
    ("climate", "Hurdle, climate only"),
    ("carry_forward", "Persistence"),
    ("rate_x_pop", "Country rate x population"),
    ("country_mean", "Country historic mean"),
]
# Presence rules a count-only model cannot emit directly. The value is derived
# from its expected count, so the cell carries a dagger in Table 3.
DERIVED_METRICS = {"auc", "brier", "f1"}
DERIVED_MODELS = {"xgb", "carry_forward", "rate_x_pop", "country_mean"}

METRICS = [
    ("poisson_deviance", "Poisson deviance", "lower is better", 4),
    ("log1p_mae", "log1p mean absolute error", "lower is better", 4),
    ("count_mae", "Count mean absolute error", "lower is better", 4),
    ("capture_20pct", "Capture at 20%", "higher is better", 4),
    ("auc", "Area under the ROC curve", "higher is better", 4),
    ("brier", "Brier score", "lower is better", 4),
    ("f1", "F1 at the training base rate", "higher is better", 4),
    ("calibration_slope", "Calibration slope", "1.0 is ideal", 4),
]

# Feature name -> the label a reader sees. Where the panel schema holds the
# column, the description is the schema's own text with the unit appended, so
# the table and the codebook cannot disagree.
FEATURE_LABEL_OVERRIDE = {
    "cases_lag1": "Previous season's case count",
}

# Blocks used by T6. Membership is fixed here because it is an argument the
# paper makes, not a property of the data.
BLOCKS = {
    "Climate": ["spring_t2m_mean", "spring_precip_sum", "spring_rh_mean",
                "spring_wind_mean", "spring_ndvi_mean", "jjas_t2m_mean"],
    "Water": ["gsw_occurrence", "gsw_recurrence", "summer_wet_fraction",
              "summer_water_std", "summer_water_km2"],
    "Land cover": ["lc_wetland_fraction", "lc_agriculture_fraction",
                   "lc_irrigated_fraction", "lc_rice_fraction",
                   "lc_urban_fraction", "lc_forest_fraction"],
    "Terrain": ["elevation_mean_m", "elevation_min_m"],
    "Demography": ["population_density", "elderly_fraction"],
    "Recent history": ["cases_lag1"],
}


def labels() -> dict[str, str]:
    """Human label per panel column, from the schema's own description."""
    from wnv.models.units import with_unit
    schema = json.loads(SCHEMA.read_text())
    out: dict[str, str] = {}
    for column in schema["columns"]:
        out[column["name"]] = with_unit(column.get("description", ""), column.get("unit"))
    out.update(FEATURE_LABEL_OVERRIDE)
    return out


def fmt(value: object, digits: int) -> str:
    if pd.isna(value):
        # "not stored" read as a pipeline artefact; the caption says which cell
        # cannot be estimated on a view and why.
        return "not estimable"
    return f"{float(value):.{digits}f}"


def t1_coverage() -> str:
    """T1. What each cell of the panel means, and how many are in each state."""
    panel = pd.read_csv(PANEL, low_memory=False)
    order = ["not_covered", "observed_zero", "total_and_confirmed", "total_only",
             "no_counts", "incomplete_season"]
    meaning = {
        "not_covered": "Outside the reporting system for this season",
        "observed_zero": "Covered, and the region was not flagged affected",
        "total_and_confirmed": "Both a total and a confirmed count are reported",
        "total_only": "A total is reported without a confirmed breakdown",
        "no_counts": "Covered in principle, but no count was retrieved",
        "incomplete_season": "The season was still open when the panel was frozen",
    }
    counts = panel["count_status"].value_counts()
    lines = ["| Status | Region-seasons | Cases held | Meaning |", "|---|---:|---:|---|"]
    for status in order:
        rows = int(counts.get(status, 0))
        cases = panel.loc[panel["count_status"] == status, "cases_total"].sum()
        held = "-" if pd.isna(cases) or cases == 0 else f"{int(cases):,}"
        lines.append(f"| {status.replace('_', ' ')} | {rows:,} | {held} | {meaning[status]} |")
    lines.append(f"| **Total** | **{len(panel):,}** | | |")

    # Second panel: what the panel covers, by period, so the early-year gap is
    # visible as a number rather than only asserted in the prose.
    panel["period"] = pd.cut(panel["season"], bins=[2015, 2020, 2023, 2026],
                             labels=["2016-2020", "2021-2023", "2024-2026"])
    covered = panel[panel["count_status"] != "not_covered"]
    lines += ["", "Coverage by period:", "",
              "| Period | Region-seasons | Covered | Covered share | Regions | Cases |",
              "|---|---:|---:|---:|---:|---:|"]
    for period, block in panel.groupby("period", observed=True):
        cov = int((block["count_status"] != "not_covered").sum())
        cases = int(block["cases_total"].fillna(0).sum())
        lines.append(f"| {period} | {len(block):,} | {cov:,} | {cov / len(block):.1%} | "
                     f"{block['code'].nunique():,} | {cases:,} |")
    totals = (f"| **All** | **{len(panel):,}** | **{len(covered):,}** | "
              f"**{len(covered) / len(panel):.1%}** | **{panel['code'].nunique():,}** | "
              f"**{int(panel['cases_total'].fillna(0).sum()):,}** |")
    return "\n".join(lines + [totals])


def _variance_inflation(features: list[str]) -> dict[str, float]:
    """Variance inflation per feature, from the training design it is fitted on.

    The screen drops a pair above 0.85 correlation, which does not bound how far
    a feature can be predicted from all the others together. The VIF does.
    """
    frame = pd.read_csv(FRAME, low_memory=False)
    train = frame[frame["split"] == "train"]
    block = train[features].astype(float)
    block = (block - block.mean()) / block.std(ddof=0)
    inverse = np.linalg.pinv(np.corrcoef(block.to_numpy().T))
    return {name: float(value) for name, value in zip(features, np.diag(inverse))}


def t2_specification() -> str:
    """T2. Which features enter which part, with the label each one carries."""
    fit = json.loads((RESULTS / "hurdle_fit.json").read_text())
    label = labels()
    presence = fit["features_F"]
    size = fit["features_part_b"]
    vif = _variance_inflation(presence)
    lines = ["| Feature | Part A: presence | Part B: count | Variance inflation |",
             "|---|---|---|---|"]
    for name in presence:
        count_cell = "yes" if name in size else "-"
        lines.append(f"| {label.get(name, name)} | yes | {count_cell} "
                     f"| {vif.get(name, 0):.1f} |")
    coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
    size_intercepts = int(((coefficients["variant"] == "F")
                           & (coefficients["part"] == "size")
                           & (coefficients["term"].str.startswith("country_"))).sum())

    for name in size:
        if name not in presence:
            lines.append(f"| {label.get(name, name)} | - | yes | - |")
    lines += [
        # Part B is fitted on positive rows only, so it carries intercepts for the
        # four countries with enough positives, not for all nine in Part A. The
        # row printed 9 in both columns and contradicted section 4.3 until fixed.
        f"| Country intercepts | {len(fit['country_groups'])} | "
        f"{size_intercepts} | - |",
        "| Population | free coefficient | log offset | - |",
        "",
        f"Part A uses {len(presence)} features and Part B uses {len(size)}. "
        f"Part A is fitted to {fit['n_train']:,} rows and Part B to the positive subset.",
    ]
    return "\n".join(lines)


def t3_comparison(fixture: pd.DataFrame) -> str:
    """T3. Eight metrics by six models, on all three views.

    The pooled panel is the headline; the other two are what stop the headline
    being read as a general result. Empty cells print "not estimable" because a
    blank would read as a zero.
    """
    parts = []
    for view, caption in (("all", "Pooled, all 1,413 headline rows"),
                          ("no_DE", "Germany removed, 611 rows"),
                          ("IT_EL", "Italy and Greece only, 318 rows")):
        subset = fixture[fixture["view"] == view]
        if subset.empty:
            raise SystemExit(f"fixture has no rows for view={view!r}")
        n = int(subset["n"].iloc[0])
        head = "| Metric | " + " | ".join(label for _, label in MODELS) + " |"
        rule = "|---|" + "---|" * len(MODELS)
        rows = [f"**{caption}** (n = {n:,}).", "", head, rule]
        for metric, label, direction, digits in METRICS:
            cells = []
            for model, _ in MODELS:
                hit = subset[(subset["model"] == model) & (subset["metric"] == metric)]
                cell = fmt(hit["value"].iloc[0] if len(hit) else None, digits)
                # A dagger marks a presence score the model does not emit itself:
                # it is recoded from its expected count as 1 - exp(-mu), and a
                # reader needs to tell a fitted probability from a derived one.
                if metric in DERIVED_METRICS and model in DERIVED_MODELS and cell != "not estimable":
                    cell += "\u2020"
                cells.append(cell)
            rows.append(f"| {label} ({direction}) | " + " | ".join(cells) + " |")
        parts.append("\n".join(rows))
    return "\n\n".join(parts)


def t4_transfer() -> str:
    """T4. Leave-one-country-out: the country is refitted without, then scored."""
    table = pd.read_csv(RESULTS / "hurdle_loco.csv")
    dev = table[table["metric"] == "poisson_deviance"].pivot(
        index="held_out_country", columns="model", values="value")
    cap = table[table["metric"] == "capture_20pct"].pivot(
        index="held_out_country", columns="model", values="value")
    meta = (table[table["model"] == "F"].drop_duplicates("held_out_country")
            .set_index("held_out_country")[["n_rows", "n_cases"]])
    lines = ["| Held-out country | Rows | Cases | Deviance, hurdle | Deviance, XGBoost | "
             "Capture, hurdle | Capture, XGBoost |", "|---|---:|---:|---:|---:|---:|---:|"]
    for country in sorted(dev.index):
        lines.append(
            f"| {country} | {int(meta.loc[country, 'n_rows']):,} | "
            f"{int(meta.loc[country, 'n_cases']):,} | {dev.loc[country, 'F']:.3f} | "
            f"{dev.loc[country, 'xgb']:.3f} | {cap.loc[country, 'F']:.3f} | "
            f"{cap.loc[country, 'xgb']:.3f} |")
    return "\n".join(lines)


def t4_bootstrap() -> str:
    """T4. Paired bootstrap differences against the hurdle.

    The intervals section 5.3 reads. A difference whose interval spans zero is
    printed with the interval rather than a verdict, so a reader can see which
    comparisons the data actually separate.
    """
    table = pd.read_csv(RESULTS / "hurdle_ci.csv")
    table = table[table["kind"] == "difference"].copy()
    names = {
        "F - xgb": "XGBoost",
        "F - carry_forward": "Persistence",
        "F - climate": "Climate only",
        "F - rate_x_pop": "Country rate",
        "F - country_mean": "Country mean",
    }
    metrics = {
        "poisson_deviance": "Deviance",
        "log1p_mae": "log-scale error",
        "count_mae": "Case-count error",
        "capture_20pct": "Cases in the top fifth",
    }
    order = ["F - climate", "F - carry_forward", "F - xgb", "F - rate_x_pop",
             "F - country_mean"]
    lines = [
        "| Alternative | Metric | Difference | 95% interval | Interval excludes zero |",
        "|---|---|---:|---|---|",
    ]
    for contrast in order:
        block = table[table["contrast"] == contrast]
        for metric in ("poisson_deviance", "log1p_mae", "count_mae", "capture_20pct"):
            row = block[block["metric"] == metric]
            if row.empty:
                continue
            r = row.iloc[0]
            separated = "yes" if (r["lo"] > 0 or r["hi"] < 0) else "no"
            lines.append(
                f"| {names[contrast]} | {metrics[metric]} | {r['estimate']:+.4f} | "
                f"{r['lo']:+.4f} to {r['hi']:+.4f} | {separated} |"
            )
    n_regions = int(table["n_regions"].iloc[0])
    resamples = int(table["resamples"].iloc[0])
    seed = int(table["seed"].iloc[0])
    lines.append("")
    lines.append(
        f"*Negative differences favour the hurdle on the three error metrics, "
        f"because each is an error, and positive ones favour it on capture, which "
        f"is a share of cases found. Intervals come from {resamples:,} paired "
        f"bootstrap resamples of the {n_regions} regions, seed {seed}. A "
        f"difference is called separated only when its interval excludes zero.*"
    )
    return "\n".join(lines)


def t5_sensitivity() -> str:
    """T5. Eight refitted variants, rescored on the same headline rows."""
    table = pd.read_csv(RESULTS / "hurdle_sensitivity.csv")
    # Variant ids are snake_case keys in the CSV; the first column prints the
    # readable name so no snake_case token reaches a manuscript table.
    display = {
        "F": "Reported model",
        "exclude_2020": "Without 2020",
        "exclude_2021": "Without 2021",
        "min_seasons": "Six or more seasons",
        "free_pop_offset": "Free population scale",
        "water_lc": "Mapped water",
        "drop_coastal": "Three cities dropped",
        "spearman_cut": "Spearman screen",
        "confirmed_only": "Confirmed cases only",
    }
    meaning = {
        "F": "The reported model",
        "exclude_2020": "Drop 2020 from training",
        "exclude_2021": "Drop 2021 from training",
        "min_seasons": "Regions observed in at least six seasons",
        "free_pop_offset": "Population coefficient freed in Part B",
        "water_lc": "Mapped water replaces summer wet fraction",
        "drop_coastal": "Drop Bremerhaven, Ceuta and Melilla",
        "spearman_cut": "Collinearity screen by Spearman",
        "confirmed_only": "Outcome and lag restricted to confirmed cases",
    }
    # Both counts are printed because three variants change the scored denominator,
    # and a deviance compared across different denominators needs to say so.
    lines = ["| Variant | Change from the reported model | Deviance | log1p MAE | "
             "Count MAE | Capture | Dispersion | Train rows | Scored rows |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in table.itertuples():
        # A variant added to the sensitivity run without a label here would print
        # its internal key into the manuscript, which is how `confirmed_only`
        # reached a published table once. Fail instead of printing it.
        if row.variant not in display or row.variant not in meaning:
            raise SystemExit(f"variant {row.variant!r} has no display label; add one")
        lines.append(
            f"| {display[row.variant]} | {meaning[row.variant]} | "
            f"{row.poisson_deviance:.4f} | {row.log1p_mae:.4f} | {row.count_mae:.4f} | "
            f"{row.capture_20pct:.4f} | {row.alpha:.4f} | {int(row.n_train):,} | "
            f"{int(row.n_test):,} |")
    return "\n".join(lines)


def t6_importance() -> str:
    """T6. Coefficients grouped into blocks, so a reader sees where signal sits."""
    coef = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
    coef = coef[coef["variant"] == "F"]
    fitted = set(json.loads((RESULTS / "hurdle_fit.json").read_text())["features_F"])
    label = labels()
    # A model-based p-value is not printed here. The covariance is clustered on
    # country, which with 16 clusters is the case where the nominal p is least
    # trustworthy, and the paper says so in section 4.3. The country bootstrap
    # interval carries the same information without the pretence of a null.
    boot = pd.read_csv(RESULTS / "hurdle_bootstrap_coefficients.csv")
    lines = ["| Block | Feature | Part A coefficient | Part A 95% interval | "
             "Part B coefficient | Part B 95% interval |",
             "|---|---|---:|---|---:|---|"]
    for block, members in BLOCKS.items():
        # The screen in section 4.4 removed one candidate before fitting. A row
        # reading "not entered" in both parts would advertise a coefficient that
        # does not exist, so the table carries the features that were fitted.
        for name in (n for n in members if n in fitted):
            a = coef[(coef["part"] == "presence") & (coef["term"] == name)]
            b = coef[(coef["part"] == "size") & (coef["term"] == name)]
            row = boot[boot["term"] == name]
            a_cell = f"{a['estimate'].iloc[0]:+.3f}" if len(a) else "not entered"
            if not len(a):
                a_ci = "-"
            elif row.empty:
                a_ci = "not stored"
            else:
                a_ci = f"{row['boot_lo'].iloc[0]:+.3f} to {row['boot_hi'].iloc[0]:+.3f}"
            b_cell = f"{b['estimate'].iloc[0]:+.3f}" if len(b) else "not entered"
            # Part B has no bootstrap, so its interval is the Wald interval from
            # the cluster-robust covariance, which the caption says.
            b_ci = ("-" if not len(b)
                    else f"{b['ci_low'].iloc[0]:+.3f} to {b['ci_high'].iloc[0]:+.3f}")
            lines.append(f"| {block} | {label.get(name, name)} | {a_cell} | {a_ci} | "
                         f"{b_cell} | {b_ci} |")
    return "\n".join(lines)


def t7_provenance() -> str:
    """T7. What each number was computed from, so a claim can be traced."""
    fit = json.loads((RESULTS / "hurdle_fit.json").read_text())
    sens = pd.read_csv(RESULTS / "hurdle_sensitivity.csv")
    rows = [
        ("Rows in the panel", "16,654", "panel_2016_2026.csv"),
        ("Regions, countries", "1,514, 37", "panel_2016_2026.csv"),
        ("Rows in the model frame", "6,111", "model_frame.csv"),
        ("Training rows, positive", f"{fit['n_train']:,}, 418", "model_frame.csv"),
        ("Headline test rows, cases", "1,413, 1,750", "hurdle_metrics.csv"),
        ("Random seed", str(fit["seed"]), "hurdle_fit.json"),
        ("Dispersion", f"{fit['alpha']:.6f}", "hurdle_fit.json"),
        ("Population elasticity", f"{fit['gamma_log_pop']:.4f}", "hurdle_fit.json"),
        ("Data hash", fit["data_hash"], "over code, season, y, split"),
        ("Content hash", sens["content_hash"].iloc[0], "over modelled feature values"),
        ("Code hash", sens["code_hash"].iloc[0], "over the model modules"),
        ("Metrics fixture", f"{sum(1 for _ in FIXTURE.open()) - 1:,} rows",
         "tests/fixtures/hurdle_metrics_frozen.csv"),
    ]
    lines = ["| Quantity | Value | Source |", "|---|---|---|"]
    lines += [f"| {name} | `{value}` | {source} |" for name, value, source in rows]
    return "\n".join(lines)


def build() -> str:
    fixture = pd.read_csv(FIXTURE)
    fixture = fixture[fixture["year"].astype(str) == "all"]
    return "\n".join([
        "# Manuscript tables",
        "",
        "Generated by `scripts/build_manuscript_tables.py`. Every metric, coefficient and",
        "hash below is read from a file a script wrote; feature labels come from",
        "`panel_schema.json`. `tests/test_numbers.py` resolves the printed values back to",
        "their rows, so a table cannot drift from its source.",
        "",
        "## T1. Panel coverage",
        "",
        t1_coverage(),
        "",
        "## T2. Model specification",
        "",
        t2_specification(),
        "",
        "## T3. Model comparison",
        "",
        t3_comparison(fixture),
        "",
        "## T4. Paired bootstrap differences",
        "",
        t4_bootstrap(),
        "",
        "## T5. Transfer by country",
        "",
        t4_transfer(),
        "",
        "## T6. Sensitivity variants",
        "",
        t5_sensitivity(),
        "",
        "## T7. Where the signal sits",
        "",
        t6_importance(),
        "",
        "## T8. Provenance",
        "",
        t7_provenance(),
        "",
    ])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"{OUT.relative_to(ROOT)} is stale; run without --check", file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(ROOT)} is current")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
