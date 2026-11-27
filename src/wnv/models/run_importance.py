"""Importance stage (G6): permutation deltas and block ablation.

Permutation runs on the frozen artefact over the 2022-2023 headline rows,
shuffling inside country-year strata. Block ablation refits the model without a
whole block, which is the only way to see what a block is worth together.
"""

from __future__ import annotations

import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from wnv.models import features as F
from wnv.models import frame, hurdle, metrics

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[3]
EUROPE = ROOT / "data" / "interim" / "europe"
OUT = EUROPE / "results" / "count-model"
FRAME = EUROPE / "model_frame.csv"
FIT = EUROPE / "hurdle_fit.pkl"
SEED = 20261110
N_PERM = 20


def _size_error(y: np.ndarray, mu: np.ndarray) -> float:
    """Mean absolute error in log space, among positive rows.

    Deviance is a poor ranking aid here: one 217-case region can dominate the
    score, and shuffling a feature sometimes lowers the total by chance. A log
    error is bounded and reads as "how far off, multiplicatively".
    """
    return float(np.mean(np.abs(np.log1p(y) - np.log1p(np.clip(mu, 0, None)))))


def shap_like(part: str, fitted, df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Exact per-feature contributions, because both parts are linear on the link scale.

    For a linear predictor, the SHAP value of a feature is its own term:
    `beta_j * (x_ij - mean_j)`. Summing over features plus the intercept gives
    the fitted log-odds or log-mean exactly, so no sampling is involved. The
    reported number is the mean absolute contribution across rows, which is how
    SHAP is usually summarised for a feature ranking.
    """
    params = fitted.result.params
    rows = []
    for col in columns:
        values = pd.to_numeric(df[col], errors="coerce").astype(float)
        mean, sd = fitted.scale[col]
        z = (values - mean) / (sd if sd else 1.0)
        contribution = float(params.get(col, 0.0)) * z
        rows.append({
            "part": part,
            "feature": col,
            "block": _block(col),
            "shap_mean_abs": float(contribution.abs().mean()),
            "shap_mean_signed": float(contribution.mean()),
            "n_rows": int(contribution.notna().sum()),
        })
    return pd.DataFrame(rows).sort_values("shap_mean_abs", ascending=False)


def _strata(df: pd.DataFrame) -> pd.Series:
    return df["country"].astype(str) + "-" + df["season"].astype(str)


def permutation_table(part: str, fitted, df: pd.DataFrame, columns: list[str],
                      rng: np.random.Generator) -> pd.DataFrame:
    y = df["y"].to_numpy(dtype=float)
    if part == "presence":
        base = metrics.presence_scores((y > 0).astype(int),
                                       hurdle.predict(fitted, df))["auc"]
    else:
        positive = y > 0
        base = _size_error(y[positive], hurdle.predict(fitted, df)[positive])

    strata = _strata(df)
    rows = []
    for col in columns:
        deltas = []
        values = df[col].to_numpy(dtype=float)
        index_groups = [idx for idx in df.groupby(strata, sort=False).indices.values()]
        for _ in range(N_PERM):
            shuffled = df.copy()
            draw = values.copy()
            for idx in index_groups:
                draw[idx] = rng.permutation(values[idx])
            shuffled[col] = draw
            pred = hurdle.predict(fitted, shuffled)
            if part == "presence":
                score = metrics.presence_scores((y > 0).astype(int), pred)["auc"]
                deltas.append(base - score)
            else:
                a = y > 0
                score = _size_error(y[a], pred[a])
                deltas.append(score - base)
        rows.append({
            "part": part,
            "feature": col,
            "block": _block(col),
            "delta": float(np.mean(deltas)),
            "delta_lo": float(np.quantile(deltas, 0.025)),
            "delta_hi": float(np.quantile(deltas, 0.975)),
            "n_perm": N_PERM,
        })
    return pd.DataFrame(rows)


def block_permutation(part: str, fitted, df: pd.DataFrame, rng: np.random.Generator,
                      n_perm: int = N_PERM) -> pd.DataFrame:
    """Shuffle a whole block at once, one permutation for every column in it.

    Joint shuffling keeps the relationship between features inside a block, so
    the drop is what the block adds as a group rather than what any single column
    adds alone. Correlated features therefore stop splitting credit.
    """
    y = df["y"].to_numpy(dtype=float)
    if part == "presence":
        base = metrics.presence_scores((y > 0).astype(int), hurdle.predict(fitted, df))["auc"]
    else:
        positive = y > 0
        base = _size_error(y[positive], hurdle.predict(fitted, df)[positive])

    rows = []
    for block, members in F.groups().items():
        cols = [c for c in members if c in df.columns]
        if not cols:
            continue
        deltas = []
        for _ in range(n_perm):
            shuffled = df.copy()
            order = rng.permutation(len(shuffled))
            for col in cols:
                shuffled[col] = df[col].to_numpy()[order]
            pred = hurdle.predict(fitted, shuffled)
            if part == "presence":
                score = metrics.presence_scores((y > 0).astype(int), pred)["auc"]
                deltas.append(base - score)
            else:
                a = y > 0
                deltas.append(_size_error(y[a], pred[a]) - base)
        rows.append({
            "part": part,
            "block": block,
            "n_features": len(cols),
            "perm_delta": float(np.mean(deltas)),
            "perm_lo": float(np.quantile(deltas, 0.025)),
            "perm_hi": float(np.quantile(deltas, 0.975)),
            "n_perm": n_perm,
        })
    return pd.DataFrame(rows)


def block_contribution(shap: pd.DataFrame) -> pd.DataFrame:
    """Sum the per-row contributions inside each block, then average the size."""
    rows = []
    for (part, block), group in shap.groupby(["part", "block"]):
        rows.append({
            "part": part,
            "block": block,
            "n_features": len(group),
            "contrib_mean_abs": float(group["shap_mean_abs"].sum()),
            "contrib_mean_signed": float(group["shap_mean_signed"].sum()),
        })
    return pd.DataFrame(rows)


def _block(col: str) -> str:
    for name, members in F.groups().items():
        if col in members:
            return name
    return "other"


def block_table(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    """Refit the presence part without each block, then score AUC."""
    base_cols = F.MODEL_F
    y = test["y"].to_numpy(dtype=float)
    rows = []
    full = hurdle.fit_presence(train, base_cols)
    base_auc = metrics.presence_scores((y > 0).astype(int), hurdle.predict(full, test))["auc"]
    for block, members in F.groups().items():
        cols = [c for c in base_cols if c not in members]
        if not cols or len(cols) == len(base_cols):
            continue
        fitted = hurdle.fit_presence(train, cols)
        auc = metrics.presence_scores((y > 0).astype(int), hurdle.predict(fitted, test))["auc"]
        rows.append({"part": "presence", "feature": f"block:{block}", "block": block,
                     "delta": float(base_auc - auc), "delta_lo": np.nan,
                     "delta_hi": np.nan, "n_perm": 0})
    return pd.DataFrame(rows)


def main() -> int:
    df = pd.read_csv(FRAME, low_memory=False)
    with FIT.open("rb") as fh:
        payload = pickle.load(fh)
    if payload["data_hash"] != frame.data_hash(df):
        print("frame changed; refit first", file=sys.stderr)
        return 3

    test = df[df["headline"] == 1].copy()
    train = df[df["split"] == "train"].copy()
    rng = np.random.default_rng(SEED)
    parts = payload["models"]["F"]

    presence = permutation_table("presence", parts["presence"], test, F.MODEL_F, rng)
    per_year = []
    for year in sorted(test["season"].unique()):
        block = test[test["season"] == year].copy()
        table = permutation_table("presence", parts["presence"], block, F.MODEL_F, rng)
        table["year"] = int(year)
        per_year.append(table)
    by_year = pd.concat(per_year, ignore_index=True)
    size = permutation_table("size", parts["size"], test, F.PART_B, rng)
    blocks = block_table(train, test)

    out = pd.concat([presence, size, blocks], ignore_index=True)
    out.insert(0, "variant", "F")
    out.to_csv(OUT / "hurdle_importance.csv", index=False)
    by_year.insert(0, "variant", "F")
    by_year.to_csv(OUT / "hurdle_importance_by_year.csv", index=False)

    shap = pd.concat([
        shap_like("presence", parts["presence"], test, F.MODEL_F),
        shap_like("size", parts["size"], test[test["y"] > 0], F.PART_B),
    ], ignore_index=True)
    shap.insert(0, "variant", "F")
    shap.to_csv(OUT / "hurdle_importance_shap.csv", index=False)

    blocks_joint = pd.concat([
        block_permutation("presence", parts["presence"], test, rng),
        block_permutation("size", parts["size"], test[test["y"] > 0], rng),
    ], ignore_index=True)
    grouped = block_contribution(shap)
    block_table_out = blocks_joint.merge(grouped[["part", "block", "contrib_mean_abs",
                                                   "contrib_mean_signed"]],
                                         on=["part", "block"], how="left")
    block_table_out.insert(0, "variant", "F")
    block_table_out.to_csv(OUT / "hurdle_importance_blocks.csv", index=False)

    years = sorted(by_year["year"].unique())
    top = {y: set(by_year[by_year.year == y].nlargest(5, "delta")["feature"]) for y in years}
    overlap = len(top[years[0]] & top[years[1]]) if len(years) == 2 else 0
    print(f"  G4 top-5 overlap {overlap}/5 between {years[0]} and {years[1]}")

    print(f"importance -> {OUT.relative_to(ROOT)}/hurdle_importance.csv")
    print(f"shap-like  -> {OUT.relative_to(ROOT)}/hurdle_importance_shap.csv")
    print(f"blocks     -> {OUT.relative_to(ROOT)}/hurdle_importance_blocks.csv")
    for part in ("presence", "size"):
        top = block_table_out[block_table_out.part == part].nlargest(2, "perm_delta")
        names = ", ".join(f"{r.block} {r.perm_delta:+.3f}" for r in top.itertuples())
        print(f"  {part:8s} block shuffle: {names}")
    for part in ("presence", "size"):
        top = out[(out.part == part) & (~out.feature.str.startswith("block:"))].nlargest(3, "delta")
        names = ", ".join(f"{r.feature} {r.delta:+.3f}" for r in top.itertuples())
        print(f"  {part:8s} top: {names}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
