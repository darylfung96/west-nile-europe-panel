"""Plain figures for the count model: prediction against truth, presence, importance.

These are the pictures a reader needs before any metric table. Each one is
written to `data/interim/europe/results/count-model/figures/`.
"""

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
from sklearn.metrics import roc_curve  # noqa: E402

from . import figurelabels  # noqa: E402

from wnv.models import frame  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
RES = EUROPE / "results" / "count-model"
OUT = RES / "figures"
DPI = 200
INK = "#1F2933"
ACCENT = "#1F6FB2"
SECOND = "#C2571A"
GREY = "#9AA5B1"


def _save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=DPI, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def cases_vs_truth(head: pd.DataFrame) -> None:
    """Regions with cases on a log scatter; the 1,206 zeros summarised in text.

    Plotting 1,206 zero rows under a log axis hides every positive row in a
    vertical smear, so the zeros carry a one-line summary instead of a marker.
    """
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    zeros = head[head["y_obs"] == 0]
    positive = head[head["y_obs"] > 0]
    for year, colour, marker in ((2022, ACCENT, "o"), (2023, SECOND, "s")):
        part = positive[positive["season"] == year]
        ax.scatter(np.clip(part["y_hat"], 1e-3, None), part["y_obs"], s=26, alpha=0.7,
                   color=colour, marker=marker, linewidths=0, label=f"{year}: {len(part)} regions")
    lim = (0.8, 400)
    ax.plot(lim, lim, color=INK, linewidth=0.9, linestyle="--")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-3, 400)
    ax.set_ylim(*lim)
    ax.set_xlabel("Predicted cases")
    ax.set_ylabel("Observed cases")
    ax.set_title("Prediction against truth, regions with cases")
    worst = positive.loc[positive["y_obs"].idxmax()]
    ax.annotate(f"{worst['country']}: {int(worst['y_obs'])} cases, predicted {worst['y_hat']:.1f}",
                xy=(worst["y_hat"], worst["y_obs"]), xytext=(-16, 12),
                textcoords="offset points", fontsize=8, ha="right",
                arrowprops=dict(arrowstyle="-", color=GREY, linewidth=0.7))
    ax.text(0.03, 0.97,
            f"on the dashed line = exact\nabove = under-prediction ({100 * (positive['y_hat'] < positive['y_obs']).mean():.0f}% of these rows)\n"
            f"below = over-prediction",
            transform=ax.transAxes, va="top", fontsize=8, color=GREY)
    below_one = (zeros["y_hat"] < 1).mean()
    ax.text(0.03, 0.06,
            f"{len(zeros):,} rows had no cases: median prediction {zeros['y_hat'].median():.3f},"
            f" {100 * below_one:.0f}% below one case",
            transform=ax.transAxes, fontsize=8, color=INK)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    _save(fig, "fig_cases_vs_truth.png")


def presence_vs_truth(head: pd.DataFrame, p: pd.Series) -> None:
    y = (head["y_obs"] > 0).astype(int)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4))
    fpr, tpr, _ = roc_curve(y, p.to_numpy())
    from sklearn.metrics import roc_auc_score
    ax1.plot(fpr, tpr, color=ACCENT, linewidth=1.6,
             label=f"Model F, AUC {roc_auc_score(y, p.to_numpy()):.3f}")
    ax1.plot([0, 1], [0, 1], color=GREY, linewidth=0.8, linestyle="--", label="chance")
    ax1.set_xlabel("False positives (share of zero regions flagged)")
    ax1.set_ylabel("True positives (share of case regions caught)")
    ax1.set_title("Presence: how well cases are ranked")
    ax1.legend(frameon=False, loc="lower right", fontsize=8)

    pv = p.to_numpy()
    yv = y.to_numpy()
    groups = [pv[yv == 0], pv[yv == 1]]
    parts = ax2.violinplot(groups, positions=[0, 1], showmedians=True, widths=0.7)
    for body, colour in zip(parts["bodies"], (GREY, SECOND)):
        body.set_facecolor(colour)
        body.set_alpha(0.55)
    ax2.set_xticks([0, 1], [f"no cases\nn={int((y == 0).sum())}",
                           f"cases\nn={int((y == 1).sum())}"])
    ax2.set_ylabel("Predicted probability of at least one case")
    ax2.set_title("Presence: the two groups it separates")
    ax2.text(0.02, 0.97, "a useful model puts the right-hand\ndistribution higher than the left",
             transform=ax2.transAxes, va="top", fontsize=8, color=GREY)
    _save(fig, "fig_presence_vs_truth.png")


