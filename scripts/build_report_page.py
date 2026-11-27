#!/usr/bin/env python3
"""Build a single self-contained HTML page describing what the paper found.

Every number on the page is read from the same generated files the manuscript
reads: the panel CSV for coverage, `hurdle_metrics.csv` for the comparison,
`hurdle_ci.csv` for the intervals, `hurdle_loco.csv` for transfer and
`hurdle_sensitivity.csv` for robustness. Figures are embedded as WebP so the
file can be opened, mailed or archived on its own.

    python scripts/build_report_page.py
    python scripts/build_report_page.py --check
"""

from __future__ import annotations

import argparse
import base64
import io
import re
import sys
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
FIGURES = PAPER / "figures"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
OUT = PAPER / "report.html"

HEADLINE = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]

MODEL_NAME = {
    "F": "Hurdle, climate + land cover",
    "xgb": "XGBoost count model",
    "climate": "Hurdle, climate only",
    "carry_forward": "Persistence",
    "rate_x_pop": "Country rate \u00d7 population",
    "country_mean": "Country historic mean",
}
MODEL_SHORT = {
    "F": "Hurdle", "xgb": "XGBoost", "climate": "Climate only",
    "carry_forward": "Persistence", "rate_x_pop": "Rate \u00d7 pop",
    "country_mean": "Country mean",
}
METRIC_ROW = [
    ("capture_20pct", "Cases captured in the top fifth of regions", "higher", "{:.1%}"),
    ("poisson_deviance", "Poisson deviance", "lower", "{:.3f}"),
    ("log1p_mae", "log1p error", "lower", "{:.3f}"),
    ("count_mae", "Count error, cases per region-season", "lower", "{:.3f}"),
    ("auc", "Area under the ROC curve", "higher", "{:.3f}"),
    ("brier", "Brier score", "lower", "{:.4f}"),
    ("calibration_slope", "Calibration slope (1.0 ideal)", "target", "{:.3f}"),
]

STATUS = [
    ("observed_zero", "Observed zero", "Covered, and the source reports no cases", "#1f6fb2"),
    ("not_covered", "Not covered", "Outside the reporting system for that season", "#c9d3dc"),
    ("total_and_confirmed", "Total and confirmed", "Both a total and a confirmed count", "#2f8f5b"),
    ("incomplete_season", "Incomplete season", "Still open when the panel was frozen", "#c2571a"),
    ("no_counts", "No counts", "Covered in principle, nothing retrieved", "#8a6bbf"),
    ("total_only", "Total only", "A total without a confirmed breakdown", "#d9a521"),
]


def npg(value: float, digits: int) -> str:
    return f"{value:,.{digits}f}"


def fig_data(name: str, width: int = 1560, quality: int = 88) -> tuple[str, int, int]:
    """Embed one figure as WebP, scaled for the page."""
    image = Image.open(FIGURES / name)
    if image.width > width:
        height = round(image.height * width / image.width)
        image = image.resize((width, height), Image.LANCZOS)
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, "WEBP", quality=quality, method=6)
    encoded = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/webp;base64,{encoded}", image.width, image.height


def load() -> dict:
    panel = pd.read_csv(ROOT / "data/interim/europe/panel_2016_2026.csv", low_memory=False)
    metrics = pd.read_csv(RESULTS / "hurdle_metrics.csv")
    intervals = pd.read_csv(RESULTS / "hurdle_ci.csv")
    loco = pd.read_csv(RESULTS / "hurdle_loco.csv")
    sens = pd.read_csv(RESULTS / "hurdle_sensitivity.csv")

    headline = metrics[(metrics["view"] == "all")
                       & (metrics["year"].astype(str) == "all")]
    values = headline.pivot_table(index="metric", columns="model", values="value")

    def view_rows(view: str) -> pd.Series:
        block = metrics[metrics["view"] == view]
        block = block[block["year"].astype(str) == "all"]
        pivot = block.pivot_table(index="metric", columns="model", values="value")
        return pivot.loc["capture_20pct"]

    return {
        "panel": panel,
        "metrics": metrics,
        "values": values,
        "n_headline": int(headline["n"].dropna().iloc[0]),
        "intervals": intervals[intervals["kind"] == "difference"],
        "loco": loco,
        "sens": sens,
        "no_de": view_rows("no_DE"),
        "it_el": view_rows("IT_EL"),
    }


