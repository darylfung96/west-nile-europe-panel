"""Three figures for Paper 1: coverage map, completeness heatmap, screen bars."""
from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wnv.models import figurelabels  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EU = ROOT / "data/interim/europe"
OUT = ROOT / "papers/paper-1-data-panel/figures"  # the assembler reads here
OUT.mkdir(parents=True, exist_ok=True)

INK, ACCENT, SECOND, GREY = "#1F2933", "#1F6FB2", "#C2571A", "#9AA5B1"
NUMERIC = {"observed_zero", "total_and_confirmed", "total_only", "incomplete_season"}

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.titlecolor": INK,
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})

labels = pd.read_csv(EU / "labels.csv")
labels["has_count"] = labels["count_status"].isin(NUMERIC)

# ---------------------------------------------------------------- figure 1
regions = pd.read_csv(EU / "regions.csv")
seasons = labels.groupby("code")["has_count"].sum().rename("n_seasons")
regions = regions.merge(seasons, left_on="code", right_index=True, how="left").fillna({"n_seasons": 0})

shapes = gpd.read_file(ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson")
key = "NUTS_ID" if "NUTS_ID" in shapes.columns else shapes.columns[0]
shapes = shapes.merge(regions[["code", "n_seasons"]], left_on=key, right_on="code", how="left")

bins = [-0.5, 0.5, 3.5, 6.5, 8.5, 11.5]
cmap = ListedColormap(["#E8EBEE", "#C9D6E3", "#8FB3D0", ACCENT, "#12496F"])
levels = ["none", "1–3", "4–6", "7–8", "9–11"]
shapes["band"] = pd.cut(shapes["n_seasons"].fillna(0), bins=bins, labels=levels)

fig, ax = plt.subplots(figsize=(7.2, 5.4))
for label, colour in zip(levels, cmap.colors):
    part = shapes[shapes["band"] == label]
    if len(part):
        part.plot(ax=ax, color=colour, linewidth=0)
shapes.boundary.plot(ax=ax, color="white", linewidth=0.15)
ax.set_xlim(-25, 45)
ax.set_ylim(34, 71.5)
ax.set_axis_off()
ax.set_title("Seasons with a count or an inferred zero, 2016–2026", loc="left", fontsize=10.5, pad=6)
handles = [Patch(facecolor=c, edgecolor="white", label=l) for c, l in zip(cmap.colors, levels)]
ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=7.5,
          title="Seasons with a count or an inferred zero", title_fontsize=7.5, ncol=1, labelspacing=0.4,
          handlelength=1.2, borderaxespad=0.2)
ax.text(0.0, -0.02, f"{len(regions):,} NUTS3 regions · {regions['n_seasons'].gt(0).sum():,} covered at least once",
        transform=ax.transAxes, fontsize=7.5, color=GREY, va="top")
fig.savefig(OUT / "fig1_coverage_map.png")
plt.close(fig)

# ---------------------------------------------------------------- figure 2
grid = (labels.assign(has=labels["has_count"].astype(int))
        .pivot_table(index="country", columns="season", values="has", aggfunc="mean"))
coverage = grid.mean(axis=1)
silent = sorted(coverage[coverage.fillna(0) == 0].index)
grid = grid.loc[coverage.sort_values(ascending=False).index]
grid = grid.loc[grid.max(axis=1) > 0] * 100

# Country codes are correct and unreadable: "EL" is Greece, "MK" is North
# Macedonia. The panel already carries the names, so the axis uses them.
panel = pd.read_csv(EU / "panel_2016_2026.csv", low_memory=False,
                    usecols=["country", "country_name"])
names = panel.drop_duplicates("country").set_index("country")["country_name"].to_dict()
fig, ax = plt.subplots(figsize=(6.6, 5.4))
im = ax.imshow(grid.to_numpy(), aspect="auto", cmap="Blues", vmin=0, vmax=100)
ax.set_xticks(range(len(grid.columns)), [str(c) for c in grid.columns],
              rotation=45, ha="right", fontsize=8)
ax.set_yticks(range(len(grid.index)),
              [names.get(c, c) for c in grid.index], fontsize=8)
ax.set_xlabel("Season")
ax.set_ylabel("Country")
ax.set_title("Share of regions with a count or an inferred zero", loc="left", fontsize=10.5, pad=6)
# The footnote carries names too, for the same reason the axis does. It is
# wrapped by hand: one long line would stretch the tight bounding box and leave
# the heatmap stranded in whitespace.
silent_names = textwrap.wrap(", ".join(names.get(c, c) for c in silent), 78)
ax.text(0.0, -0.22, f"{len(silent)} further countries never enter this count-coverage frame:",
        transform=ax.transAxes, fontsize=6.8, color=GREY, va="top")
ax.text(0.0, -0.255, "\n".join(silent_names),
        transform=ax.transAxes, fontsize=6.8, color=GREY, va="top", linespacing=1.5)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.tick_params(length=0)
cbar = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
cbar.set_label("Share of the country's regions, per cent", fontsize=8)
cbar.ax.tick_params(labelsize=7)
fig.savefig(OUT / "fig2_completeness.png", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- figure 3
corr = pd.read_csv(EU / "results/correlations.csv")
corr = corr.dropna(subset=["spearman_affected"])
top = corr.reindex(corr["abs_affected"].sort_values(ascending=False).index).head(12).iloc[::-1]
y = np.arange(len(top))
fig, ax = plt.subplots(figsize=(6.6, 4.8))
ax.barh(y + 0.19, top["spearman_affected"], height=0.34, color=ACCENT,
        label="With any case (binary outcome)")
ax.barh(y - 0.19, top["spearman_cases"], height=0.34, color=SECOND,
        label="With the season case count")
ax.set_yticks(y, figurelabels.labels(top["feature"]), fontsize=7.5)
ax.axvline(0, color=INK, linewidth=0.8)
ax.set_xlabel("Spearman correlation")
ax.set_title("Spearman correlation with the outcome, pooled", loc="left", fontsize=10.5, pad=6)
ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 1.0))
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.text(0.99, 0.015, "pooled across countries and seasons; screening only",
        transform=ax.transAxes, fontsize=7, color=GREY, ha="right")
fig.savefig(OUT / "fig3_screen.png")
plt.close(fig)

for name in ("fig1_coverage_map.png", "fig2_completeness.png", "fig3_screen.png"):
    print("wrote", OUT / name)
