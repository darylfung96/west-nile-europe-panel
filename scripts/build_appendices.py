#!/usr/bin/env python3
"""Emit Appendix A and Appendix B for the manuscript.

Appendix A is the variable codebook: every column in the panel, plus the two
variables that are built inside the model code and never appear in the panel.
Its labels come from `panel_schema.json`, so the table cannot drift from the data.

Appendix B decodes every symbol and acronym the Methods use. The test asserts
that each symbol the body writes in mathematics appears here, which is the check
a reader needs to read an equation without the code.

    python scripts/build_appendices.py            # write APPENDICES.md
    python scripts/build_appendices.py --check    # fail if stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "data" / "interim" / "europe" / "panel_schema.json"
MANUSCRIPT = ROOT / "papers" / "paper-1-data-panel" / "MANUSCRIPT.md"
OUT = ROOT / "papers" / "paper-1-data-panel" / "APPENDICES.md"

# Units are written by hand: the schema stores `degC`, `m s-1`, `0/1`, which are
# not what a journal prints. Keyed by the schema unit so a new column inherits
# the label rather than a guess.

# Two variables are built inside `hurdle.py` and are not panel columns.
BUILT = [
    ("log_pop_c", "log population, centred", "log ratio",
     "Population divided by its training geometric mean, then logged"),
    ("y", "reported case count", "cases",
     "The outcome: cases_total where known, missing where no count exists"),
]

SYMBOLS = [
    ("$y_{ij}$", "Reported case count for region i in season j", "cases"),
    ("$\\hat{y}_{ij}$", "A model's predicted count for the same region-season", "cases"),
    ("$\\mathbf{x}_{ij}$", "Vector of presence features for region i in season j", "-"),
    ("$\\mathbf{z}_{ij}$", "Vector of count features for region i in season j", "-"),
    ("$\\pi_{ij}$", "Probability that the count is positive", "0 to 1"),
    ("$\\mu_{ij}$", "Mean of the untruncated negative binomial, fitted on the positive rows", "cases"),
    ("$\\alpha$", "Negative binomial dispersion in $\\mathrm{Var} = \\mu + \\alpha\\mu^2$; larger means more overdispersed", "positive scalar"),
    ("$\\Gamma(\\cdot)$", "Gamma function", "-"),
    ("$k$", "A possible positive count", "1, 2, ..."),
    ("$\\beta_0$", "Presence-part intercept", "log-odds"),
    ("$\\beta_m$", "Coefficient on the m-th presence feature", "log-odds"),
    ("$\\beta'_0$", "Count-part intercept", "log cases"),
    ("$\\beta'_m$", "Coefficient on the m-th count feature", "log cases"),
    ("$\\delta_c$", "Country intercept in the presence part", "log-odds"),
    ("$\\delta'_c$", "Country intercept in the count part", "log cases"),
    ("$\\gamma$", "Population elasticity in the presence part", "log-odds per log population"),
    ("$\\mathbb{1}\\{\\cdot\\}$", "Indicator function, 1 when the condition holds", "0 or 1"),
    ("$\\tau$", "Presence cut-off for F1, set to the training prevalence", "0 to 1"),
    ("$P_i$", "Population of region i", "people"),
    ("$\\bar{P}$", "Geometric mean training population", "people"),
    ("$n$", "Number of scored rows", "count"),
    ("$J$", "Set of scored seasons", "-"),
    ("$n_j$", "Regions scored in season j", "count"),
    ("$T_j$", "Top-ranked fifth of regions in season j", "-"),
    ("$C_{20}$", "Capture at 20%", "share"),
    ("$D$", "Mean Poisson deviance", "deviance"),
    ("$B$", "Brier score", "squared probability"),
    ("$p_{ij}$", "Predicted probability of a positive count", "0 to 1"),
    ("$\\lceil \\cdot \\rceil$", "Ceiling: round up to the next integer", "-"),
]

ACRONYMS = [
    ("AUC", "Area under the receiver operating characteristic curve"),
    ("CI", "Confidence interval"),
    ("CORINE", "Coordination of Information on the Environment land cover"),
    ("ECDC", "European Centre for Disease Prevention and Control"),
    ("EFSA", "European Food Safety Authority"),
    ("ERA5-Land", "ECMWF reanalysis of land-surface variables"),
    ("GAUL", "Global Administrative Unit Layers"),
    ("GISCO", "Geographic Information System of the Commission"),
    ("GLM", "Generalised linear model"),
    ("JRC", "Joint Research Centre"),
    ("MAE", "Mean absolute error"),
    ("NDVI", "Normalised Difference Vegetation Index"),
    ("NUTS", "Nomenclature of Territorial Units for Statistics"),
    ("SRTM", "Shuttle Radar Topography Mission"),
    ("USUV", "Usutu virus"),
    ("WNV", "West Nile virus"),
    ("XGBoost", "Extreme gradient boosting"),
]

METRICS = [
    ("Poisson deviance", "$D$", "lower"),
    ("log1p mean absolute error (log1p MAE)",
     "$\\mathrm{MAE}_{\\log}$", "lower"),
    ("Count mean absolute error (count MAE)",
     "$\\mathrm{MAE}$", "lower"),
    ("Capture at 20%", "$C_{20}$", "higher"),
    ("AUC", "no closed form; rank-based", "higher"),
    ("Brier score", "$B$", "lower"),
    ("F1", "$F_1$", "higher"),
    ("Calibration slope",
     "$b$ in $y = a + b\\hat{y}$, fitted on country-season means", "1.0"),
]


def codebook() -> str:
    from wnv.models.units import unit as unit_label
    schema = json.loads(SCHEMA.read_text())
    lines = [
        f"The panel holds {schema['rows']:,} rows and {len(schema['columns'])} columns.",
        "",
        "| Column | Unit | Description | Source |",
        "|---|---|---|---|",
    ]
    for column in schema["columns"]:
        unit = unit_label(column.get("unit"))
        description = str(column.get("description", "")).replace("|", "/").strip()
        source = str(column.get("source", "")).replace("|", "/").strip()
        if len(source) > 90:
            source = source[:87] + "..."
        lines.append(f"| `{column['name']}` | {unit} | {description} | {source} |")
    lines += ["", "Two further variables are built in the model code, not in the panel:", "",
              "| Variable | Unit | Description |", "|---|---|---|"]
    for name, description, unit, _ in BUILT:
        lines.append(f"| `{name}` | {unit} | {description} |")
    return "\n".join(lines)


def symbols() -> str:
    lines = ["| Symbol | Meaning | Unit |", "|---|---|---|"]
    for symbol, meaning, unit in SYMBOLS:
        lines.append(f"| {symbol} | {meaning} | {unit} |")
    return "\n".join(lines)


def acronyms() -> str:
    lines = ["| Acronym | Expansion |", "|---|---|"]
    for short, long in ACRONYMS:
        lines.append(f"| {short} | {long} |")
    return "\n".join(lines)


def metrics() -> str:
    """The metrics table, with each equation number read from the manuscript.

    The number is derived rather than typed: a renumbered equation in the
    Methods would otherwise leave the appendix pointing at the wrong display.
    """
    numbers = _equation_numbers()
    lines = ["| Metric | Symbol and equation | Ideal direction |", "|---|---|---|"]
    for name, symbol, direction in METRICS:
        key = name.split("(")[0].strip().split(",")[0].strip()
        number = numbers.get(key)
        cell = f"{symbol}, equation {number}" if number else symbol
        lines.append(f"| {name} | {cell} | {direction} |")
    return "\n".join(lines)


def _equation_numbers() -> dict[str, int]:
    """Map a metric name to the tag of the display equation that defines it.

    Reads `MANUSCRIPT.md` and pairs each metric name with the nearest following
    `\\tag{N}` inside a display block.
    """
    manuscript = MANUSCRIPT.read_text()
    wanted = {
        "Poisson deviance": "Poisson deviance",
        "log1p mean absolute error": "log1p",
        "Count mean absolute error": "Count mean absolute error",
        "Capture at 20%": "Capture at 20%",
        "Brier score": "Brier score",
        "F1": "F1",
    }
    out: dict[str, int] = {}
    for label, needle in wanted.items():
        # The definition is the bolded occurrence. Searching for the bare name
        # finds the first prose mention instead, which is how the Brier score
        # came to point at the deviance equation.
        position = manuscript.find(f"**{needle}**")
        if position < 0:
            position = manuscript.find(needle)
        if position < 0:
            continue
        match = re.search(r"\\tag\{(\d+)\}", manuscript[position:])
        if match:
            out[label] = int(match.group(1))
    return out



def reconciliation() -> str:
    """Country by country, where the panel's rows come from and what is missing."""
    import pandas as pd

    panel = pd.read_csv(ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv",
                        low_memory=False)
    frame = pd.read_csv(ROOT / "data" / "interim" / "europe" / "model_frame.csv",
                        low_memory=False)
    keep = sorted(frame["country"].unique())
    panel = panel[panel["country"].isin(keep)]
    grouped = panel.groupby("country")
    lines = [
        "**Table C1. Reconciliation of the panel, by country.** One row per country in the",
        "model frame. `Counted` is a region-season with a published total for the whole",
        "season, `Partial` one with a published count for a season still being reported,",
        "`Zero` a reported zero, `Unknown` a season the country was flagged without a count,",
        "and `Absent` a region-season the source does not cover.",
        "",
        "| Country | Regions | Region-seasons | Counted | Partial | Zero | Unknown | Absent |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for country, block in grouped:
        status = block["count_status"]
        lines.append(
            f"| {country} | {block['code'].nunique()} | {len(block)} | "
            f"{int(status.isin(['total_and_confirmed', 'total_only']).sum())} | "
            f"{int((status == 'incomplete_season').sum())} | "
            f"{int((status == 'observed_zero').sum())} | "
            f"{int((status == 'no_counts').sum())} | "
            f"{int((status == 'not_covered').sum())} |")
    total = len(panel)
    status = panel["count_status"]
    lines += [
        f"| **All {len(keep)}** | **{panel['code'].nunique()}** | **{total}** | "
        f"**{int(status.isin(['total_and_confirmed', 'total_only']).sum())}** | "
        f"**{int((status == 'incomplete_season').sum())}** | "
        f"**{int((status == 'observed_zero').sum())}** | "
        f"**{int((status == 'no_counts').sum())}** | "
        f"**{int((status == 'not_covered').sum())}** |",
        "",
        "Countries outside the model frame are absent here because they do not report at",
        "NUTS3 in both periods; their rows stay in the panel and are described in section 3.1.",
        "",
    ]
    return "\n".join(lines)

def build() -> str:
    return "\n".join([
        "# Appendices",
        "",
        "Generated by `scripts/build_appendices.py`. Appendix A reads",
        "`panel_schema.json`, so the labels cannot drift from the data.",
        "",
        "## Appendix A. Variable codebook",
        "",
        codebook(),
        "",
        "## Appendix B. Symbols, acronyms and metrics",
        "",
        "### B.1 Symbols used in the equations",
        "",
        symbols(),
        "",
        "### B.2 Acronyms",
        "",
        acronyms(),
        "",
        "### B.3 Metrics and their ideal direction",
        "",
        metrics(),
        "",
        "## Appendix C. Reconciliation by country",
        "",
        reconciliation(),
    ])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"{OUT.relative_to(ROOT)} is stale", file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(ROOT)} is current")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
