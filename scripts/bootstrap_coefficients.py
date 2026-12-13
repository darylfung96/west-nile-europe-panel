"""Country-clustered bootstrap for the presence and count coefficients.

Why this exists. Part A estimates 32 parameters on 16 countries. The
cluster-robust sandwich cannot support that: the meat is a sum of at most 16
rank-one terms, so the covariance has 17 null directions and statsmodels
inverts it with a generalised inverse. The standard errors read off that matrix
are not a variance estimate, and for 7 of the 32 terms they come out *smaller*
than the uncorrected model-based ones, which clustering cannot cause.

So the interval reported in the paper is a percentile interval from resampling
the 16 countries with replacement and refitting. That is valid however few
clusters there are, because it makes no large-sample claim about the rank of
the meat.

A resampled draw repeats some countries, which would collide on the intercept
labels, so each copy is relabelled `CC__j` and mapped back to `CC` when the
draw is recorded. A draw that fails to converge is skipped and counted.

Run: `make bootstrap-coefficients`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as FT  # noqa: E402
from wnv.models import hurdle as H  # noqa: E402

FRAME = ROOT / "data" / "interim" / "europe" / "model_frame.csv"
OUT = (ROOT / "data" / "interim" / "europe" / "results" / "count-model"
       / "hurdle_bootstrap_coefficients.csv")
OUT_SIZE = OUT.with_name("hurdle_bootstrap_coefficients_size.csv")

SEED = 20261110
RESAMPLES = 400
MIN_DRAWS = 100


def main() -> int:
    frame = pd.read_csv(FRAME, low_memory=False)
    train = frame[frame["split"] == "train"].copy()
    part_b = "--size" in sys.argv
    base = (H.fit_size(train, FT.PART_B) if part_b
            else H.fit_presence(train, FT.MODEL_F))
    base_params = base.result.params.astype(float)

    rng = np.random.default_rng(SEED)
    countries = sorted(train["country"].unique())
    records: list[dict[str, object]] = []
    failed = 0
    for draw in range(RESAMPLES):
        pick = rng.choice(countries, size=len(countries), replace=True)
        pieces = []
        for copy, country in enumerate(pick):
            part = train[train["country"] == country].copy()
            part["country"] = f"{country}__{copy}"
            pieces.append(part)
        try:
            pooled = pd.concat(pieces, ignore_index=True)
            fitted = (H.fit_size(pooled, FT.PART_B) if part_b
                      else H.fit_presence(pooled, FT.MODEL_F))
        except Exception:
            failed += 1
            continue
        for term, value in fitted.result.params.items():
            records.append({"draw": draw,
                            "term": str(term).split("__")[0],
                            "value": float(value)})

    if not records:
        print("no draw converged", file=sys.stderr)
        return 2
    draws = pd.DataFrame(records)
    if draws["draw"].nunique() < MIN_DRAWS:
        print(f"only {draws['draw'].nunique()} draws converged", file=sys.stderr)
        return 2

    rows = []
    for term in base_params.index:
        values = draws.loc[draws["term"] == str(term), "value"]
        if len(values) < MIN_DRAWS:
            continue
        lo, hi = np.percentile(values, [2.5, 97.5])
        rows.append({
            "term": str(term),
            "estimate": float(base_params[term]),
            "boot_lo": float(lo),
            "boot_hi": float(hi),
            "draws": int(len(values)),
            "excludes_zero": bool(lo > 0 or hi < 0),
        })
    table = pd.DataFrame(rows)
    table.to_csv(OUT_SIZE if part_b else OUT, index=False)
    kept = int(draws["draw"].nunique())
    sig = int(table["excludes_zero"].sum())
    target = OUT_SIZE if part_b else OUT
    print(f"wrote {target.relative_to(ROOT)}: {kept} draws, {failed} failed, "
          f"{len(table)} terms, {sig} excluding zero")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