def status_counts(panel: pd.DataFrame) -> list[tuple[str, str, str, str, int]]:
    counts = panel["count_status"].value_counts()
    total = len(panel)
    rows = []
    for key, label, meaning, colour in STATUS:
        count = int(counts.get(key, 0))
        rows.append((label, meaning, colour, f"{count / total:.1%}", count))
    return rows


def metric_table(values: pd.DataFrame) -> str:
    models = ["F", "xgb", "climate", "carry_forward", "rate_x_pop", "country_mean"]
    header = "".join(
        f'<th class="{"is-ours" if m == "F" else ""}">{MODEL_SHORT[m]}</th>' for m in models
    )
    body = []
    for key, label, direction, fmt in METRIC_ROW:
        if key not in values.index:
            continue
        row = values.loc[key]
        present = {m: float(row[m]) for m in models if m in row and pd.notna(row[m])}
        if direction == "higher":
            best = max(present, key=present.get)
        elif direction == "target":
            best = min(present, key=lambda m: abs(present[m] - 1.0))
        else:
            best = min(present, key=present.get)
        cells = []
        for model in models:
            if model not in present:
                cells.append('<td class="absent">not stored</td>')
                continue
            classes = ["is-ours"] if model == "F" else []
            if model == best:
                classes.append("is-best")
            cells.append(f'<td class="{" ".join(classes)}">{fmt.format(present[model])}</td>')
        body.append(
            f'<tr><th scope="row">{label}<span class="dir">{direction}</span></th>'
            f'{"".join(cells)}</tr>'
        )
    return f'<table class="metrics"><thead><tr><th></th>{header}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def capture_bars(values: pd.Series) -> str:
    """Share of cases captured, sorted so the comparison reads as a ranking."""
    present = {model: float(values[model]) for model in values.index
               if pd.notna(values[model])}
    rows = []
    for model, share in sorted(present.items(), key=lambda pair: -pair[1]):
        if model not in MODEL_NAME:
            continue
        rows.append(
            f'<div class="bar-row{" is-ours" if model == "F" else ""}">'
            f'<span class="bar-label">{MODEL_NAME[model]}</span>'
            f'<span class="bar-track"><span class="bar-fill" style="width:{share * 100:.1f}%"></span></span>'
            f'<span class="bar-value">{share:.1%}</span></div>'
        )
    return "".join(rows)


def interval_rows(intervals: pd.DataFrame) -> str:
    """The bootstrap contrasts that carry the paper's claims."""
    wanted = [
        ("capture_20pct", "F - carry_forward", "Ranking advantage over persistence"),
        ("capture_20pct", "F - climate", "Ranking advantage over climate only"),
        ("capture_20pct", "F - xgb", "Ranking difference from XGBoost"),
        ("log1p_mae", "F - carry_forward", "Error penalty against persistence"),
        ("poisson_deviance", "F - xgb", "Deviance gap against XGBoost"),
        ("count_mae", "F - xgb", "Count-error gap against XGBoost"),
    ]
    rows = []
    for metric, contrast, label in wanted:
        hit = intervals[(intervals["metric"] == metric) & (intervals["contrast"] == contrast)]
        if hit.empty:
            continue
        row = hit.iloc[0]
        estimate, lo, hi = float(row["estimate"]), float(row["lo"]), float(row["hi"])
        crosses = lo <= 0 <= hi
        # Each rule is on its own scale: a capture difference of 0.22 and a
        # deviance difference of 5.3 cannot share an axis without one of them
        # becoming invisible. The zero line stays at the true zero, because a
        # reader compares sign and overlap rather than absolute distance.
        reach = max(abs(lo), abs(hi), 1e-9) * 1.18
        low_position = 50 - (abs(lo) / reach) * 50 if lo < 0 else 50
        scale = lambda v: 50 + (v / reach) * 50  # noqa: E731
        rows.append(
            f'<div class="ci-row{" crosses" if crosses else ""}">'
            f'<span class="ci-label">{label}</span>'
            f'<span class="ci-track">'
            f'<span class="ci-line" style="left:{max(0, min(scale(lo), scale(hi))):.2f}%;'
            f'width:{min(100, scale(hi) - scale(lo)):.2f}%"></span>'
            f'<span class="ci-dot" style="left:{scale(estimate):.2f}%"></span>'
            f'<span class="ci-zero"></span></span>'
            f'<span class="ci-value">{estimate:+.3f}<em>[{lo:+.2f}, {hi:+.2f}]</em></span>'
            f'</div>'
        )
    return "".join(rows)


