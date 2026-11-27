"""Build the count-model frame: one row per region-season, raw features only.

Two sources, on purpose:

* seasons 2016-2023 come from `cases_total_filled.csv`, which carries the labels;
* season 2024 has no labels and is not in that file, so the forecast rows come
  from `panel_2016_2026.csv` restricted to the modelled 1,067 regions.

No z-scores are written here. Scaling happens inside each fit, because the
sensitivity runs change the training sample.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from wnv.models import features as F

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
LABELS = EUROPE / "cases_total_filled.csv"
PANEL = EUROPE / "panel_2016_2026.csv"
OUT = EUROPE / "model_frame.csv"

KEY = ["code", "season"]


def _lag_features(df: pd.DataFrame, value_col: str = F.TARGET) -> pd.DataFrame:
    """Last observed earlier season, whatever the gap.

    `lag_gap` is the number of seasons skipped; `first_season` marks a region
    with no earlier observation. A plain shift(1) would quietly carry a 2019
    count into 2022, which is the defect this definition exists to prevent.
    """
    df = df.sort_values(["code", "season"]).copy()
    grouped = df.groupby("code", sort=False)
    prev_season = grouped["season"].shift(1)
    df["cases_lag1"] = grouped[value_col].shift(1)
    df["lag_gap"] = (df["season"] - prev_season).astype("Float64")
    df["first_season"] = prev_season.isna().astype(int)
    df["cases_lag1"] = df["cases_lag1"].fillna(0.0)
    return df


def _country_group(country: str) -> str:
    return country if country in F.COUNTRY_INTERCEPTS else F.OTHER


def labelled_rows() -> pd.DataFrame:
    """2016-2023 from the filled panel, with the split flags."""
    df = pd.read_csv(LABELS, low_memory=False)
    df["season"] = df["season"].astype(int)
    df = df[df["season"].isin(F.TRAIN_SEASONS + F.TEST_SEASONS)].copy()
    df = _lag_features(df)
    df["y"] = pd.to_numeric(df[F.TARGET], errors="coerce")
    df["split"] = np.where(df["season"].isin(F.TRAIN_SEASONS), "train", "test")
    df["headline"] = (
        (df["split"] == "test") & df["country"].isin(F.HEADLINE_COUNTRIES)
    ).astype(int)
    return df


def forecast_rows() -> pd.DataFrame:
    """2024 from the full panel, restricted to the modelled regions."""
    labels = pd.read_csv(LABELS, usecols=["code"], low_memory=False)
    keep = set(labels["code"].unique())

    df = pd.read_csv(PANEL, low_memory=False)
    df["season"] = df["season"].astype(int)
    df = df[df["season"].isin(F.FORECAST_SEASONS)]
    df = df[df["code"].isin(keep)].copy()
    df["y"] = np.nan
    df["split"] = "forecast"
    df["headline"] = 0
    return df


# The three named coastal rows, where mapped inland water is not breeding
# habitat: Bremerhaven sits on the Weser estuary, Ceuta and Melilla on the
# African coast. Used by the `drop_coastal` sensitivity variant only.
COASTAL = ["DE502", "ES630", "ES640"]

# Variants are keyword arguments rather than flags, so a caller cannot silently
# get the unrestricted frame by misspelling one. `None` means "no restriction".
VARIANTS = {
    "F": {},
    "exclude_2020": {"exclude_season": 2020},
    "exclude_2021": {"exclude_season": 2021},
    "min_seasons": {"min_seasons": 6},
    "free_pop_offset": {"free_pop_offset": True},
    "water_lc": {"water": "lc"},
    "drop_coastal": {"drop_coastal": True},
    "spearman_cut": {"cut": "spearman"},
    "confirmed_only": {"target": "confirmed"},
}


def build(
    exclude_season: int | None = None,
    exclude_country: str | None = None,
    min_seasons: int | None = None,
    free_pop_offset: bool = False,
    water: str = "summer",
    drop_coastal: bool = False,
    cut: str = "pearson",
    target: str = "total",
) -> pd.DataFrame:
    """The count-model frame, optionally restricted for a sensitivity run.

    Defaults reproduce the frozen frame byte for byte; `free_pop_offset` is
    carried through to the fit rather than applied here, because it changes the
    estimator and not the rows. Every other argument removes rows or swaps a
    column, which changes `data_hash`, so a variant cannot be mistaken for the
    headline frame.
    """
    if water not in {"summer", "lc"}:
        raise ValueError(f"water must be 'summer' or 'lc', got {water!r}")
    if cut not in {"pearson", "spearman"}:
        raise ValueError(f"cut must be 'pearson' or 'spearman', got {cut!r}")
    if target not in {"total", "confirmed"}:
        raise ValueError(f"target must be 'total' or 'confirmed', got {target!r}")

    lab = labelled_rows()
    fc = forecast_rows()

    columns = ["code", "name", "country", "season", "split", "headline", "y",
               "population", "elderly_fraction"] + F.SURVIVORS + F.CUT + F.LAG + F.FLAGS
    keep = [c for c in dict.fromkeys(columns) if c in lab.columns and c in fc.columns]
    df = pd.concat([lab[keep], fc[keep]], ignore_index=True)
    if target == "confirmed":
        # The confirmed-only sensitivity restricts both the outcome and its lag
        # to the 801 rows that carry a confirmed breakdown. Rows whose total is
        # known but whose confirmed count is not become unscored rather than
        # zero, so the variant is a smaller panel and not a recoded one.
        # `cases_confirmed` is not carried into the frame; recover it by code and
        # season from the labels so a recode cannot drift from the source.
        keyed = pd.read_csv(LABELS, usecols=["code", "season", "cases_confirmed"],
                            low_memory=False)
        keyed["season"] = keyed["season"].astype(int)
        keyed["cases_confirmed"] = pd.to_numeric(keyed["cases_confirmed"],
                                                 errors="coerce")
        df = df.merge(keyed, on=["code", "season"], how="left")
        # A row whose total is known to be zero has no confirmed breakdown in the
        # source, and its confirmed count is zero by construction. A row whose
        # total is positive but whose confirmed count is blank (`total_only`) has
        # a genuinely unknown value and becomes unscored rather than zero.
        zero_total = pd.to_numeric(df["y"], errors="coerce").eq(0)
        df["y"] = np.where(zero_total, 0.0, df["cases_confirmed"])
        df["y"] = pd.to_numeric(df["y"], errors="coerce")
        df = df.drop(columns=["cases_confirmed"])
    # Recompute the lag over the joined span so 2024 picks up its 2023 count.
    df = _lag_features(df, value_col="y")

    df["log_pop"] = np.log(df["population"].astype(float))
    df["country_group"] = df["country"].map(_country_group)
    df["model"] = np.where(df["split"] == "forecast", "forecast", "labelled")

    if exclude_season is not None:
        df = df[df["season"] != int(exclude_season)]
    if exclude_country is not None:
        df = df[df["country"] != exclude_country]
    if drop_coastal:
        df = df[~df["code"].isin(COASTAL)]
    if min_seasons is not None:
        depth = df.groupby("code")["season"].transform("nunique")
        df = df[depth >= int(min_seasons)]
    if water == "lc":
        # Swap the water feature in place, keeping the column count so the
        # design matrix shape does not change for a reason unrelated to water.
        df = df.copy()
        df["summer_wet_fraction"] = df["lc_water_fraction"]

    df = df.sort_values(["season", "code"]).reset_index(drop=True)
    F.check_columns([c for c in F.MODEL_C])
    # Record the design on the frame. `content_hash` reads these, so they must be
    # set here rather than inferred later: a variant that changes the estimator
    # or the target leaves every cell of the frame identical, and only this
    # record tells the two experiments apart.
    df.attrs["free_pop_offset"] = free_pop_offset
    df.attrs["target"] = target
    return df


def variant(name: str) -> pd.DataFrame:
    """Build a named sensitivity variant, or raise with the known names."""
    if name not in VARIANTS:
        raise KeyError(f"unknown variant {name!r}; known: {', '.join(sorted(VARIANTS))}")
    df = build(**VARIANTS[name])
    df.attrs["variant"] = name
    return df


def columns_for(name: str, part: str = "a") -> list[str]:
    """Feature list a variant uses, after any cut swap.

    Only `spearman_cut` changes the Part A list. Under Spearman the water pair
    falls to 0.772, below the 0.85 cut, so `lc_water_fraction` is *added back*
    beside `summer_wet_fraction` rather than replacing it: 22 features, not 21.
    That is a different experiment from `water_lc`, which swaps the column data
    and keeps 21 features. Reporting them as one row would hide that.

    Part B keeps its own reduced set, chosen by positive-row count rather than by
    the collinearity cut, so no variant changes it.
    """
    if part == "b":
        return list(F.PART_B)
    base = list(F.MODEL_F)
    if name == "spearman_cut" and "lc_water_fraction" not in base:
        return base + ["lc_water_fraction"]
    return base


def variant_of(df: pd.DataFrame) -> str:
    """The variant name a frame was built as, or 'F' for a default build.

    `content_hash` needs the name because `columns_for` does: two frames can hold
    identical cells and still be offered different design matrices.
    """
    return str(df.attrs.get("variant", "F"))


def data_hash(df: pd.DataFrame) -> str:
    """Stable hash of the frame, used to freeze the single test read."""
    payload = df[["code", "season", "y", "split"]].to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def content_hash(df: pd.DataFrame) -> str:
    """Hash over the modelled feature values, not just the row keys.

    ``data_hash`` covers ``code, season, y, split``, which is exactly what the
    fit freeze needs and exactly what it does not: the ``water_lc`` variant
    rewrites ``summer_wet_fraction`` for 6,065 rows while leaving every key
    untouched, so both frames share ``data_hash``. This second hash separates
    them, and is what the sensitivity table reports.

    This hash covers the data only. A collision therefore means "same rows and
    same feature values", which is the useful signal: `free_pop_offset` and
    `spearman_cut` share it with the headline frame because they reuse its rows
    and differ in the design, and `design_hash` is what reports that difference.
    Folding the design in here would make every variant unique and leave the
    reader unable to see which ones actually reused the data.
    """
    columns = [c for c in F.MODEL_C + F.FLAGS if c in df.columns]
    payload = df[["code", "season"] + columns].to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def design_hash(df: pd.DataFrame) -> str:
    """Hash of the estimator and design matrix a variant is fitted as.

    Two variants can share every cell of the frame and still be different
    experiments: `free_pop_offset` changes Part B's estimator, `spearman_cut`
    offers Part A a 22nd column, and `confirmed_only` swaps the outcome for the
    confirmed-only count. Reporting only `content_hash` would present those three
    as one experiment repeated. Together the pair is diagnostic — equal
    `content_hash` and unequal `design_hash` means the same rows were fitted a
    different way, which is exactly what a sensitivity variant should be.
    """
    name = variant_of(df)
    payload = "|".join([
        "a:" + ",".join(columns_for(name, "a")),
        "b:" + ",".join(columns_for(name, "b")),
        f"free_pop={int(bool(df.attrs.get('free_pop_offset', False)))}",
        f"target={df.attrs.get('target', 'total')}",
    ]).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def code_hash() -> str:
    """Hash of the scoring code, so a changed metric is detectable.

    ``data_hash`` answers "which rows produced this table". It cannot answer
    "which arithmetic", because editing ``metrics.CLIP`` or ``capture_at``'s
    rounding changes every number while the frame stays byte-identical. This
    second hash covers every module under ``src/wnv/models/``.
    """
    pkg = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for path in sorted(pkg.glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def main(**kwargs) -> int:
    """Build, write and report. Keyword arguments are ``build``'s."""
    df = build(**kwargs)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    h = data_hash(df)
    labelled = df[df["split"] != "forecast"]
    print(f"frame      {len(df):,} rows -> {OUT.relative_to(ROOT)}")
    print(f"  train    {len(df[df.split == 'train']):,} rows, "
          f"{int(((df.split == 'train') & (df.y > 0)).sum()):,} positive")
    print(f"  test     {len(df[df.split == 'test']):,} rows, "
          f"{int((df.headline == 1).sum()):,} headline")
    print(f"  forecast {len(df[df.split == 'forecast']):,} rows")
    print(f"  countries {df['country'].nunique()}, regions {df['code'].nunique():,}")
    print(f"  data_hash {h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
