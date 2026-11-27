"""Plot stage: calibration by decile and predicted against observed by country-year."""

from __future__ import annotations

import pickle
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from wnv.models import frame  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
OUT = EUROPE / "results" / "count-model"
PRED = OUT / "hurdle_predictions.csv"
DPI = 300


def main() -> int:
    preds = pd.read_csv(PRED, low_memory=False)
    head = preds[preds["model"] == "F"].copy()
    if head.empty:
        print("no predictions; run `make hurdle-score`", file=sys.stderr)
        return 2

    fig, ax = plt.subplots(figsize=(5.4, 4.4))
    floor = 0.02
    for year, marker in ((2022, "o"), (2023, "s")):
        block = head[head["season"] == year].copy()
        if block.empty:
            continue
        block["decile"] = pd.qcut(block["y_hat"].rank(method="first"), 10, labels=False)
        agg = block.groupby("decile")[["y_hat", "y_obs"]].mean().clip(lower=floor)
        ax.plot(agg["y_hat"], agg["y_obs"], marker=marker, label=str(year))
    top = max(head["y_hat"].max(), head["y_obs"].max()) * 1.2
    ax.plot([floor, top], [floor, top], linestyle=":", color="grey", linewidth=1, label="perfect")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(floor, top)
    ax.set_ylim(floor, top)
    ax.set_xlabel("Predicted cases, decile mean (log scale)")
    ax.set_ylabel("Observed cases, decile mean (log scale)")
    ax.set_title("Calibration by decile, Model F")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_hurdle_calibration.png", dpi=DPI)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    block = head.groupby(["country", "season"])[["y_hat", "y_obs"]].sum().reset_index()
    for year, marker in ((2022, "o"), (2023, "s")):
        part = block[block["season"] == year]
        ax.scatter(part["y_hat"], part["y_obs"], marker=marker, label=str(year))
        for row in part.itertuples():
            ax.annotate(row.country, (row.y_hat, row.y_obs), fontsize=6,
                        xytext=(2, 2), textcoords="offset points")
    lim = max(block["y_hat"].max(), block["y_obs"].max()) * 1.2
    ax.plot([1, lim], [1, lim], linestyle=":", color="grey", linewidth=1)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1, lim)
    ax.set_ylim(1, lim)
    ax.set_xlabel("Predicted cases by country-year (log scale)")
    ax.set_ylabel("Observed cases by country-year (log scale)")
    ax.set_title("Country-year totals, Model F")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_hurdle_country_year.png", dpi=DPI)
    plt.close(fig)

    print(f"figures -> {OUT.relative_to(ROOT)}/fig_hurdle_calibration.png, fig_hurdle_country_year.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