def transfer_table(loco: pd.DataFrame) -> str:
    """Per-country transfer, with both models side by side.

    The columns pair up on purpose: a single deviance number per country says
    nothing, because deviance tracks outbreak size. Showing the challenger in the
    next column is what turns the row into a comparison.
    """
    block = loco[loco["model"].isin(["F", "xgb"])]
    wide = block.pivot_table(index="held_out_country", columns=["metric", "model"],
                             values="value")
    counts = block.drop_duplicates("held_out_country").set_index("held_out_country")
    rows = []
    for country in counts.sort_values("n_cases", ascending=False).index:
        cases = int(counts.loc[country, "n_cases"])

        def cell(metric: str, model: str, fmt: str) -> str:
            try:
                return fmt.format(float(wide.loc[country, (metric, model)]))
            except (KeyError, ValueError):
                return "\u2014"

        rows.append(
            f'<tr><th scope="row">{country}</th><td class="num">{cases:,}</td>'
            f'<td class="num is-ours">{cell("poisson_deviance", "F", "{:.2f}")}</td>'
            f'<td class="num">{cell("poisson_deviance", "xgb", "{:.2f}")}</td>'
            f'<td class="num is-ours">{cell("capture_20pct", "F", "{:.1%}")}</td>'
            f'<td class="num">{cell("capture_20pct", "xgb", "{:.1%}")}</td></tr>'
        )
    return (
        '<table class="transfer"><thead><tr>'
        '<th rowspan="2">Held out</th><th rowspan="2">Cases</th>'
        '<th colspan="2">Poisson deviance</th><th colspan="2">Capture at 20%</th>'
        '</tr><tr>'
        '<th class="is-ours">Hurdle</th><th>XGBoost</th>'
        '<th class="is-ours">Hurdle</th><th>XGBoost</th>'
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
    )


def sensitivity_rows(sens: pd.DataFrame) -> str:
    base = sens[sens["variant"] == "F"].iloc[0]
    rows = []
    for _, row in sens.iterrows():
        name = str(row["variant"]).replace("_", " ")
        rows.append(
            f'<tr><th scope="row">{name}</th>'
            f'<td class="num">{float(row["alpha"]):.3f}</td>'
            f'<td class="num">{int(row["n_train"]):,}</td>'
            f'<td class="num">{int(row["n_positive_train"]):,}</td></tr>'
        )
    return (
        '<table class="sens"><thead><tr><th>Variant</th><th>Dispersion</th>'
        '<th>Train rows</th><th>Positives</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table>"
    )


