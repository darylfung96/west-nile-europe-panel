"""Run the 9 sensitivity variants and write one metrics row per variant per metric.

Each variant rebuilds the frame, refits both parts and scores the same frozen
test seasons. `tests/test_sensitivity.py` asserts that the unrestricted row
reproduces the frozen fixture, so a variant cannot quietly be measuring a
different model.

Run: `make sensitivity`.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402
from wnv.models import frame, hurdle, metrics  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)

OUT = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
K = 0.20

ORDER = ["F", "exclude_2020", "exclude_2021", "min_seasons", "free_pop_offset",
         "water_lc", "drop_coastal", "spearman_cut", "confirmed_only"]

METRICS = ("poisson_deviance", "log1p_mae", "count_mae", "capture_20pct")


def score_variant(name: str) -> dict[str, object]:
    """Refit one variant and score its headline test rows."""
    df = frame.variant(name)
    columns = frame.columns_for(name)
    train = df[df["split"] == "train"].copy()
    test = df[(df["headline"] == 1) & (df["y"].notna())].copy()
    if test.empty:
        raise SystemExit(f"variant {name!r} has no headline test rows")

    # Part B keeps its own 8 features; only the `spearman_cut` variant swaps a
    # water column, and only in the Part A list. Filtering Part B against Model
    # F's features would silently drop most of it and change alpha.
    free_pop = bool(frame.VARIANTS[name].get("free_pop_offset", False))
    presence, size = hurdle.fit(
        train, columns,
        part_b=frame.columns_for(name, part="b"),
        free_pop_offset=free_pop,
    )
    pred = hurdle.predict_count(presence, size, test)["y_hat"].to_numpy(float)
    y = test["y"].to_numpy(float)

    row: dict[str, object] = {
        "variant": name,
        "data_hash": frame.data_hash(df),
        "content_hash": frame.content_hash(df),
        "design_hash": frame.design_hash(df),
        "code_hash": frame.code_hash(),
        "n_train": int(len(train)),
        "n_positive_train": int((train["y"] > 0).sum()),
        "n_test": int(len(test)),
        "cases_test": int(y.sum()),
        "alpha": float(size.result.params.iloc[-1]),
        "gamma_log_pop": float(presence.result.params["log_pop_c"]),
        # Part B's population coefficient is only free in one variant. Recording
        # it for every row keeps the column shape fixed and shows what the
        # default offset is asserting: the free variant fits well below one.
        "beta_log_pop_size": (float(size.result.params["log_pop_c"])
                              if free_pop else float("nan")),
        "converged": bool(presence.result.converged and size.result.converged),
    }
    row["poisson_deviance"] = metrics.mean_deviance(y, pred)
    row["log1p_mae"] = metrics.log1p_mae(y, pred)
    row["count_mae"] = metrics.count_mae(y, pred)
    row["capture_20pct"] = metrics.capture_at(y, pred, K, test["season"].to_numpy())
    return row


def unrestricted_check(rows: pd.DataFrame) -> None:
    """The unrestricted variant must reproduce the fixture to 0.0005."""
    if not FIXTURE.exists():
        print("fixture missing; skipping the reproduction check", file=sys.stderr)
        return
    frozen = pd.read_csv(FIXTURE)
    frozen = frozen[(frozen["model"] == "F") & (frozen["view"] == "all")
                    & (frozen["year"].astype(str) == "all")]
    base = rows[rows["variant"] == "F"].iloc[0]
    for metric in METRICS:
        hit = frozen[frozen["metric"] == metric]
        if hit.empty:
            continue
        want, got = float(hit["value"].iloc[0]), float(base[metric])
        if abs(want - got) > 5e-4:
            raise SystemExit(
                f"unrestricted {metric} is {got:.6f}, fixture says {want:.6f}; "
                "the variant harness is not reproducing the headline model")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ORDER:
        row = score_variant(name)
        rows.append(row)
        print(f"{name:<18} deviance {row['poisson_deviance']:.4f}  "
              f"capture {row['capture_20pct']:.4f}  alpha {row['alpha']:.3f}")
    table = pd.DataFrame(rows)
    unrestricted_check(table)
    path = OUT / "hurdle_sensitivity.csv"
    table.to_csv(path, index=False)
    print(f"wrote {path.relative_to(ROOT)} ({len(table)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
