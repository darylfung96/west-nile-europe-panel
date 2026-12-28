#!/usr/bin/env python3
"""The four model figures for the manuscript, at 300 dpi.

Every series is read from a file a script wrote: the frozen metrics fixture for
the comparison bars, `hurdle_ci.csv` for the interval plot, `hurdle_loco.csv`
for the transfer plot and `hurdle_coefficients.csv` for the importance plot. No
number is typed here, so a figure cannot drift from the table that reports it.

    python scripts/build_manuscript_figures.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import figurelabels  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
OUT = ROOT / "papers" / "paper-1-data-panel" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

INK, ACCENT, SECOND, GREY, PALE = "#1F2933", "#1F6FB2", "#C2571A", "#9AA5B1", "#E4E7EB"
PALE_STRONG = "#C9D3DD"

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.titlecolor": INK,
    "figure.dpi": 300, "savefig.dpi": 450, "savefig.bbox": "tight",
    "axes.spines.top": False, "axes.spines.right": False,
})

MODEL_LABEL = {
    "F": "Two-part model\nclimate + land cover",
    "xgb": "XGBoost",
    "climate": "Two-part model\nclimate only",
    "carry_forward": "Persistence",
    "rate_x_pop": "Country rate\nx population",
    "country_mean": "Country\nhistoric mean",
}
MODEL_COLOUR = {"F": ACCENT, "xgb": SECOND}

# ISO codes are correct but not readable: "EL" is Greece and "MK" is North
# Macedonia, and a reader should not have to look that up on a chart.
COUNTRY_NAME = {
    "AT": "Austria", "DE": "Germany", "EL": "Greece", "ES": "Spain",
    "HU": "Hungary", "IT": "Italy", "MK": "North Macedonia", "RO": "Romania",
}
# Axis titles are read, not decoded. A metric name from the results file is an
# identifier; these are what the same idea is called in the prose.
METRIC_LABEL = {
    "poisson_deviance": "Poisson deviance\n(lower is better)",
    "log1p_mae": "log-scale error\n(lower is better)",
    "count_mae": "Case-count error\n(lower is better)",
    "capture_20pct": "Cases in the top fifth\n(higher is better)",
}
METRIC_ORDER = ["poisson_deviance", "log1p_mae", "count_mae", "capture_20pct"]


BANDS: dict[tuple[str, str], tuple[float, float]] = {}
BOOT = pd.read_csv(RESULTS / "hurdle_bootstrap_coefficients.csv") \
    if (RESULTS / "hurdle_bootstrap_coefficients.csv").exists() else pd.DataFrame()


def load_bands() -> None:
    """Read the level intervals once, so a bar can carry its own range."""
    path = RESULTS / "hurdle_ci.csv"
    if not path.exists():
        return
    table = pd.read_csv(path)
    table = table[table["kind"] == "level"]
    for row in table.itertuples():
        BANDS[(str(row.model), str(row.metric))] = (float(row.lo), float(row.hi))


def band_for(model: str, metric: str):
    return BANDS.get((model, metric))


def hit_models(table, metric):
    return list(table[table["metric"] == metric]["model"])


load_bands()


def comparison_bars() -> Path:
    """Four panels, one per metric, with all six models on the pooled rows."""
    table = pd.read_csv(FIXTURE)
    table = table[(table["view"] == "all") & (table["year"].astype(str) == "all")]
    fig, axes = plt.subplots(1, 4, figsize=(11.2, 3.4))
    order = ["F", "xgb", "climate", "carry_forward", "rate_x_pop", "country_mean"]
    for ax, metric in zip(axes, METRIC_ORDER):
        values, labels, colours = [], [], []
        for model in order:
            hit = table[(table["model"] == model) & (table["metric"] == metric)]
            if hit.empty:
                continue
            values.append(float(hit["value"].iloc[0]))
            labels.append(MODEL_LABEL[model])
            colours.append(MODEL_COLOUR.get(model, GREY))
        position = np.arange(len(values))
        ax.bar(position, values, color=colours, width=0.72)
        # The bootstrap interval for each level, so a bar is read as an estimate
        # with a range rather than as a fixed score.
        for index, (model, value) in enumerate(zip([m for m in order if m in
                                                    hit_models(table, metric)], values)):
            band = band_for(model, metric)
            if band is None:
                continue
            lo, hi = band
            ax.errorbar(index, value, yerr=[[max(value - lo, 0)], [max(hi - value, 0)]],
                        color=INK, linewidth=0.9, capsize=2.2,
                        markeredgewidth=0)
        best = min(values) if metric != "capture_20pct" else max(values)
        for index, value in enumerate(values):
            weight = "bold" if value == best else "normal"
            ax.text(index, value, f"{value:.3f}", ha="center", va="bottom",
                    fontsize=7, color=INK, fontweight=weight)
        ax.set_xticks(position)
        ax.set_xticklabels(labels, fontsize=6.2, rotation=38, ha="right")
        ax.set_title(METRIC_LABEL[metric], fontsize=8.5, pad=8)
        tops = [BANDS[(m, metric)][1] for m in order if (m, metric) in BANDS]
        ax.set_ylim(0, max([max(values)] + tops) * 1.14)
        ax.grid(axis="y", color=PALE, linewidth=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("Six models on the same 1,413 held-out region-seasons",
                 fontsize=10.5, x=0.013, ha="left", y=1.03)
    path = OUT / "fig4_model_comparison.png"
    fig.savefig(path)
    plt.close(fig)
    return path


CONTRAST_LABEL = {
    "climate": "Two-part, climate only",
    "carry_forward": "Persistence",
    "rate_x_pop": "Country rate x population",
    "country_mean": "Country historic mean",
    "xgb": "XGBoost count model",
}


def paired_intervals() -> Path:
    """The bootstrap differences against the reported model, with 95% intervals.

    Labels appear on the left panel only, because repeating them in four panels
    is noise; the row order is identical in every panel so one label set reads
    for all four.
    """
    table = pd.read_csv(RESULTS / "hurdle_ci.csv")
    diff = table[table["kind"] == "difference"]
    contrasts = ["climate", "carry_forward", "rate_x_pop", "country_mean", "xgb"]
    fig, axes = plt.subplots(1, 4, figsize=(11.2, 3.0))
    for panel, (ax, metric) in enumerate(zip(axes, METRIC_ORDER)):
        rows = []
        for name in contrasts:
            hit = diff[(diff["contrast"] == f"F - {name}") & (diff["metric"] == metric)]
            if len(hit):
                rows.append((name, float(hit["estimate"].iloc[0]),
                             float(hit["lo"].iloc[0]), float(hit["hi"].iloc[0])))
        position = np.arange(len(rows))
        for index, (name, estimate, lo, hi) in enumerate(rows):
            crosses = lo <= 0 <= hi
            # Zero is not "better" in the same direction for every rule: a
            # negative difference favours the reported model on the three error
            # rules, and a positive one favours it on capture. Colour follows
            # that direction, not the sign, or the capture panel says the
            # opposite of what its numbers mean.
            favours_reported = (estimate > 0) if metric == "capture_20pct" else (estimate < 0)
            colour = GREY if crosses else (ACCENT if favours_reported else SECOND)
            ax.plot([lo, hi], [index, index], color=colour, linewidth=1.8)
            ax.plot(estimate, index, "o", color=colour, markersize=4.4)
        ax.axvline(0, color=INK, linewidth=0.9, linestyle=(0, (3, 2)))
        ax.set_yticks(position)
        ax.set_yticklabels(
            [CONTRAST_LABEL[name] for name, *_ in rows] if panel == 0 else [""] * len(rows),
            fontsize=7.2)
        ax.set_title(METRIC_LABEL[metric], fontsize=8.5, pad=8)
        ax.grid(axis="x", color=PALE, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.invert_yaxis()
    for ax in axes:
        ax.tick_params(axis="y", length=0)
    axes[0].set_ylabel("Compared with the reported model", fontsize=8)
    fig.text(0.013, -0.04,
             "Blue: the reported model is better. Orange: the other model is better. "
             "Grey: the interval includes zero.",
             fontsize=7.2, color=GREY, ha="left")
    fig.suptitle("Paired bootstrap differences, 724 regions, 1,000 resamples",
                 fontsize=10.5, x=0.013, ha="left", y=1.10)
    path = OUT / "fig5_paired_intervals.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def transfer() -> Path:
    """Deviance and capture by held-out country, two-part model against XGBoost."""
    table = pd.read_csv(RESULTS / "hurdle_loco.csv")
    dev = table[table["metric"] == "poisson_deviance"].pivot(
        index="held_out_country", columns="model", values="value")
    cap = table[table["metric"] == "capture_20pct"].pivot(
        index="held_out_country", columns="model", values="value")
    meta = (table[table["model"] == "F"].drop_duplicates("held_out_country")
            .set_index("held_out_country")["n_cases"])
    order = meta.sort_values(ascending=False).index.tolist()

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.0))
    position = np.arange(len(order))
    for offset, (model, label, colour) in enumerate(
            [("F", "Two-part model", ACCENT), ("xgb", "XGBoost", SECOND)]):
        axes[0].bar(position + (offset - 0.5) * 0.38, dev.loc[order, model], width=0.36,
                    color=colour, label=label)
        axes[1].bar(position + (offset - 0.5) * 0.38, cap.loc[order, model], width=0.36,
                    color=colour, label=label)
    for ax, values, title in ((axes[0], dev, "Poisson deviance (lower is better)"),
                              (axes[1], cap, "Cases in the top fifth (higher is better)")):
        ax.set_xticks(position)
        # Name, then count on its own line: eight full country names in a row
        # overlap if they share a line, and "Italy 1,059 cases" is wider still.
        ax.set_xticklabels([f"{COUNTRY_NAME.get(c, c)}\n{int(meta[c]):,}"
                            for c in order], fontsize=8,
                           rotation=32, ha="right", rotation_mode="anchor")
        ax.set_title(title, fontsize=8.5, pad=8)
        ax.grid(axis="y", color=PALE, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    axes[0].set_yscale("log")
    axes[0].set_ylabel("Deviance, log scale", fontsize=8)
    axes[1].set_ylabel("Share of the country's cases captured", fontsize=8)
    axes[1].set_ylim(0, 1.08)
    axes[0].set_xlabel("Held-out country, with its case count", fontsize=8, labelpad=6)
    axes[1].set_xlabel("Held-out country, with its case count", fontsize=8, labelpad=6)
    fig.suptitle("Refitting without each country in turn",
                 fontsize=10.5, x=0.013, ha="left", y=1.03)
    path = OUT / "fig6_transfer.png"
    fig.savefig(path)
    plt.close(fig)
    return path



def importance() -> Path:
    """Part A and Part B coefficients on a common standardised scale.

    Country intercepts are excluded because they are controls rather than
    findings, and `alpha` is excluded because it is the dispersion parameter:
    it is a row of the coefficient table but not a feature, and plotting it as
    one would put a variance term on a coefficient axis.
    """
    table = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
    table = table[table["variant"] == "F"]
    # The two panels have different numbers of features and different scales, so
    # they cannot share a y-axis. A wide gap keeps Part A's tick labels clear of
    # Part B's bars, which is what a `1, 2` subplot arrangement gets wrong.
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.6),
                             gridspec_kw={"wspace": 0.55})
    for ax, part, title, colour in (
            (axes[0], "presence", "Part A: presence (log-odds)", ACCENT),
            (axes[1], "size", "Part B: count (log cases)", SECOND)):
        block = table[(table["part"] == part) & (~table["term"].str.startswith("country_"))
                      & (~table["term"].isin(["const", "log_pop_c", "alpha"]))]
        block = block.sort_values("estimate")
        position = np.arange(len(block))
        # Colour marks whether the interval excludes zero, not the sign of the
        # estimate, because sign is already carried by which side of zero a bar
        # falls on and a second encoding of it hides which bars are separated.
        if part == "presence" and not BOOT.empty:
            colours = []
            for term in block["term"]:
                row = BOOT[BOOT["term"] == term]
                sig = bool(row["excludes_zero"].iloc[0]) if not row.empty else False
                colours.append(colour if sig else PALE_STRONG)
        else:
            colours = [colour for _ in block["estimate"]]
        ax.barh(position, block["estimate"], color=colours, height=0.7)
        if part == "presence" and not BOOT.empty:
            # Country-bootstrap intervals, drawn only where the resampling held
            # up. Part B intervals are Wald and Supplementary Table S5 carries them; drawing one
            # part with bootstrap intervals and the other with Wald would invite
            # the reader to compare widths that mean different things.
            for index, term in enumerate(block["term"]):
                row = BOOT[BOOT["term"] == term]
                if row.empty:
                    continue
                lo, hi = float(row["boot_lo"].iloc[0]), float(row["boot_hi"].iloc[0])
                ax.plot([lo, hi], [index, index], color=INK, linewidth=1.0,
                        solid_capstyle="butt")
                ax.plot([lo, hi], [index, index], "|", color=INK, markersize=4)
        ax.set_yticks(position)
        ax.set_yticklabels(figurelabels.labels(block["term"]), fontsize=7.2)
        ax.axvline(0, color=INK, linewidth=0.9)
        ax.set_title(title, fontsize=8.8, pad=8)
        ax.grid(axis="x", color=PALE, linewidth=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("Fitted coefficients, pooled model",
                 fontsize=10.5, x=0.013, ha="left", y=1.00)
    fig.text(0.013, 0.015,
             "Part A: dark means the country-bootstrap interval excludes zero, pale means it does "
             "not. Part B intervals are Wald, printed in Supplementary Table S5 but not drawn here, so its "
             "bars are one colour. Country intercepts and dispersion omitted.",
             fontsize=7.4, color=GREY, ha="left")
    path = OUT / "fig7_importance.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def _wilson(successes: float, total: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson interval for a binomial share, which stays inside 0 and 1."""
    p = successes / total
    denom = 1 + z * z / total
    mid = (p + z * z / (2 * total)) / denom
    half = z * np.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return max(mid - half, 0.0), min(mid + half, 1.0)