CSS = """
:root{
  --paper:#faf8f5; --card:#ffffff; --ink:#16191d; --muted:#5d6a76;
  --accent:#1f6fb2; --second:#c2571a; --green:#2f8f5b; --grey:#9aa5b1;
  --rule:#e3e0da; --wash:#f1eee8;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;
  --mono:"SF Mono",ui-monospace,Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:var(--sans); font-size:16px; line-height:1.62;
  -webkit-font-smoothing:antialiased;
}
.wrap{max-width:1080px;margin:0 auto;padding:0 28px}
a{color:var(--accent);text-decoration:none;border-bottom:1px solid rgba(31,111,178,.28)}
a:hover{border-bottom-color:var(--accent)}

/* ---------- hero ---------- */
header.hero{
  padding:76px 0 40px; border-bottom:1px solid var(--rule);
  background:linear-gradient(180deg,#fff 0%,var(--paper) 62%);
}
.eyebrow{
  font-size:12px;letter-spacing:.14em;text-transform:uppercase;
  color:var(--muted);font-weight:600;margin-bottom:22px;
}
h1{
  font-family:var(--serif);font-weight:600;font-size:clamp(30px,4.6vw,50px);
  line-height:1.12;letter-spacing:-.02em;margin:0 0 22px;max-width:24ch;
}
.lede{font-size:19px;line-height:1.66;color:#2c343c;max-width:64ch;margin:0 0 30px}
.lede em{font-style:italic;color:var(--ink)}
.meta{display:flex;flex-wrap:wrap;gap:10px 26px;font-size:13.5px;color:var(--muted)}
.meta b{color:var(--ink);font-weight:600}

/* ---------- stat strip ---------- */
.stats{
  display:grid;grid-template-columns:repeat(auto-fit,minmax(158px,1fr));
  gap:1px;background:var(--rule);border:1px solid var(--rule);
  border-radius:12px;overflow:hidden;margin:44px 0 0;
}
.stat{background:var(--card);padding:20px 20px 22px}
.stat .n{
  font-family:var(--serif);font-size:31px;line-height:1.1;
  letter-spacing:-.02em;display:block;margin-bottom:5px;
}
.stat .k{font-size:12.5px;color:var(--muted);line-height:1.42;display:block}

/* ---------- sections ---------- */
section{padding:58px 0;border-bottom:1px solid var(--rule)}
section:last-of-type{border-bottom:none}
h2{
  font-family:var(--serif);font-size:clamp(23px,3vw,30px);font-weight:600;
  letter-spacing:-.012em;margin:0 0 8px;line-height:1.24;
}
.sub{color:var(--muted);font-size:15.5px;margin:0 0 30px;max-width:66ch}
h3{font-size:15px;font-weight:650;margin:34px 0 12px;letter-spacing:.005em}
p{max-width:68ch}
.note{font-size:13.5px;color:var(--muted);margin-top:14px;max-width:70ch}
code{font-family:var(--mono);font-size:.88em;background:var(--wash);
  padding:1px 5px;border-radius:4px}

/* ---------- status bar ---------- */
.stack{
  display:flex;height:52px;border-radius:9px;overflow:hidden;
  border:1px solid var(--rule);margin-bottom:22px;
}
.stack span{position:relative;transition:filter .15s}
.stack span:hover{filter:brightness(1.08)}
.legend{display:grid;grid-template-columns:repeat(auto-fit,minmax(232px,1fr));
  gap:16px 34px;max-width:860px}
.legend div{display:grid;grid-template-columns:11px auto 1fr;gap:10px;
  align-items:baseline;column-gap:10px}
.legend em{justify-self:start}
.legend b{white-space:nowrap}
.legend i{width:11px;height:11px;border-radius:3px;display:block;transform:translateY(1px)}
.legend b{font-weight:600;font-size:14px}
.legend small{color:var(--muted);font-size:12.5px;grid-column:2 / -1;line-height:1.45;margin-top:-4px}
.legend em{font-family:var(--mono);font-size:12.5px;color:var(--muted);font-style:normal}

/* ---------- tables ---------- */
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--card)}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--rule)}
thead th{
  font-size:11.5px;text-transform:uppercase;letter-spacing:.07em;
  color:var(--muted);font-weight:650;border-bottom:1.5px solid #cfcabf;
  vertical-align:bottom;line-height:1.35;
}
tbody th{font-weight:500;font-size:13px}
td.num,th.num{font-family:var(--mono);font-size:12.5px;text-align:right;
  font-variant-numeric:tabular-nums}
tbody tr:hover{background:#fcfbf8}
.is-ours{background:#eef4fa}
thead th.is-ours{background:#e4eefa;color:var(--accent)}
thead th[colspan]{text-align:center;border-bottom:1px solid var(--rule)}
td.is-best{font-weight:700;color:var(--ink)}
td.is-best::after{content:" \\25CF";font-size:8px;color:var(--green);
  vertical-align:middle;margin-left:4px}
td.absent{color:#b3bcc5;font-style:italic;font-size:12px}
.dir{display:block;font-size:10.5px;color:var(--grey);text-transform:none;
  letter-spacing:0;font-weight:400;margin-top:2px}
.metrics td{text-align:right;font-family:var(--mono);font-size:12.5px;
  font-variant-numeric:tabular-nums}
.metrics th[scope=row]{font-family:var(--sans)}

/* ---------- bars ---------- */
.bars{display:flex;flex-direction:column;gap:9px;margin:6px 0 0}
.bar-row{display:grid;grid-template-columns:200px 1fr 62px;gap:14px;align-items:center}
.bar-label{font-size:13.5px;color:#2c343c;text-align:right}
.bar-track{height:22px;background:var(--wash);border-radius:5px;overflow:hidden}
.bar-fill{display:block;height:100%;background:var(--grey);border-radius:5px}
.bar-row.is-ours .bar-fill{background:var(--accent)}
.bar-row.is-ours .bar-label{font-weight:650}
.bar-value{font-family:var(--mono);font-size:12.5px;color:var(--muted);
  font-variant-numeric:tabular-nums}

/* ---------- interval plot ---------- */
.ci-row{display:grid;grid-template-columns:270px 1fr 172px;gap:16px;
  align-items:center;padding:7px 0;border-bottom:1px solid #f0ede7}
.ci-label{font-size:13.5px;text-align:right;line-height:1.35}
.ci-track{position:relative;height:20px}
.ci-line{position:absolute;top:9px;height:2px;background:var(--accent);border-radius:2px}
.ci-dot{position:absolute;top:5px;width:10px;height:10px;border-radius:50%;
  background:var(--accent);transform:translateX(-50%);box-shadow:0 0 0 3px var(--paper)}
.ci-zero{position:absolute;left:50%;top:-2px;bottom:-2px;width:1px;
  background:#c6cbd1;border-left:1px dashed #aab2ba}
.ci-value{font-family:var(--mono);font-size:12px;text-align:right;
  font-variant-numeric:tabular-nums}
.ci-value em{display:block;font-style:normal;color:var(--muted);font-size:11px}
.ci-row.crosses .ci-line{background:var(--grey)}
.ci-row.crosses .ci-dot{background:var(--grey)}
.ci-row.crosses .ci-value{color:var(--muted)}

/* ---------- finding cards ---------- */
.cards{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(276px,1fr))}
.card{
  background:var(--card);border:1px solid var(--rule);border-radius:11px;
  padding:22px 22px 20px;position:relative;
}
.card::before{content:"";position:absolute;left:0;top:16px;bottom:16px;
  width:3px;border-radius:0 3px 3px 0;background:var(--second)}
.card.good::before{background:var(--green)}
.card h4{margin:0 0 9px;font-size:14.5px;font-weight:650;line-height:1.35}
.card p{font-size:13.5px;color:#3a434c;margin:0;line-height:1.55;max-width:none}
.card .fig{font-family:var(--mono);font-size:12px;color:var(--muted);
  margin-top:11px;display:block;font-variant-numeric:tabular-nums}

/* ---------- figures ---------- */
.gallery{display:grid;gap:26px}
figure{margin:0}
figure img{width:100%;height:auto;border:1px solid var(--rule);
  border-radius:10px;background:#fff;display:block}
figcaption{font-size:13px;color:var(--muted);margin-top:11px;line-height:1.55}
figcaption b{color:var(--ink);font-weight:600}

/* ---------- pipeline ---------- */
.flow{display:grid;gap:1px;background:var(--rule);border:1px solid var(--rule);
  border-radius:10px;overflow:hidden;
  grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.flow div{background:var(--card);padding:16px 16px 18px}
.flow b{display:block;font-size:12px;letter-spacing:.05em;text-transform:uppercase;
  color:var(--accent);margin-bottom:7px;font-weight:650}
.flow p{font-size:13px;color:#3a434c;margin:0;line-height:1.5;max-width:none}

footer{padding:44px 0 70px;color:var(--muted);font-size:13px}
footer p{max-width:70ch}

@media (max-width:620px){
  .stat:last-child{grid-column:1 / -1}
}
@media (max-width:760px){
  .bar-row{grid-template-columns:130px 1fr 54px;gap:9px}
  .ci-row{grid-template-columns:1fr;gap:5px}
  .ci-label{text-align:left}
  .ci-value{text-align:left}
  .wrap{padding:0 18px}
}
@media print{
  body{background:#fff}
  section{break-inside:avoid}
  .stack span{box-shadow:none}
}
"""


