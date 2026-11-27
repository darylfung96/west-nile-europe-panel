"""Two-part count model: presence, then size.

Part A is a binomial GLM on every training row, with log population as a free
covariate because presence does not plausibly scale at unit elasticity. Part B
is a negative binomial on the positive rows only, with log population as an
offset because size should scale with population among affected regions.

Standard errors are clustered on country. Rows are not independent: a region
contributes 6 seasons and a country contributes its whole region set.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import NegativeBinomial

from wnv.models import features as F


def design(
    df: pd.DataFrame,
    columns: list[str],
    intercepts: list[str],
    scale: dict[str, tuple[float, float]] | None = None,
) -> tuple[pd.DataFrame, dict[str, tuple[float, float]]]:
    """Z-scored features plus country dummies, `other` as the reference level."""
    scale = dict(scale or {})
    out = pd.DataFrame(index=df.index)
    for col in columns:
        values = pd.to_numeric(df[col], errors="coerce").astype(float)
        if col not in scale:
            scale[col] = (values.mean(), values.std(ddof=1))
        mean, sd = scale[col]
        out[col] = (values - mean) / (sd if sd and np.isfinite(sd) else 1.0)
    for country in intercepts:
        out[f"country_{country}"] = (df["country"] == country).astype(float)
    out["const"] = 1.0
    return out, scale


def population_term(df: pd.DataFrame, columns: list[str]) -> pd.Series:
    """Centred log population, so the intercept keeps a meaning."""
    log_pop = np.log(df["population"].astype(float))
    if "log_pop" in columns:
        return log_pop - log_pop.mean()
    return log_pop - log_pop.mean()


@dataclass
class FittedPart:
    name: str
    columns: list[str]
    intercepts: list[str]
    scale: dict[str, tuple[float, float]]
    pop_mean: float
    result: object
    n_obs: int = 0
    extra: dict = field(default_factory=dict)
    free_pop: bool = False

    def design(self, df: pd.DataFrame) -> pd.DataFrame:
        out, _ = design(df, self.columns, self.intercepts, self.scale)
        if self.free_pop:
            out["log_pop_c"] = np.log(df["population"].astype(float)) - self.pop_mean
        return out


def active_intercepts(df: pd.DataFrame, intercepts: list[str]) -> list[str]:
    """Keep only the country dummies this subset of rows can identify.

    A variant that drops every Turkish region, or restricts to 8 countries,
    leaves an all-zero dummy column. statsmodels then returns a singular
    Hessian, and the clustered covariance fails. Dropping the empty levels is
    the fix that keeps the fit meaning the same thing; adding a ridge would
    change the estimator instead.
    """
    return [c for c in intercepts if (df["country"] == c).any()]


def fit_presence(train: pd.DataFrame, columns: list[str]) -> FittedPart:
    """Part A: binomail GLM, log population free, clustered on country."""
    df = train[train["y"].notna()].copy()
    intercepts = active_intercepts(df, F.COUNTRY_INTERCEPTS)
    X, scale = design(df, columns, intercepts)
    log_pop = np.log(df["population"].astype(float))
    pop_mean = float(log_pop.mean())
    X["log_pop_c"] = log_pop - pop_mean
    y = (df["y"] > 0).astype(int)
    model = sm.GLM(y, X, family=sm.families.Binomial())
    result = model.fit(cov_type="cluster", cov_kwds={"groups": df["country"]})
    return FittedPart("presence", columns, intercepts, scale, pop_mean,
                      result, int(len(df)))


def fit_size(train: pd.DataFrame, columns: list[str],
             free_pop_offset: bool = False) -> FittedPart:
    """Part B: NB2 on positive rows only, log population as an offset.

    ``free_pop_offset`` swaps the offset for a free coefficient. The offset says
    size grows at unit elasticity with population; the free version lets the
    data choose, and the gap between the two estimates is what the sensitivity
    row reports.
    """
    df = train[(train["y"].notna()) & (train["y"] > 0)].copy()
    intercepts = active_intercepts(df, F.PART_B_INTERCEPTS)
    X, scale = design(df, columns, intercepts)
    log_pop = np.log(df["population"].astype(float))
    pop_mean = float(log_pop.mean())
    y = df["y"].astype(float)
    if free_pop_offset:
        X["log_pop_c"] = log_pop - pop_mean
        model = NegativeBinomial(y, X)
    else:
        model = NegativeBinomial(y, X, offset=log_pop)
    result = model.fit(disp=0, maxiter=500,
                       cov_type="cluster", cov_kwds={"groups": df["country"]})
    return FittedPart("size", columns, intercepts, scale, pop_mean,
                      result, int(len(df)), free_pop=free_pop_offset)


def predict(part: FittedPart, df: pd.DataFrame) -> np.ndarray:
    """Mean response for each row, on the response scale."""
    X = part.design(df)
    if part.name == "presence" or part.free_pop:
        X["log_pop_c"] = np.log(df["population"].astype(float)) - part.pop_mean
        return np.asarray(part.result.predict(X), dtype=float)
    offset = np.log(df["population"].astype(float))
    return np.asarray(part.result.predict(X, offset=offset), dtype=float)


def fit(train: pd.DataFrame, columns: list[str], part_b: list[str] | None = None,
        free_pop_offset: bool = False) -> tuple[FittedPart, FittedPart]:
    return (fit_presence(train, columns),
            fit_size(train, part_b if part_b is not None else F.PART_B,
                     free_pop_offset=free_pop_offset))


def predict_count(presence: FittedPart, size: FittedPart, df: pd.DataFrame) -> pd.DataFrame:
    """The hurdle mean, with both parts kept for reporting."""
    p = predict(presence, df)
    mu = predict(size, df)
    return pd.DataFrame({
        "p_hat": np.clip(p, 1e-9, 1 - 1e-9),
        "mu_hat": np.clip(mu, 1e-9, None),
        "y_hat": np.clip(p, 1e-9, 1 - 1e-9) * np.clip(mu, 1e-9, None),
    }, index=df.index)


def coefficients(part: FittedPart) -> pd.DataFrame:
    """One row per term, with the exponentiated form for reading."""
    res = part.result
    params = pd.Series(res.params, index=res.model.exog_names if hasattr(res.model, "exog_names")
                       else part.result.model.data.param_names)
    try:
        ci = res.conf_int()
        ci.columns = ["ci_low", "ci_high"]
    except Exception:  # noqa: BLE001 - cluster fits can lack conf_int
        ci = pd.DataFrame({"ci_low": np.nan, "ci_high": np.nan}, index=params.index)
    bse = pd.Series(getattr(res, "bse", pd.Series(index=params.index, dtype=float)))
    pvalues = pd.Series(getattr(res, "pvalues", pd.Series(index=params.index, dtype=float)))
    out = pd.DataFrame({
        "variant": part.extra.get("variant", "F"),
        "part": part.name,
        "term": params.index,
        "estimate": params.values,
        "std_err": bse.reindex(params.index).values,
        "ci_low": ci.reindex(params.index)["ci_low"].values,
        "ci_high": ci.reindex(params.index)["ci_high"].values,
        "p_value": pvalues.reindex(params.index).values,
        "exponentiated": np.exp(params.values),
        "n_obs": part.n_obs,
        "cluster": "country",
    })
    if part.name == "size":
        out = pd.concat([
            out,
            pd.DataFrame([{
                "variant": part.extra.get("variant", "F"), "part": "size_alpha",
                "term": "alpha", "estimate": float(res.params.iloc[-1]),
                "std_err": np.nan, "ci_low": np.nan, "ci_high": np.nan,
                "p_value": np.nan, "exponentiated": np.nan,
                "n_obs": part.n_obs, "cluster": "country",
            }]),
        ], ignore_index=True)
    return out
