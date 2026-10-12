"""
run_wnv_transferability_study.py

Demonstration analysis for the synthetic WNV dataset created by
generate_synthetic_wnv_data.py.

This script intentionally focuses on the scientific design of the transferability study (Paper 2 in the programme's numbering):

1. Baseline statistical/ML models.
2. Temporal holdout: train 2011-2021, test 2022-2025.
3. Geographic holdout: hold out selected countries entirely.
4. Emergence experiment: previously unaffected regions.
5. Probability calibration.
6. Prediction uncertainty using an ensemble of independently seeded models.
7. Distribution-shift / domain-distance diagnostic.
8. Fixed surveillance-budget evaluation.
9. Feature importance.
10. Saves predictions and summary tables.

IMPORTANT:
    The data are synthetic. Results are demonstrations only.


"""

from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    roc_auc_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import (
    RandomForestClassifier,
    HistGradientBoostingClassifier,
)
from sklearn.model_selection import StratifiedKFold

warnings.filterwarnings("ignore")

SEED = 20261008
DATA = Path("synthetic_wnv_europe_2011_2025.csv")
OUTDIR = Path("wnv_paper1_outputs")
OUTDIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------
df = pd.read_csv(DATA, parse_dates=["first_case_date"])

# Do NOT use these variables as predictors:
# - current-year cases/target
# - first_case_date
# - synthetic_environmental_score
# - future/current-year variables when they violate the forecast date.
#
# We assume the seasonal forecast is made before the transmission season,
# so we use lagged disease information and environmental characteristics.
FEATURES = [
    "latitude",
    "longitude",
    "temperature_mean_c",
    "temperature_max_c",
    "precipitation_mm",
    "relative_humidity_pct",
    "wind_speed_ms",
    "ndvi_mean",
    "wetland_fraction",
    "surface_water_fraction",
    "agriculture_fraction",
    "urban_fraction",
    "elevation_m",
    "population",
    "population_density_per_km2",
    "elderly_fraction",
    "surveillance_intensity",
    "wnv_cases_lag1",
    "cases_previous_3yr_mean",
    "temperature_mean_c_anomaly",
    "precipitation_mm_anomaly",
]

TARGET = "wnv_occurrence"

# ---------------------------------------------------------------------
# Preprocessing
# ---------------------------------------------------------------------
numeric_features = FEATURES

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]
            ),
            numeric_features,
        )
    ],
    remainder="drop",
)

models = {
    "LogisticRegression": LogisticRegression(
        max_iter=3000,
        C=1.0,
        class_weight="balanced",
        random_state=SEED,
    ),
    "RandomForest": RandomForestClassifier(
        n_estimators=500,
        min_samples_leaf=3,
        max_features="sqrt",
        class_weight="balanced",
        random_state=SEED,
        n_jobs=-1,
    ),
    "HistGradientBoosting": HistGradientBoostingClassifier(
        max_iter=250,
        learning_rate=0.04,
        max_leaf_nodes=15,
        l2_regularization=1.0,
        random_state=SEED,
    ),
}


def make_pipeline(model):
    return Pipeline(
        [
            ("preprocess", preprocessor),
            ("model", model),
        ]
    )


def safe_metrics(y_true, prob, threshold=0.50):
    """
    Compute classification metrics robustly, including cases where
    the test set contains only one class.

    For single-class test sets:
      - AUROC is undefined -> NaN
      - LogLoss can still be computed using labels=[0, 1]
      - AUPRC, Brier, sensitivity and precision remain interpretable
    """
    y_true = np.asarray(y_true)
    prob = np.asarray(prob)

    pred = (prob >= threshold).astype(int)
    unique_labels = np.unique(y_true)

    # AUROC requires both classes.
    if len(unique_labels) > 1:
        auroc = roc_auc_score(y_true, prob)
    else:
        auroc = np.nan

    # Explicitly provide both labels so LogLoss works even when
    # y_true contains only 0s or only 1s.
    logloss = log_loss(
        y_true,
        np.clip(prob, 1e-6, 1 - 1e-6),
        labels=[0, 1],
    )

    return {
        "n": len(y_true),
        "prevalence": float(np.mean(y_true)),
        "AUROC": auroc,
        "AUPRC": average_precision_score(y_true, prob),
        "Brier": brier_score_loss(y_true, prob),
        "LogLoss": logloss,
        "Sensitivity": recall_score(
            y_true,
            pred,
            zero_division=0,
        ),
        "Precision": precision_score(
            y_true,
            pred,
            zero_division=0,
        ),
    }

