# Count model outputs

Everything here comes from `make hurdle`, which runs five stages in order. The
design is `papers/paper-2-transferability/PLAN-COUNT-MODEL.md`; the findings are
`papers/paper-2-transferability/RESULTS-COUNT.md`.

Regenerate with:

```
make hurdle
```

## Files

| File | Written by | What it holds |
|---|---|---|
| `hurdle_coefficients.csv` | `fit_hurdle_nb.py` | One row per term and part: estimate, cluster SE, CI, p, rate ratio |
| `hurdle_fit.json` | `fit_hurdle_nb.py` | Fit metadata: dispersion `alpha`, population elasticity `gamma_log_pop`, converged flags, feature lists, `data_hash` |
| `hurdle_metrics.csv` | `score_hurdle.py` | Long table: `model, variant, metric, view, year, value, n` |
| `hurdle_predictions.csv` | `score_hurdle.py` | One row per row-model: `code, season, country, split, model, y_obs, y_hat` |
| `hurdle_forecast_2024.csv` | `score_hurdle.py` | 2024 predictions: `code, season, country, p_hat, mu_hat, y_hat` |
| `hurdle_importance.csv` | `importance_hurdle.py` | Permutation deltas by feature and block ablation rows |
| `hurdle_importance_by_year.csv` | `importance_hurdle.py` | The same permutation for 2022 and 2023 separately, used by gate G4 |
| `hurdle_importance_shap.csv` | `importance_hurdle.py` | Exact per-feature contributions: `shap_mean_abs`, `shap_mean_signed`. For this linear-link model they are `beta_j * (x_ij - mean_j)`, not sampled |
| `hurdle_importance_blocks.csv` | `importance_hurdle.py` | Whole blocks shuffled jointly, with grouped contributions: `perm_delta`, `perm_lo`, `perm_hi`, `contrib_mean_abs` |
| `figures/` | `figures_hurdle.py` | Six plain figures: prediction against truth, presence, importance by part, permutation against contributions, and blocks |
| `fig_hurdle_calibration.png` | `plot_hurdle.py` | Decile calibration, 2022 and 2023, log scale |
| `fig_hurdle_country_year.png` | `plot_hurdle.py` | Country-year totals against prediction, log scale |

Upstream artefacts live one level up:

| File | Written by | What it holds |
|---|---|---|
| `../../model_frame.csv` | `build_model_frame.py` | 6,111 rows, raw features, `split`, `headline`, country group, lag columns |
| `../../hurdle_fit.pkl` | `fit_hurdle_nb.py` | Fitted parts for Model F and the climate baseline, plus the XGBoost challenger |

## Reading the metric table

`view` is `all`, `IT_EL` or `no_DE`; `year` is `all`, `2022` or `2023`.
`model` is `F`, `climate`, `xgb`, `country_mean`, `rate_x_pop` or `carry_forward`.

| Metric | Meaning | Better |
|---|---|---|
| `poisson_deviance` | Primary score, clipped at 1e-3 | lower |
| `log1p_mae` | Co-primary, finite for zero predictions | lower |
| `count_mae` | Average absolute error in cases | lower |
| `capture_20pct` | Share of a year's cases inside the top 20% of rows by prediction | higher |
| `auc`, `brier` | Presence discrimination and calibration | higher, lower |
| `calibration_slope` | OLS slope of observed on predicted, country-year means | closer to 1 |
| `DE_deviance_share` | Share of total deviance contributed by Germany | reported, not optimised |

The `data_hash` in `hurdle_fit.json` must match the frame. `score_hurdle.py` and
`importance_hurdle.py` exit non-zero when it does not, so a changed frame cannot
be scored against an old fit.
