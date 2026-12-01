
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# ==========================================
# ARCHTWIN AI
# Machine Learning Training Engine
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "building_sensor_data.csv"
MODELS = ROOT / "models"

MODELS.mkdir(exist_ok=True)

# ==========================================
# LOAD DATASET
# ==========================================

df = pd.read_csv(DATA)

df["timestamp"] = pd.to_datetime(
    df["timestamp"]
)

df = df.sort_values(
    ["floor_id", "timestamp"]
).reset_index(drop=True)

df["floor_number"] = (
    df["floor_id"].str[1:].astype(int)
)

# ==========================================
# FUTURE PREDICTION TARGETS
# ==========================================

group = df.groupby("floor_id")

df["target_time"] = group["timestamp"].shift(-1)

df["future_occupancy"] = (
    group["occupancy_count"].shift(-1)
)

df["future_energy"] = (
    group["energy_kwh"].shift(-1)
)

df = df.dropna().copy()

# Ensure prediction interval is 15 minutes

df = df[
    df["target_time"] - df["timestamp"]
    == pd.Timedelta(minutes=15)
].copy()

# ==========================================
# FEATURE ENGINEERING
# ==========================================

df["hour_sin"] = np.sin(
    2 * np.pi * df["hour"] / 24
)

df["hour_cos"] = np.cos(
    2 * np.pi * df["hour"] / 24
)

FEATURES = [
    "floor_number",
    "hour_sin",
    "hour_cos",
    "day_of_week",
    "is_weekend",
    "occupancy_count",
    "temperature_c",
    "outdoor_temperature_c",
    "humidity_pct",
    "co2_ppm",
    "hvac_load_pct",
    "energy_kwh"
]

# ==========================================
# CHRONOLOGICAL TRAIN / TEST SPLIT
# ==========================================

times = sorted(df["timestamp"].unique())

cutoff = times[int(len(times) * 0.8)]

train = df[df["target_time"] < cutoff]
test = df[df["timestamp"] >= cutoff]

X_train = train[FEATURES]
X_test = test[FEATURES]

print("=" * 50)
print("ARCHTWIN AI - TRAINING ENGINE")
print("=" * 50)

print("Training records:", len(train))
print("Testing records:", len(test))

# ==========================================
# MODEL 1 - OCCUPANCY PREDICTION
# ==========================================

print("\nTraining occupancy model...")

occupancy_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=12,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=2
)

occupancy_model.fit(
    X_train,
    train["future_occupancy"]
)

occupancy_predictions = np.clip(
    occupancy_model.predict(X_test),
    0, 24
)

# ==========================================
# MODEL 2 - ENERGY PREDICTION
# ==========================================

print("Training energy model...")

energy_model = GradientBoostingRegressor(
    n_estimators=100,
    learning_rate=0.05,
    max_depth=4,
    random_state=42
)

energy_model.fit(
    X_train,
    train["future_energy"]
)

energy_predictions = np.maximum(
    energy_model.predict(X_test), 0
)

# ==========================================
# MODEL EVALUATION
# ==========================================

def evaluate(actual, predicted):

    return {
        "MAE": float(
            mean_absolute_error(actual, predicted)
        ),
        "RMSE": float(
            np.sqrt(
                mean_squared_error(actual, predicted)
            )
        ),
        "R2": float(
            r2_score(actual, predicted)
        )
    }

metrics = {
    "data_source": "synthetic",
    "forecast_minutes": 15,

    "occupancy": evaluate(
        test["future_occupancy"],
        occupancy_predictions
    ),

    "energy": evaluate(
        test["future_energy"],
        energy_predictions
    ),

    "occupancy_baseline": evaluate(
        test["future_occupancy"],
        test["occupancy_count"]
    ),

    "energy_baseline": evaluate(
        test["future_energy"],
        test["energy_kwh"]
    )
}

# ==========================================
# SAVE TRAINED MODELS
# ==========================================

joblib.dump(
    occupancy_model,
    MODELS / "occupancy_model.pkl"
)

joblib.dump(
    energy_model,
    MODELS / "energy_model.pkl"
)

with open(
    MODELS / "features.json", "w"
) as file:
    json.dump(FEATURES, file, indent=4)

with open(
    MODELS / "metrics.json", "w"
) as file:
    json.dump(metrics, file, indent=4)

# ==========================================
# EXPORT TEST PREDICTIONS
# ==========================================

results = test[
    ["timestamp", "target_time", "floor_id"]
].copy()

results["actual_occupancy"] = (
    test["future_occupancy"]
)

results["predicted_occupancy"] = (
    occupancy_predictions.round(2)
)

results["predicted_occupancy_pct"] = (
    occupancy_predictions / 24 * 100
).round(2)

results["actual_energy_kwh"] = (
    test["future_energy"]
)

results["predicted_energy_kwh"] = (
    energy_predictions.round(3)
)

results.to_csv(
    ROOT / "data" / "model_predictions.csv",
    index=False
)

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 50)
print("MODEL EVALUATION")
print("=" * 50)

for name, scores in metrics.items():

    if isinstance(scores, dict):

        print(f"\n{name.upper()}")

        for metric, value in scores.items():
            print(f"{metric}: {value:.4f}")

print("\nModels saved successfully!")
print("Predictions exported successfully!")
print("ARCHTWIN AI - TRAINING COMPLETE")
