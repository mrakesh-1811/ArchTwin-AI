
import pandas as pd
import numpy as np
import json
import joblib
import time

from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

# ==========================================
# ARCHTWIN AI V3 - ADVANCED ML TRAINING
# ==========================================

ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data"
MODELS = ROOT / "models"

MODELS.mkdir(exist_ok=True)

DATASET = DATA / "department_sensor_data_v3.csv"

if not DATASET.exists():

    raise FileNotFoundError(
        "Run generate_department_dataset.py first!"
    )

print("=" * 60)
print("ARCHTWIN AI V3 - MACHINE LEARNING")
print("=" * 60)

# ==========================================
# LOAD DATASET
# ==========================================

df = pd.read_csv(DATASET)

df["timestamp"] = pd.to_datetime(
    df["timestamp"]
)

df = df.sort_values(
    ["timestamp", "floor_id"]
).reset_index(drop=True)

print("Dataset records:", len(df))
print("Departments:", df["floor_id"].nunique())

# ==========================================
# FEATURE ENGINEERING
# ==========================================

df["hour_sin"] = np.sin(
    2 * np.pi * df["hour"] / 24
)

df["hour_cos"] = np.cos(
    2 * np.pi * df["hour"] / 24
)

df["day_sin"] = np.sin(
    2 * np.pi * df["day_of_week"] / 7
)

df["day_cos"] = np.cos(
    2 * np.pi * df["day_of_week"] / 7
)

CATEGORICAL_FEATURES = [
    "floor_id"
]

NUMERICAL_FEATURES = [
    "capacity",
    "hour",
    "hour_sin",
    "hour_cos",
    "day_sin",
    "day_cos",
    "day_of_week",
    "is_weekend",
    "occupancy_pct",
    "temperature_c",
    "outdoor_temperature_c",
    "humidity_pct",
    "co2_ppm",
    "hvac_load_pct",
    "lighting_kw",
    "equipment_kw",
    "hvac_kw",
    "power_kw",
    "energy_kwh"
]

FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)

TARGETS = [
    "target_occupancy_15min",
    "target_energy_15min"
]

missing = [
    column
    for column in FEATURES + TARGETS
    if column not in df.columns
]

if missing:

    raise ValueError(
        f"Missing dataset columns: {missing}"
    )

# ==========================================
# CHRONOLOGICAL TRAIN / VALIDATION / TEST
# ==========================================

timestamps = sorted(
    df["timestamp"].unique()
)

train_cutoff = pd.Timestamp(
    timestamps[int(len(timestamps) * 0.70)]
)

test_cutoff = pd.Timestamp(
    timestamps[int(len(timestamps) * 0.85)]
)

# Prevent future target leakage at boundaries

gap = pd.Timedelta(minutes=15)

train = df[
    df["timestamp"] < train_cutoff - gap
].copy()

validation = df[
    (df["timestamp"] >= train_cutoff)
    & (df["timestamp"] < test_cutoff - gap)
].copy()

test = df[
    df["timestamp"] >= test_cutoff
].copy()

print("\nDATA SPLIT")

print("Training records:", len(train))
print("Validation records:", len(validation))
print("Testing records:", len(test))

print("Validation starts:", train_cutoff)
print("Testing starts:", test_cutoff)

X_train = train[FEATURES]

X_validation = validation[FEATURES]

X_test = test[FEATURES]

# ==========================================
# CREATE ML PIPELINE
# ==========================================

def create_model(max_depth):

    preprocessor = ColumnTransformer(

        transformers=[

            (
                "department",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                CATEGORICAL_FEATURES
            ),

            (
                "numerical",
                "passthrough",
                NUMERICAL_FEATURES
            )

        ]

    )

    model = RandomForestRegressor(

        n_estimators=100,

        max_depth=max_depth,

        min_samples_leaf=4,

        max_features=0.8,

        random_state=42,

        n_jobs=-1

    )

    return Pipeline([

        ("preprocessor", preprocessor),

        ("model", model)

    ])


# ==========================================
# EVALUATION FUNCTION
# ==========================================

def evaluate(actual, predicted):

    return {

        "R2": float(
            r2_score(actual, predicted)
        ),

        "MAE": float(
            mean_absolute_error(
                actual,
                predicted
            )
        ),

        "RMSE": float(
            np.sqrt(
                mean_squared_error(
                    actual,
                    predicted
                )
            )
        )

    }


def constrain_predictions(predicted, name):

    if name == "occupancy":

        return np.clip(
            predicted,
            0,
            100
        )

    return np.maximum(
        predicted,
        0
    )


# ==========================================
# TRAIN AND SELECT MODEL
# ==========================================

