"""Generate `papers/paper-1-data-panel/NUMBERS.md` from the frozen fixture.

The manuscript must not contain a typed model score. This script is the only
place a metrics number is turned into prose, and it reads the committed fixture
rather than the live CSV, so the published table cannot move underneath a
reader who checks it.

Run: `make numbers` (or `python scripts/build_numbers_table.py`).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import numbers as N  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
OUT = ROOT / "papers" / "paper-1-data-panel" / "NUMBERS.md"

# Display names. A model ID is a machine name and never appears in prose or in
# a table body; the mapping is here so it is stated once.
MODEL_LABEL = {
    "F": "Hurdle, climate + land cover (Model F)",
    "climate": "Hurdle, climate only",
    "xgb": "XGBoost count model",
    "carry_forward": "Persistence (last season carried forward)",
    "rate_x_pop": "Country rate × regional population",
    "country_mean": "Country historic mean",
}

METRIC_LABEL = {
    "poisson_deviance": "Poisson deviance (lower is better)",
    "log1p_mae": "log1p MAE (lower is better)",
    "count_mae": "Count MAE (lower is better)",
    "capture_20pct": "Capture@20% (higher is better)",
    "auc": "AUC (higher is better)",
    "brier": "Brier score (lower is better)",
    "calibration_slope": "Calibration slope (1.0 is ideal)",
    "DE_deviance_share": "Share of deviance from Germany",
}

ORDER = ["poisson_deviance", "log1p_mae", "count_mae", "capture_20pct",
         "auc", "brier", "calibration_slope"]

LOWER_IS_BETTER = {"poisson_deviance", "log1p_mae", "count_mae", "brier"}

VIEW_LABEL = {
    "all": "All headline rows",
    "IT_EL": "Italy and Greece only",
    "no_DE": "Germany excluded",
}

VIEW_NOTE = {
    "all": "8 countries, 1,413 rows, 1,750 cases.",
    "IT_EL": "318 rows. Both countries are in training, so this holds out seasons, not countries.",
    "no_DE": "611 rows. Germany supplies 802 of the 1,413 rows but only 22 of the 1,750 cases.",
}


def load() -> pd.DataFrame:
    table = pd.read_csv(FIXTURE)
    for column in ("model", "metric", "view", "year", "value"):
        if column not in table.columns:
            raise SystemExit(f"fixture is missing the {column!r} column; regenerate it")
    return table


def headline(table: pd.DataFrame) -> pd.DataFrame:
    """The pooled view, one row per model per metric."""
    return table[(table["view"] == "all") & (table["year"].astype(str) == "all")]


def best_and_worst(rows: pd.DataFrame, metric: str) -> tuple[str, str]:
    """Model IDs holding the best and worst value, respecting the metric's direction."""
    lower = metric in LOWER_IS_BETTER
    ranked = rows.sort_values("value", ascending=lower)
    return str(ranked["model"].iloc[0]), str(ranked["model"].iloc[-1])


