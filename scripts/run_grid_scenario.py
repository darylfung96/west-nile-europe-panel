#!/usr/bin/env python3
"""Score the frozen model on the full regional grid, absent rows read as zero.

Section 5.8 bounds the coverage bias: the headline set holds only rows a source
reported, so a country-season that published nothing is missing rather than
zero. Refilling the grid puts those rows back and reads them as zeros, which is
the assumption the paper says is wrong but measurable.

    python scripts/run_grid_scenario.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402
from wnv.models import frame as FR  # noqa: E402
from wnv.models import hurdle as H  # noqa: E402
from wnv.models import metrics as M  # noqa: E402

RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
PANEL = ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv"
OUT = RESULTS / "hurdle_grid_scenario.csv"
COVERED = {"total_and_confirmed", "total_only", "observed_zero"}


def scenario(panel: pd.DataFrame, frame: pd.DataFrame, fit, roster: list[str],
             seasons: list[int]) -> dict:
    """Refill one roster's grid, score it, and report the four quantities."""
    # The lag has to be rebuilt for rows the frame never carried: it is the
    # previous season's count, and an unreported previous season reads as zero.
    history = panel[panel["country"].isin(roster)].sort_values(["code", "season"]).copy()
    history["cases_lag1"] = (history.groupby("code")["cases_total"]
                             .shift(1).fillna(0.0))
    grid = history[history["season"].isin(seasons)].copy()
    grid["y"] = grid["cases_total"].fillna(0.0)
    grid.loc[~grid["count_status"].isin(COVERED), "y"] = 0.0
    scored = frame[(frame["country"].isin(roster)) & (frame["season"].isin(seasons))]
    grid = grid.drop_duplicates(subset=["code", "season"])
    grid["hit"] = (grid["cases_total"].fillna(0) > 0).astype(int)
    scored_ids = set(zip(scored["code"], scored["season"]))
    grid["in_frame"] = [(c, s) in scored_ids for c, s in zip(grid["code"], grid["season"])]

    presence, size = fit
    predict = H.predict(presence, grid)
    positive = H.predict(size, grid)
    grid["mu"] = predict * positive
    grid["pi"] = predict
    cases = float(grid["cases_total"].fillna(0).sum())
    shares = []
    for _, block in grid.groupby("season"):
        if block["y"].sum() <= 0:
            continue
        k = max(1, int(np.ceil(0.2 * len(block))))
        shares.append(block.nlargest(k, "mu")["y"].sum() / block["y"].sum())
    return {
        "roster": f"{len(roster)} countries",
        "seasons": f"{min(seasons)}-{max(seasons)}",
        "rows": int(len(grid)),
        "rows_already_in_frame": int(grid["in_frame"].sum()),
        "positives": int(grid["y"].gt(0).sum()),
        "cases": int(cases),
        "prevalence": round(float(grid["y"].gt(0).mean()), 4),
        "capture_20pct": round(float(np.mean(shares)), 4) if shares else float("nan"),
        "poisson_deviance": round(float(M.poisson_deviance(
            grid["y"].to_numpy(float), grid["mu"].to_numpy(float)).mean()), 4),
    }


def main() -> int:
    panel = pd.read_csv(PANEL, low_memory=False)
    frame = FR.build()
    train = frame[frame["split"] == "train"]
    fit = H.fit(train, F.MODEL_F, F.PART_B)

    covered = panel[panel["count_status"].isin(COVERED)]
    roster16 = sorted(covered.loc[covered["season"].between(2016, 2021), "country"].unique())
    headline = list(F.HEADLINE_COUNTRIES)

    rows = [
        scenario(panel, frame, fit, headline, [2022, 2023]),
        scenario(panel, frame, fit, roster16, [2022, 2023]),
    ]
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