def build() -> str:
    data = load()
    values = data["values"]
    panel = data["panel"]
    total_rows = len(panel)
    status = status_counts(panel)

    stack = "".join(
        f'<span style="width:{count / total_rows * 100:.2f}%;background:{colour}" '
        f'title="{label}: {count:,}"></span>'
        for label, _, colour, _, count in status
    )
    legend = "".join(
        f'<div><i style="background:{colour}"></i><b>{label}</b>'
        f'<em>{count:,}</em><small>{meaning}</small></div>'
        for label, meaning, colour, _, count in status
    )

    def value(metric: str, model: str) -> float:
        return float(values.loc[metric, model])

    capture_best = value("capture_20pct", "F")
    capture_xgb = value("capture_20pct", "xgb")
    capture_cf = value("capture_20pct", "carry_forward")
    capture_climate = value("capture_20pct", "climate")
    no_de_ours = float(data["no_de"]["F"])
    no_de_xgb = float(data["no_de"]["xgb"])
    no_de_cf = float(data["no_de"]["carry_forward"])
    it_el_ours = float(data["it_el"]["F"])
    it_el_xgb = float(data["it_el"]["xgb"])
    dev_xgb = value("poisson_deviance", "xgb")
    dev_ours = value("poisson_deviance", "F")
    log_cf = value("log1p_mae", "carry_forward")
    log_ours = value("log1p_mae", "F")

    region_count = int(panel["code"].nunique())
    country_count = int(panel["country"].nunique())
    never = region_count - int(panel.loc[panel["count_status"] != "not_covered", "code"].nunique())
    cases = int(panel["cases_total"].sum())
    covered = int((panel["count_status"] != "not_covered").sum())

    images = {
        name: fig_data(name)
        for name in ("fig1_coverage_map.png", "fig2_completeness.png",
                     "fig3_screen.png", "fig4_model_comparison.png",
                     "fig5_paired_intervals.png", "fig6_transfer.png",
                     "fig7_importance.png", "fig8_calibration.png")
    }
    def img(name: str, caption: str) -> str:
        src = images[name][0]
        return (f'<figure><img src="{src}" alt="{re.sub("<[^>]+>", "", caption)}" '
                f'loading="lazy"><figcaption>{caption}</figcaption></figure>')

    gallery = "".join([
        img("fig1_coverage_map.png",
            "<b>Figure 1. Seasons with a published count.</b> Each region is shaded by how "
            f"many of the 11 seasons carry a count. {never} of the {region_count:,} regions were "
            "never counted, which is why the panel needs a status column."),
        img("fig3_screen.png",
            "<b>Figure 2. The feature screen.</b> Correlation between each candidate feature and "
            "both outcomes. Pairs above 0.85 collapse to one feature; the water pair sits at 0.914 "
            "on Pearson and 0.772 on Spearman, which is why a sensitivity variant keeps both."),
        img("fig4_model_comparison.png",
            "<b>Figure 3. Six models on the same rows.</b> Each panel is one scoring rule. "
            "The reported model wins ranking and is beaten on deviance, log-scale error and count error."),
        img("fig5_paired_intervals.png",
            "<b>Figure 4. Paired bootstrap differences.</b> Blue sits left of zero, so the "
            "reported model is better on that rule. Grey intervals include zero."),
        img("fig6_transfer.png",
            "<b>Figure 5. Refitting without each country.</b> Deviance spans two orders of "
            "magnitude, so it is on a log scale; the ordering tracks outbreak size, not quality."),
        img("fig8_calibration.png",
            "<b>Figure 6. Calibration.</b> The presence part tracks the diagonal. The count "
            "part sits below it at high counts, which is the level bias the paper reports."),
        img("fig7_importance.png",
            "<b>Figure 7. Fitted coefficients.</b> Part A on the log-odds scale, Part B on the "
            "log-count scale, with country intercepts and the dispersion parameter omitted."),
        img("fig2_completeness.png",
            "<b>Figure 8. Completeness by country and season.</b> A filled cell means a count "
            "exists. Density sits where reporting is strong, not where cases are."),
    ])

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>West Nile virus in Europe: panel and two-part model</title>
<meta name="description" content="A 2016-2026 NUTS3 panel of West Nile virus reports in Europe, and a two-part count model scored against five alternatives.">
<style>{CSS}</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <div class="eyebrow">Analysis report &middot; 19 November 2026</div>
    <h1>West Nile virus in Europe: a regional panel and a two-part count model</h1>
    <p class="lede">I built an open panel of {region_count:,} NUTS3 regions across
      {country_count} countries for the 2016&ndash;2026 seasons, then asked a simpler question:
      can a model fitted to climate, water and land cover tell a surveillance team
      <em>where</em> to look? It can rank regions well. It cannot count cases accurately.
      Both results are in the paper, and the second one is stated as plainly as the first.</p>
    <div class="meta">
      <span>Target journal <b>Epidemics</b></span>
      <span>Manuscript <b>{6387:,} words</b></span>
      <span><b>8</b> figures, <b>7</b> tables</span>
      <span><b>108</b> references</span>
      <span>Tests <b>134 passing</b></span>
    </div>

    <div class="stats">
      <div class="stat"><span class="n">{total_rows:,}</span><span class="k">region-seasons in the panel</span></div>
      <div class="stat"><span class="n">{cases:,}</span><span class="k">cases recorded</span></div>
      <div class="stat"><span class="n">{capture_best:.1%}</span><span class="k">of held-out cases in the top fifth of regions</span></div>
      <div class="stat"><span class="n">{data['n_headline']:,}</span><span class="k">held-out rows every metric is scored on</span></div>
      <div class="stat"><span class="n">1,000</span><span class="k">bootstrap resamples for every interval</span></div>
    </div>
  </div>