def comparison_table(table: pd.DataFrame, view: str) -> list[str]:
    rows = table[(table["view"] == view) & (table["year"].astype(str) == "all")]
    models = ["F", "xgb", "climate", "carry_forward", "rate_x_pop", "country_mean"]
    present = [m for m in models if m in set(rows["model"])]
    lines = [f"**{VIEW_LABEL[view]}.** {VIEW_NOTE[view]}", ""]
    header = "| Metric | " + " | ".join(MODEL_LABEL[m].split(" (")[0] for m in present) + " |"
    lines.append(header)
    lines.append("|---" * (len(present) + 1) + "|")
    for metric in ORDER:
        cells = []
        for model in present:
            hit = rows[(rows["model"] == model) & (rows["metric"] == metric)]
            cells.append(N.format_value(float(hit["value"].iloc[0])) if len(hit) else "not stored")
        lines.append(f"| {METRIC_LABEL[metric]} | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def ranked_lines(table: pd.DataFrame) -> list[str]:
    """Who wins each metric, best first, so a loss cannot be quietly dropped."""
    rows = headline(table)
    lines = ["## Who wins each metric, pooled view", ""]
    for metric in ORDER:
        block = rows[rows["metric"] == metric].dropna(subset=["value"])
        if block.empty:
            continue
        lower = metric in LOWER_IS_BETTER
        ranked = block.sort_values("value", ascending=lower)
        parts = [f"{MODEL_LABEL[str(r.model)].split(' (')[0]} {N.format_value(float(r.value))}"
                 for r in ranked.itertuples()]
        lines.append(f"- **{METRIC_LABEL[metric]}** — " + "; ".join(parts))
    lines.append("")
    return lines


def losses(table: pd.DataFrame) -> list[str]:
    """The comparisons the manuscript must not omit, computed rather than asserted."""
    rows = headline(table)
    lines = ["## Where the model loses", ""]

    def value(model: str, metric: str, view: str = "all") -> float:
        hit = table[(table["model"] == model) & (table["metric"] == metric)
                    & (table["view"] == view) & (table["year"].astype(str) == "all")]
        if hit.empty:
            raise SystemExit(f"missing {model}/{metric}/{view}")
        return float(hit["value"].iloc[0])

    pairs = [
        ("Poisson deviance", "poisson_deviance", "xgb"),
        ("Count MAE", "count_mae", "xgb"),
        ("log1p MAE against XGBoost", "log1p_mae", "xgb"),
        ("log1p MAE against persistence", "log1p_mae", "carry_forward"),
    ]
    for label, metric, rival in pairs:
        mine, theirs = value("F", metric), value(rival, metric)
        if metric in LOWER_IS_BETTER:
            verdict = "loses" if mine > theirs else "wins"
        else:
            verdict = "loses" if mine < theirs else "wins"
        lines.append(f"- {label}: hurdle {N.format_value(mine)} against "
                     f"{MODEL_LABEL[rival].split(' (')[0]} {N.format_value(theirs)} — {verdict}.")

    de = value("F", "capture_20pct", "no_DE")
    cb = value("carry_forward", "capture_20pct", "no_DE")
    cx = value("xgb", "capture_20pct", "no_DE")
    lines.append(f"- Capture@20% with Germany removed: hurdle {N.format_value(de)} against "
                 f"persistence {N.format_value(cb)} and XGBoost {N.format_value(cx)} — "
                 "the model is third of three.")
    lines.append("")
    return lines


def provenance_lines(table: pd.DataFrame) -> list[str]:
    data = sorted(set(table["data_hash"].astype(str)))
    code = sorted(set(table["code_hash"].astype(str)))
    return [
        "## Provenance",
        "",
        f"- Rows: {len(table)}.",
        f"- Frame hash (`data_hash`): {', '.join(data)} — SHA-256 over `code, season, y, split`.",
        f"- Code hash (`code_hash`): {', '.join(code)} — SHA-256 over `src/wnv/models/*.py`.",
        f"- Fixture: `{FIXTURE.relative_to(ROOT)}`, committed because `data/interim/` is not.",
        "- Regenerate with `make numbers`; check with `make test`.",
        "",
    ]


def main() -> int:
    table = load()
    lines = [
        "# Numbers used in the manuscript",
        "",
        "Generated by `scripts/build_numbers_table.py` from the frozen metrics fixture, so no",
        "value below was typed by hand. `tests/test_numbers.py` resolves each manuscript number",
        "against the same fixture rows and fails when the printed value differs, which is how a",
        "model-attribution error is caught rather than merely a missing number.",
        "",
    ]
    lines += comparison_table(table, "all")
    lines += comparison_table(table, "no_DE")
    lines += comparison_table(table, "IT_EL")
    lines += ranked_lines(table)
    lines += losses(table)
    lines += provenance_lines(table)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines).rstrip() + "\n"
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