def train_model(name, target, baseline_column):

    print("\n" + "=" * 60)

    print("TRAINING:", name.upper())

    print("=" * 60)

    start = time.time()

    best_model = None

    best_depth = None

    best_mae = float("inf")

    validation_results = []

    for depth in [10, 16]:

        print(
            f"\nTesting Random Forest depth={depth}"
        )

        model = create_model(depth)

        model.fit(
            X_train,
            train[target]
        )

        predicted = constrain_predictions(

            model.predict(X_validation),

            name

        )

        result = evaluate(

            validation[target],

            predicted

        )

        validation_results.append({

            "max_depth": depth,

            **result

        })

        print(
            f"Validation R2: {result['R2']:.4f}"
        )

        print(
            f"Validation MAE: {result['MAE']:.4f}"
        )

        if result["MAE"] < best_mae:

            best_mae = result["MAE"]

            best_depth = depth

    # Refit selected model on training
    # and validation periods

    combined = df[
        df["timestamp"] < test_cutoff - gap
    ]

    best_model = create_model(best_depth)

    best_model.fit(

        combined[FEATURES],

        combined[target]

    )

    # Final evaluation on untouched test data

    predictions = constrain_predictions(

        best_model.predict(X_test),

        name

    )

    result = evaluate(

        test[target],

        predictions

    )

    baseline = evaluate(

        test[target],

        test[baseline_column]

    )

    result["best_depth"] = best_depth

    result["training_seconds"] = round(
        time.time() - start,
        2
    )

    result["baseline"] = baseline

    result["validation_results"] = (
        validation_results
    )

    # Save department-level metrics

    department_results = {}

    for floor in sorted(
        test["floor_id"].unique()
    ):

        mask = (
            test["floor_id"].to_numpy()
            == floor
        )

        department_results[floor] = evaluate(

            test.loc[mask, target],

            predictions[mask]

        )

    result["department_metrics"] = (
        department_results
    )

    # Save trained model

    model_path = (
        MODELS
        / f"department_{name}_v3.pkl"
    )

    joblib.dump(
        best_model,
        model_path
    )

    print("\nFINAL TEST RESULTS")

    print(f"Best depth: {best_depth}")

    print(f"R2: {result['R2']:.4f}")

    print(f"MAE: {result['MAE']:.4f}")

    print(f"RMSE: {result['RMSE']:.4f}")

    print(
        f"Baseline MAE: {baseline['MAE']:.4f}"
    )

    print(
        "Training time:",
        result["training_seconds"],
        "seconds"
    )

    print("Saved:", model_path.name)

    return result, predictions


# ==========================================
# TRAIN OCCUPANCY MODEL
# ==========================================

occupancy_metrics, occupancy_predictions = (
    train_model(

        "occupancy",

        "target_occupancy_15min",

        "occupancy_pct"

    )
)

# ==========================================
# TRAIN ENERGY MODEL
# ==========================================

energy_metrics, energy_predictions = (
    train_model(

        "energy",

        "target_energy_15min",

        "energy_kwh"

    )
)

# ==========================================
# SAVE MODEL PERFORMANCE
# ==========================================

metrics = {

    "version": "3.0",

    "data_source": "synthetic",

    "prediction_interval_minutes": 15,

    "training_records": len(train),

    "validation_records": len(validation),

    "testing_records": len(test),

    "occupancy": occupancy_metrics,

    "energy": energy_metrics

}

with open(

    MODELS / "department_metrics_v3.json",

    "w",

    encoding="utf-8"

) as file:

    json.dump(

        metrics,

        file,

        indent=4

    )

# ==========================================
# SAVE FEATURE CONFIGURATION
# ==========================================

feature_config = {

    "features": FEATURES,

    "categorical_features": (
        CATEGORICAL_FEATURES
    ),

    "numerical_features": (
        NUMERICAL_FEATURES
    ),

    "targets": TARGETS,

    "prediction_interval_minutes": 15

}

with open(

    MODELS / "department_features_v3.json",

    "w",

    encoding="utf-8"

) as file:

    json.dump(

        feature_config,

        file,

        indent=4

    )

# ==========================================
# SAVE TEST PREDICTIONS
# ==========================================

results = test[[

    "timestamp",

    "floor_id",

    "department",

    "occupancy_pct",

    "energy_kwh",

    "target_occupancy_15min",

    "target_energy_15min"

]].copy()

results["prediction_timestamp"] = (

    results["timestamp"]

    + pd.Timedelta(minutes=15)

)

results["predicted_occupancy_pct"] = (

    occupancy_predictions.round(2)

)

results["predicted_energy_kwh"] = (

    energy_predictions.round(4)

)

results["occupancy_error"] = (

    results["target_occupancy_15min"]

    - results["predicted_occupancy_pct"]

).abs()

results["energy_error"] = (

    results["target_energy_15min"]

    - results["predicted_energy_kwh"]

).abs()

results["occupancy_status"] = np.select(

    [

        results["predicted_occupancy_pct"] < 30,

        results["predicted_occupancy_pct"] < 70

    ],

    [

        "LOW",

        "MEDIUM"

    ],

    default="HIGH"

)

results.to_csv(

    DATA / "department_predictions_v3.csv",

    index=False

)

# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)

print("ARCHTWIN AI V3 TRAINING COMPLETE")

print("=" * 60)

print("\nOCCUPANCY MODEL")

for key in ["R2", "MAE", "RMSE"]:

    print(
        key,
        round(occupancy_metrics[key], 4)
    )

print("\nENERGY MODEL")

for key in ["R2", "MAE", "RMSE"]:

    print(
        key,
        round(energy_metrics[key], 4)
    )

print("\nDEPARTMENT PERFORMANCE")

for floor in sorted(
    test["floor_id"].unique()
):

    occ = occupancy_metrics[
        "department_metrics"
    ][floor]

    energy = energy_metrics[
        "department_metrics"
    ][floor]

    print(

        f"{floor} | "

        f"Occupancy R2: {occ['R2']:.4f} | "

        f"Energy R2: {energy['R2']:.4f}"

    )

print("\nAll V3 models saved successfully.")

print("Previous models remain unchanged.")

print("Ready for prediction engine integration.")