# ---------------------------------------------------------------------
# Experiment 1: Temporal holdout
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 1: TEMPORAL HOLDOUT ===")

train = df[df.year <= 2021].copy()
test = df[df.year >= 2022].copy()

X_train = train[FEATURES]
y_train = train[TARGET]
X_test = test[FEATURES]
y_test = test[TARGET]

temporal_predictions = []

for name, model in models.items():
    pipe = make_pipeline(model)
    pipe.fit(X_train, y_train)
    prob = pipe.predict_proba(X_test)[:, 1]

    metrics = safe_metrics(y_test, prob)
    metrics["experiment"] = "Temporal_2022_2025"
    metrics["model"] = name
    temporal_predictions.append(metrics)

    test_out = test[
        ["region_id", "country", "region", "year", TARGET]
    ].copy()
    test_out["model"] = name
    test_out["predicted_probability"] = prob
    test_out["predicted_class"] = (prob >= 0.5).astype(int)

    test_out.to_csv(
        OUTDIR / f"temporal_predictions_{name}.csv",
        index=False,
    )

temporal_summary = pd.DataFrame(temporal_predictions)
print(temporal_summary.to_string(index=False))
temporal_summary.to_csv(
    OUTDIR / "temporal_holdout_metrics.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Experiment 2: Geographic transfer
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 2: GEOGRAPHIC HOLDOUT ===")

# Entire countries are excluded from model development.
held_out_countries = [
    "Germany",
    "Poland",
    "Netherlands",
    "Belgium",
]

geo_train = df[~df.country.isin(held_out_countries)].copy()
geo_test = df[df.country.isin(held_out_countries)].copy()

geo_results = []

for name, model in models.items():
    pipe = make_pipeline(model)
    pipe.fit(geo_train[FEATURES], geo_train[TARGET])
    prob = pipe.predict_proba(geo_test[FEATURES])[:, 1]

    metrics = safe_metrics(geo_test[TARGET], prob)
    metrics["experiment"] = "Geographic_Holdout"
    metrics["model"] = name
    metrics["held_out_countries"] = ",".join(held_out_countries)
    geo_results.append(metrics)

    pred = geo_test[
        ["region_id", "country", "region", "year", TARGET]
    ].copy()
    pred["model"] = name
    pred["predicted_probability"] = prob
    pred["predicted_class"] = (prob >= 0.5).astype(int)

    pred.to_csv(
        OUTDIR / f"geographic_predictions_{name}.csv",
        index=False,
    )

geo_summary = pd.DataFrame(geo_results)
print(geo_summary.to_string(index=False))
geo_summary.to_csv(
    OUTDIR / "geographic_holdout_metrics.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Experiment 3: Country-level leave-country-out results
# ---------------------------------------------------------------------
print("\n=== COUNTRY-BY-COUNTRY TRANSFER ===")

country_rows = []

for country in held_out_countries:

    tr = df[df.country != country].copy()
    te = df[df.country == country].copy()

    print(
        f"\nTesting {country}: "
        f"n={len(te)}, "
        f"positives={te[TARGET].sum()}, "
        f"negatives={(te[TARGET] == 0).sum()}"
    )

    pipe = make_pipeline(
        models["LogisticRegression"]
    )

    pipe.fit(
        tr[FEATURES],
        tr[TARGET],
    )

    prob = pipe.predict_proba(
        te[FEATURES]
    )[:, 1]

    m = safe_metrics(
        te[TARGET],
        prob,
    )

    m["held_out_country"] = country

    country_rows.append(m)

country_summary = pd.DataFrame(country_rows)

print("\nCountry-level transfer results:")
print(
    country_summary.to_string(
        index=False
    )
)

country_summary.to_csv(
    OUTDIR / "country_transferability.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Experiment 4: Emergence
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 4: EMERGENCE / PREVIOUSLY UNAFFECTED REGIONS ===")

# Define "previously unaffected" using only information before each year.
df_em = df.copy()

df_em["historical_cases_before_year"] = (
    df_em.groupby("region_id")["wnv_cases"]
         .transform(lambda s: s.shift(1).fillna(0).cumsum())
)

df_em["previously_unaffected"] = (
    df_em["historical_cases_before_year"] == 0
).astype(int)

em_test = df_em[
    (df_em.year >= 2018)
    & (df_em.previously_unaffected == 1)
].copy()

em_train = df_em[df_em.year <= 2017].copy()

# To make this an honest prospective-style demonstration, do not use
# information after the forecast year.
pipe = make_pipeline(models["RandomForest"])
pipe.fit(em_train[FEATURES], em_train[TARGET])
em_prob = pipe.predict_proba(em_test[FEATURES])[:, 1]

if em_test[TARGET].nunique() > 1:
    em_metrics = safe_metrics(em_test[TARGET], em_prob)
else:
    em_metrics = {
        "n": len(em_test),
        "prevalence": em_test[TARGET].mean(),
        "AUROC": np.nan,
        "AUPRC": np.nan,
        "Brier": brier_score_loss(em_test[TARGET], em_prob),
        "LogLoss": log_loss(em_test[TARGET], np.clip(em_prob, 1e-6, 1 - 1e-6)),
        "Sensitivity": np.nan,
        "Precision": np.nan,
    }

print(pd.Series(em_metrics).to_string())

em_out = em_test[
    [
        "region_id",
        "country",
        "region",
        "year",
        "wnv_cases",
        TARGET,
        "previously_unaffected",
    ]
].copy()
em_out["predicted_probability"] = em_prob
em_out.to_csv(
    OUTDIR / "emergence_predictions.csv",
    index=False,
)

pd.DataFrame([em_metrics]).to_csv(
    OUTDIR / "emergence_metrics.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Experiment 5: Ensemble uncertainty
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 5: ENSEMBLE PREDICTIVE UNCERTAINTY ===")

# Geographic test set is the most relevant setting for transferability.
ensemble_probs = []

for seed in [11, 22, 33, 44, 55, 66, 77, 88, 99, 111]:
    model = RandomForestClassifier(
        n_estimators=300,
        min_samples_leaf=3,
        max_features="sqrt",
        class_weight="balanced",
        random_state=seed,
        n_jobs=-1,
    )

    pipe = make_pipeline(model)
    pipe.fit(geo_train[FEATURES], geo_train[TARGET])

    ensemble_probs.append(
        pipe.predict_proba(geo_test[FEATURES])[:, 1]
    )

ensemble_probs = np.vstack(ensemble_probs)

geo_unc = geo_test[
    [
        "region_id",
        "country",
        "region",
        "year",
        "latitude",
        "longitude",
        TARGET,
    ]
].copy()

geo_unc["predicted_probability"] = ensemble_probs.mean(axis=0)
geo_unc["prediction_std"] = ensemble_probs.std(axis=0)
geo_unc["prediction_lower"] = np.quantile(ensemble_probs, 0.10, axis=0)
geo_unc["prediction_upper"] = np.quantile(ensemble_probs, 0.90, axis=0)

# A simple confidence score: high uncertainty -> low confidence.
geo_unc["confidence"] = 1 / (
    1 + 5 * geo_unc["prediction_std"]
)

geo_unc.to_csv(
    OUTDIR / "geographic_predictions_with_uncertainty.csv",
    index=False,
)

print(
    geo_unc[
        [
            "country",
            "region",
            "year",
            TARGET,
            "predicted_probability",
            "prediction_std",
            "prediction_lower",
            "prediction_upper",
        ]
    ]
    .sort_values("prediction_std", ascending=False)
    .head(15)
    .to_string(index=False)
)

# ---------------------------------------------------------------------
# Experiment 6: Distribution shift / domain distance
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 6: DISTANCE FROM TRAINING DISTRIBUTION ===")

# Standardise training feature distribution and calculate a simple
# Mahalanobis-like distance using diagonal variances.
# This is deliberately transparent; a later paper can use a more formal
# domain-adaptation/OOD method.

Xtr = geo_train[FEATURES].copy()
Xte = geo_test[FEATURES].copy()

means = Xtr.mean()
stds = Xtr.std().replace(0, 1)

z_test = (Xte - means) / stds

geo_unc["domain_distance"] = np.sqrt(
    np.mean(np.square(z_test), axis=1)
)

geo_unc["high_domain_shift"] = (
    geo_unc["domain_distance"]
    >= geo_unc["domain_distance"].quantile(0.75)
).astype(int)

geo_unc.to_csv(
    OUTDIR / "geographic_uncertainty_domain_shift.csv",
    index=False,
)

# Relationship between domain distance and prediction uncertainty.
corr = geo_unc[
    ["domain_distance", "prediction_std"]
].corr().iloc[0, 1]

print(f"Correlation(domain distance, prediction uncertainty): {corr:.3f}")

# ---------------------------------------------------------------------
# Experiment 7: Fixed surveillance budget
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 7: FIXED SURVEILLANCE BUDGET ===")

budget_rows = []

# Evaluate using the ensemble prediction.
evaluation = geo_unc.copy()

for budget in [0.10, 0.20, 0.30, 0.40]:
    n_select = max(1, int(np.ceil(len(evaluation) * budget)))

    selected = evaluation.nlargest(
        n_select,
        "predicted_probability",
    )

    affected_total = int(evaluation[TARGET].sum())
    affected_selected = int(selected[TARGET].sum())

    capture_rate = (
        affected_selected / affected_total
        if affected_total > 0
        else np.nan
    )

    precision = selected[TARGET].mean()

    budget_rows.append(
        {
            "budget_fraction": budget,
            "regions_selected": n_select,
            "affected_regions_total": affected_total,
            "affected_regions_selected": affected_selected,
            "capture_rate": capture_rate,
            "precision": precision,
        }
    )

budget_summary = pd.DataFrame(budget_rows)
print(budget_summary.to_string(index=False))
budget_summary.to_csv(
    OUTDIR / "surveillance_budget_evaluation.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Experiment 8: Permutation feature importance
# ---------------------------------------------------------------------
print("\n=== EXPERIMENT 8: FEATURE IMPORTANCE ===")

rf_pipe = make_pipeline(
    RandomForestClassifier(
        n_estimators=500,
        min_samples_leaf=3,
        max_features="sqrt",
        class_weight="balanced",
        random_state=SEED,
        n_jobs=-1,
    )
)

rf_pipe.fit(geo_train[FEATURES], geo_train[TARGET])

perm = permutation_importance(
    rf_pipe,
    geo_test[FEATURES],
    geo_test[TARGET],
    scoring="roc_auc",
    n_repeats=10,
    random_state=SEED,
    n_jobs=-1,
)

importance = pd.DataFrame(
    {
        "feature": FEATURES,
        "importance_mean": perm.importances_mean,
        "importance_std": perm.importances_std,
    }
).sort_values(
    "importance_mean",
    ascending=False,
)

print(importance.head(15).to_string(index=False))
importance.to_csv(
    OUTDIR / "feature_importance.csv",
    index=False,
)

# ---------------------------------------------------------------------
# Calibration plot
# ---------------------------------------------------------------------
print("\n=== CALIBRATION ===")

best_model = make_pipeline(
    RandomForestClassifier(
        n_estimators=700,
        min_samples_leaf=3,
        max_features="sqrt",
        class_weight="balanced",
        random_state=SEED,
        n_jobs=-1,
    )
)

best_model.fit(geo_train[FEATURES], geo_train[TARGET])
p = best_model.predict_proba(geo_test[FEATURES])[:, 1]

frac_pos, mean_pred = calibration_curve(
    geo_test[TARGET],
    p,
    n_bins=8,
    strategy="quantile",
)

plt.figure(figsize=(7, 6))
plt.plot(mean_pred, frac_pos, marker="o", label="Random Forest")
plt.plot([0, 1], [0, 1], linestyle="--", label="Perfect calibration")
plt.xlabel("Mean predicted probability")
plt.ylabel("Observed frequency")
plt.title("WNV geographic-transfer calibration")
plt.legend()
plt.tight_layout()
plt.savefig(
    OUTDIR / "calibration_geographic_transfer.png",
    dpi=200,
)
plt.close()

# ---------------------------------------------------------------------
# Uncertainty vs domain shift plot
# ---------------------------------------------------------------------
plt.figure(figsize=(7, 6))
plt.scatter(
    geo_unc["domain_distance"],
    geo_unc["prediction_std"],
    alpha=0.65,
)
plt.xlabel("Distance from training distribution")
plt.ylabel("Ensemble prediction uncertainty")
plt.title("Transfer uncertainty versus domain shift")
plt.tight_layout()
plt.savefig(
    OUTDIR / "uncertainty_vs_domain_shift.png",
    dpi=200,
)
plt.close()

# ---------------------------------------------------------------------
# Risk versus uncertainty map-like scatter
# ---------------------------------------------------------------------
plt.figure(figsize=(8, 6))
sizes = 30 + 250 * geo_unc["prediction_std"]
plt.scatter(
    geo_unc["longitude"],
    geo_unc["latitude"],
    s=sizes,
    c=geo_unc["predicted_probability"],
    alpha=0.75,
)
plt.colorbar(label="Predicted WNV probability")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Predicted WNV risk; marker size = uncertainty")
plt.tight_layout()
plt.savefig(
    OUTDIR / "risk_uncertainty_europe_transfer.png",
    dpi=220,
)
plt.close()

# ---------------------------------------------------------------------
# Final compact report
# ---------------------------------------------------------------------
report = []

for _, row in temporal_summary.iterrows():
    report.append(
        {
            "experiment": "Temporal holdout",
            "model": row["model"],
            "AUROC": row["AUROC"],
            "AUPRC": row["AUPRC"],
            "Brier": row["Brier"],
            "LogLoss": row["LogLoss"],
        }
    )

for _, row in geo_summary.iterrows():
    report.append(
        {
            "experiment": "Geographic holdout",
            "model": row["model"],
            "AUROC": row["AUROC"],
            "AUPRC": row["AUPRC"],
            "Brier": row["Brier"],
            "LogLoss": row["LogLoss"],
        }
    )

pd.DataFrame(report).to_csv(
    OUTDIR / "paper1_compact_results.csv",
    index=False,
)

print("\n============================================================")
print("DONE")
print("============================================================")
print(f"Input:  {DATA.resolve()}")
print(f"Output: {OUTDIR.resolve()}")
print("\nMain files:")
for pth in sorted(OUTDIR.iterdir()):
    print(" -", pth.name)

print(
    "\nInterpretation: the numbers are synthetic. The important output "
    "is the experimental structure, which can later be populated with "
    "real European WNV data."
)