def importance(table: pd.DataFrame, part: str, name: str, xlabel: str, title: str) -> None:
    block = table[(table.part == part) & (~table.feature.str.startswith("block:"))].copy()
    block = block.sort_values("delta").tail(12)
    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    colours = [SECOND if v < 0 else ACCENT for v in block["delta"]]
    named = figurelabels.labels(block["feature"])
    ax.barh(named, block["delta"], color=colours, height=0.65)
    err_lo = block["delta"] - block["delta_lo"]
    err_hi = block["delta_hi"] - block["delta"]
    ax.errorbar(block["delta"], named, xerr=[err_lo, err_hi], fmt="none",
                ecolor=INK, elinewidth=0.8, capsize=2)
    ax.axvline(0, color=INK, linewidth=0.8)
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    ax.text(0.98, 0.02, "bars right of zero help the model\nbars left of zero hurt it",
            transform=ax.transAxes, ha="right", fontsize=8, color=GREY)
    _save(fig, name)


def permutation_vs_shap(res: Path) -> None:
    """Two views side by side: how much accuracy depends on a feature, and how much it moves rows."""
    perm = pd.read_csv(res / "hurdle_importance.csv")
    shap = pd.read_csv(res / "hurdle_importance_shap.csv")
    perm = perm[(perm.part == "presence") & (~perm.feature.str.startswith("block:"))]
    shap = shap[shap.part == "presence"]
    merged = perm.merge(shap, on="feature").sort_values("delta")
    merged = merged.tail(12)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 5.0), sharey=True)
    shared = figurelabels.labels(merged["feature"])
    ax1.barh(shared, merged["delta"], color=ACCENT, height=0.65,
             xerr=[merged["delta"] - merged["delta_lo"], merged["delta_hi"] - merged["delta"]],
             error_kw=dict(ecolor=INK, elinewidth=0.8, capsize=2))
    ax1.set_xlabel("AUC lost when shuffled")
    ax1.set_title("Does accuracy depend on it?")
    ax1.axvline(0, color=INK, linewidth=0.8)

    ax2.barh(shared, merged["shap_mean_abs"], color=SECOND, height=0.65)
    ax2.set_xlabel("Mean size of its contribution (log-odds)")
    ax2.set_title("How much does it move predictions?")
    fig.suptitle("Presence: two importance questions, same model", fontsize=11)
    _save(fig, "fig_importance_permutation_vs_shap.png")


def blocks(res: Path) -> None:
    """Joint block shuffle: what a whole family of features is worth together."""
    table = pd.read_csv(res / "hurdle_importance_blocks.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4))
    specs = [("presence", "AUC lost when the block is shuffled", "Presence"),
             ("size", "Log error added when the block is shuffled", "Size, positive rows only")]
    for ax, (part, xlabel, title) in zip(axes, specs):
        block = table[table.part == part].sort_values("perm_delta")
        colours = [SECOND if v < 0 else ACCENT for v in block["perm_delta"]]
        ax.barh(block["block"], block["perm_delta"], color=colours, height=0.6,
                xerr=[block["perm_delta"] - block["perm_lo"], block["perm_hi"] - block["perm_delta"]],
                error_kw=dict(ecolor=INK, elinewidth=0.8, capsize=2))
        ax.axvline(0, color=INK, linewidth=0.8)
        ax.set_xlabel(xlabel)
        ax.set_title(title)
        top = float(max(block["perm_hi"].max(), 0)) * 1.45
        ax.set_xlim(min(float(block["perm_lo"].min()), 0) * 1.4, top)
        for row in block.itertuples():
            ax.text(top * 0.97, row.block, f"{row.perm_delta:+.3f}",
                    va="center", ha="right", fontsize=8.5, color=INK)
    fig.suptitle("Whole blocks shuffled at once, keeping the features inside each block together",
                 fontsize=10.5)
    _save(fig, "fig_importance_blocks.png")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    preds = pd.read_csv(RES / "hurdle_predictions.csv", low_memory=False)
    head = preds[preds["model"] == "F"].copy()
    df = pd.read_csv(EUROPE / "model_frame.csv", low_memory=False)
    with (EUROPE / "hurdle_fit.pkl").open("rb") as fh:
        payload = pickle.load(fh)
    if payload["data_hash"] != frame.data_hash(df):
        print("frame changed; refit first", file=sys.stderr)
        return 3

    from wnv.models import hurdle

    test = df[df["headline"] == 1].copy()
    p = pd.Series(hurdle.predict(payload["models"]["F"]["presence"], test), index=test.index)

    cases_vs_truth(head)
    presence_vs_truth(head, p)
    table = pd.read_csv(RES / "hurdle_importance.csv")
    importance(table, "presence", "fig_importance_presence.png",
               "AUC lost when the feature is shuffled",
               "Which features decide whether cases appear")
    permutation_vs_shap(RES)
    blocks(RES)
    importance(table, "size", "fig_importance_size.png",
               "Log-error added when the feature is shuffled",
               "Which features decide how many cases appear")

    print(f"figures -> {OUT.relative_to(ROOT)}")
    for name in ("fig_cases_vs_truth.png", "fig_presence_vs_truth.png",
                 "fig_importance_presence.png", "fig_importance_size.png",
                 "fig_importance_permutation_vs_shap.png", "fig_importance_blocks.png"):
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