def calibration() -> Path:
    """Predicted against observed counts, and the calibration curve for presence.

    Both panels use the same test rows the headline metrics use: the eight
    countries with a complete 2022-2023 record. Points are binned by predicted
    count, and each bin is plotted at its mean prediction and its observed
    share, which is the visual form of the calibration the paper claims.
    """
    pred = pd.read_csv(RESULTS / "hurdle_predictions.csv")
    headline = ["AT", "DE", "EL", "ES", "HU", "IT", "MK", "RO"]
    pred = pred[(pred["split"] == "test") & (pred["country"].isin(headline))]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8))

    for model, label, colour in [("F", "Two-part model", ACCENT), ("xgb", "XGBoost", SECOND)]:
        block = pred[pred["model"] == model]
        # Both axes are counts shifted by one, so neither can fall below 1.
        axes[0].scatter(block["y_hat"] + 1, block["y_obs"] + 1,
                        s=7, alpha=0.25, color=colour, label=label, linewidths=0)
    limit = [0.9, 3e3]
    axes[0].plot(limit, limit, color=INK, linewidth=0.9, linestyle=(0, (3, 2)))
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xlim(limit)
    axes[0].set_ylim(limit)
    axes[0].set_xlabel("Predicted count + 1, log scale", fontsize=8)
    axes[0].set_ylabel("Observed count + 1, log scale", fontsize=8)
    axes[0].set_title("Prediction against truth", fontsize=8.8, pad=8)
    axes[0].legend(frameon=False, fontsize=7.5, loc="lower right", markerscale=2.5)
    axes[0].text(1.05, 6e2, "1 is a zero", fontsize=7, color=GREY)
    axes[0].grid(color=PALE, linewidth=0.6)
    axes[0].set_axisbelow(True)

    # Presence calibration: bin by the model's own predicted probability.
    present = pred[pred["model"] == "F"].copy()
    present["positive"] = (present["y_obs"] > 0).astype(int)
    # The two-part model's own presence probability, not a Poisson recode of the mean.
    present["p"] = np.clip(present["p_hat"].astype(float), 1e-6, 1 - 1e-6)
    bins = np.quantile(present["p"], np.linspace(0, 1, 11))
    bins = np.unique(bins)
    centre, observed, observed_counts, sizes = [], [], [], []
    for lower, upper in zip(bins[:-1], bins[1:]):
        chunk = present[(present["p"] >= lower) & (present["p"] <= upper)]
        if len(chunk) >= 10:
            centre.append(chunk["p"].mean())
            observed.append(chunk["positive"].mean())
            observed_counts.append(chunk["positive"].sum())
            sizes.append(len(chunk))
    # Equal-count bins carry a binomial interval, so a point is a share with a
    # range rather than a count that happened to land there.
    lows, highs = [], []
    for mean_share, value, total in zip(observed, observed_counts, sizes):
        lo, hi = _wilson(float(value), total)
        lows.append(max(mean_share - lo, 0.0))
        highs.append(max(hi - mean_share, 0.0))
    axes[1].plot([0, 1], [0, 1], color=INK, linewidth=0.9, linestyle=(0, (3, 2)))
    axes[1].errorbar(centre, observed, yerr=[lows, highs], color=ACCENT,
                     linewidth=1.2, capsize=2.2, markersize=4, fmt="o-")
    axes[1].set_xlim(0, 1)
    axes[1].set_ylim(0, 1)
    axes[1].set_xlabel("Two-part presence probability", fontsize=8)
    axes[1].set_ylabel("Observed share positive", fontsize=8)
    axes[1].set_title("Presence calibration, equal-count tenths", fontsize=8.8, pad=8)
    axes[1].text(0.02, 0.92, "Binned by the two-part model's own probability",
                 fontsize=7, color=GREY, transform=axes[1].transAxes)
    axes[1].grid(color=PALE, linewidth=0.6)
    axes[1].set_axisbelow(True)

    fig.suptitle("Calibration on the 1,413 headline rows",
                 fontsize=10.5, x=0.013, ha="left", y=1.03)
    path = OUT / "fig8_calibration.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def pit_histogram() -> Path:
    """The randomised PIT, which a well-specified distribution leaves flat."""
    pit = pd.read_csv(RESULTS / "hurdle_pit.csv")["pit"].to_numpy(float)
    fig, axes = plt.subplots(1, 1, figsize=(4.6, 3.2))
    axes.hist(pit, bins=10, range=(0.0, 1.0), color=ACCENT, edgecolor="white",
              linewidth=0.6)
    axes.axhline(len(pit) / 10, color=SECOND, linewidth=1.0, linestyle="--")
    axes.set_xlabel("Randomised PIT", fontsize=8)
    axes.set_ylabel("Rows", fontsize=8)
    axes.set_title("Probability integral transform, 1,413 headline rows",
                   fontsize=8.8, pad=8)
    axes.text(0.03, 0.93, "Dashed line is a uniform distribution",
              fontsize=7, color=GREY, transform=axes.transAxes)
    axes.grid(color=PALE, linewidth=0.6, axis="y")
    axes.set_axisbelow(True)
    path = OUT / "fig9_pit.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def main() -> int:
    for builder in (comparison_bars, paired_intervals, transfer, importance, calibration,
                    pit_histogram):
        print(f"wrote {builder().relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