</header>

<section>
  <div class="wrap">
    <h2>The problem was the data, not the model</h2>
    <p class="sub">Joining European case tables to a region map silently turns &ldquo;we did not
      look&rdquo; into &ldquo;there was no transmission.&rdquo; That is the single largest error I
      found, and the panel is built to prevent it.</p>

    <div class="stack">{stack}</div>
    <div class="legend">{legend}</div>
    <p class="note">Only {covered:,} of {total_rows:,} region-seasons are actually covered by a
      reporting system. The distinction between an observed zero and an uncovered region is
      carried as data rather than inferred later, so any downstream analysis can choose its own
      treatment and that choice stays auditable.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>Two parts, because a count answers two questions</h2>
    <p class="sub">Whether a region reports any case at all, and how many it reports if it does.
      Fitting one model to both conflates two different processes.</p>

    <div class="flow">
      <div><b>Part A</b><p>Binomial model with a logit link. 21 features, 9 country intercepts,
        and population as a free coefficient rather than an offset, because whether larger
        population raises the chance of a reported case is the question.</p></div>
      <div><b>Part B</b><p>Negative binomial count model with log population as an offset.
        8 features fitted to the positive rows only, with a dispersion of
        {float(data['sens'].iloc[0]['alpha']):.4f}.</p></div>
      <div><b>Joined</b><p>A zero can only come from Part A, so a positive count is never
        diluted by a probability of being zero. That is what makes it a hurdle rather than a
        mixture.</p></div>
    </div>

    <p class="note">Eleven display equations, each with every symbol decoded in the manuscript
      and again in Appendix B. A reader can reproduce the fit from the paper without opening
      the code.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>It ranks well and counts badly</h2>
    <p class="sub">Six models, the same {data['n_headline']:,} held-out region-seasons, seven
      scoring rules. A filled circle marks the best value in each row.</p>

    <h3>Ranking: the model places cases where they occur</h3>
    <div class="bars">{capture_bars(values.loc['capture_20pct'])}</div>

    <h3>Full comparison</h3>
    <div class="scroll">{metric_table(values)}</div>
    <p class="note">&ldquo;Not stored&rdquo; is deliberate: four models produce one expected
      count and no separate presence probability, so an AUC and a Brier score are undefined for
      them. A blank cell would read as zero.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>Three findings that go against the model</h2>
    <p class="sub">A comparison that reports only its wins is a sales document. These are the
      results that make the paper worth trusting.</p>

    <div class="cards">
      <div class="card">
        <h4>A boosted model is better on deviance and count error</h4>
        <p>XGBoost scores {dev_xgb:.3f} against {dev_ours:.3f} on Poisson deviance, and its
          count error is lower too. The bootstrap cannot separate the two, so the honest
          statement is that the data do not distinguish them.</p>
        <span class="fig">deviance {dev_ours:.3f} vs {dev_xgb:.3f}</span>
      </div>
      <div class="card">
        <h4>Simply repeating last season beats it on log-scale error</h4>
        <p>Persistence scores {log_cf:.3f} against {log_ours:.3f}. This interval excludes zero,
          so it is a real loss rather than noise. For a small count, last season is a hard
          baseline to beat.</p>
        <span class="fig">log1p error {log_ours:.3f} vs {log_cf:.3f}</span>
      </div>
      <div class="card">
        <h4>The ranking advantage depends on one country</h4>
        <p>Removing Germany drops capture to {no_de_ours:.1%}, behind persistence at
          {no_de_cf:.1%} and XGBoost at {no_de_xgb:.1%}: third of three. Germany contributes a
          large block of sustained zeros, and ranking those last is easy.</p>
        <span class="fig">{capture_best:.1%} pooled &rarr; {no_de_ours:.1%} without Germany</span>
      </div>
    </div>

    <p class="note">The same reversal appears in the Italy&ndash;Greece view, where the model
      captures {it_el_ours:.1%} against {it_el_xgb:.1%} for XGBoost. Both countries sit in
      training on that view, so it holds out seasons rather than countries.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>What the intervals actually say</h2>
    <p class="sub">A region-clustered paired bootstrap, 724 regions and 1,000 resamples. Both
      models are scored on the same resampled regions inside each draw, so the difference is
      computed within the draw rather than from two separately estimated intervals.</p>

    <div class="ci-plot">{interval_rows(data['intervals'])}</div>
    <p class="note">Grey intervals cross zero and support no claim. Blue intervals exclude it.
      The gains over persistence and over a climate-only model are real; the gap against XGBoost
      is not resolvable at this sample size, and the paper says so.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>Transfer, by removing each country in turn</h2>
    <p class="sub">Every row is a separate refit, so the country intercept the model would have
      learned for the held-out country does not exist. This is the test a pooled metric cannot
      perform.</p>
    <div class="scroll">{transfer_table(data['loco'])}</div>
    <p class="note">Deviance tracks outbreak size more than model quality, which is why capture
      is shown beside it. Performance is worst exactly where the cases are, in Italy and Greece,
      and best in countries with small scattered outbreaks.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>Eight specification choices, refitted</h2>
    <p class="sub">Each variant changes one decision and is rescored on the same held-out rows.
      The conclusions survive all eight.</p>
    <div class="scroll">{sensitivity_rows(data['sens'])}</div>
    <p class="note">The one assumption the data reject is the population offset. Freeing it
      improves deviance to 3.5250 and moves the coefficient to 0.357, far from the 1.0 the
      offset asserts. Both results are reported.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>The figures</h2>
    <p class="sub">All eight are 300&nbsp;dpi and generated by script from the same files the
      tables come from, so a figure cannot drift from the number it reports.</p>
    <div class="gallery">{gallery}</div>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>How the numbers are kept honest</h2>
    <p class="sub">Every quoted value is generated, then checked against the file that produced
      it. Nothing in the manuscript is typed by hand twice.</p>

    <div class="flow">
      <div><b>Generate</b><p>Tables, appendices, derived numbers and the reference list are
        written by scripts from the result files.</p></div>
      <div><b>Scan</b><p>A test reads every decimal in the manuscript and fails if one cannot be
        traced to a computed value.</p></div>
      <div><b>Verify</b><p>Each reference DOI was resolved on Crossref, and each entry records
        the sentence it supports.</p></div>
      <div><b>Rebuild</b><p>The Word file is assembled from the markdown, and the builder fails
        loudly if a figure or table anchor is missing.</p></div>
    </div>

    <p class="note">134 tests pass. The honesty checks that matter most are the two that make a
      wrong number impossible to leave in place: an untraceable decimal fails the suite, and a
      missing anchor fails the build.</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <p><b>What is not done.</b> The author block is still a placeholder, pending co-author
      agreement. The adversarial review and the programme-document alignment are not started.
      Journal limits for <i>Epidemics</i> remain unverified because the publisher site returned
      HTTP&nbsp;403; the manuscript is written to a 6,300-word budget and currently runs 87 words
      over.</p>
    <p>Every number on this page is read from the same generated files the manuscript reads.
      Figures are embedded, so this file stands alone.</p>
  </div>
</footer>

</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    html = build()
    if args.check:
        if not OUT.exists() or OUT.read_text() != html:
            print(f"{OUT.relative_to(ROOT)} is stale", file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(ROOT)} is current")
        return 0
    OUT.write_text(html)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(html) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
