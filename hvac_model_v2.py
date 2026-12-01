
import numpy as np
import pandas as pd
import joblib
import json

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    average_precision_score
)

# ==========================================
# ARCHTWIN AI - HVAC INTELLIGENCE V2
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MODELS = ROOT / "models"

MODELS.mkdir(exist_ok=True)

# ==========================================
# LOAD EXISTING DATASET
# ==========================================

df = pd.read_csv(DATA / "hvac_sensor_data.csv")

df["timestamp"] = pd.to_datetime(df["timestamp"])

df = df.sort_values(
    ["timestamp", "unit_id"]
).reset_index(drop=True)

BASE_FEATURES = [
    "load_pct",
    "temperature_c",
    "vibration_mm_s",
    "current_a",
    "efficiency_pct"
]

required = BASE_FEATURES + [
    "timestamp",
    "unit_id",
    "actual_fault"
]

missing = [
    c for c in required if c not in df.columns
]

if missing:
    raise ValueError(f"Missing columns: {missing}")

if df[required].isnull().any().any():
    raise ValueError("Dataset contains missing values")

# ==========================================
# CHRONOLOGICAL DATA SPLIT
# ==========================================

times = sorted(df["timestamp"].unique())

validation_start = times[int(len(times) * 0.6)]
test_start = times[int(len(times) * 0.8)]

train = df[
    df["timestamp"] < validation_start
].copy()

validation = df[
    (df["timestamp"] >= validation_start)
    & (df["timestamp"] < test_start)
].copy()

test = df[
    df["timestamp"] >= test_start
].copy()

print("=" * 50)
print("ARCHTWIN AI - HVAC INTELLIGENCE V2")
print("=" * 50)

print("Training records:", len(train))
print("Validation records:", len(validation))
print("Testing records:", len(test))

# ==========================================
# ENGINEERING FEATURE EXTRACTION
# ==========================================

normal_train = train[
    train["actual_fault"] == 0
]

signals = [
    "temperature_c",
    "vibration_mm_s",
    "current_a",
    "efficiency_pct"
]

reference_models = {}

for signal in signals:

    reference = LinearRegression()

    reference.fit(
        normal_train[["load_pct"]],
        normal_train[signal]
    )

    reference_models[signal] = reference


def create_features(frame):

    result = frame[BASE_FEATURES].copy()

    for signal, reference in reference_models.items():

        expected = reference.predict(
            frame[["load_pct"]]
        )

        result[signal + "_deviation"] = (
            frame[signal] - expected
        )

    return result


X_train = create_features(train)
X_validation = create_features(validation)
X_test = create_features(test)

y_train = train["actual_fault"]
y_validation = validation["actual_fault"]
y_test = test["actual_fault"]

# ==========================================
# TRAIN BALANCED RANDOM FOREST
# ==========================================

print("\nTraining optimized HVAC model...")

model = RandomForestClassifier(
    n_estimators=150,
    max_depth=14,
    min_samples_leaf=3,
    class_weight="balanced",
    random_state=42,
    n_jobs=2
)

model.fit(X_train, y_train)

# ==========================================
# VALIDATION-BASED THRESHOLD SELECTION
# ==========================================

validation_probabilities = model.predict_proba(
    X_validation
)[:, 1]

best_threshold = 0.5
best_f1 = -1.0

for threshold in np.arange(0.10, 0.91, 0.05):

    predicted = (
        validation_probabilities >= threshold
    ).astype(int)

    score = f1_score(
        y_validation,
        predicted,
        zero_division=0
    )

    if score > best_f1:
        best_f1 = score
        best_threshold = float(threshold)

print("\nSelected threshold:", round(best_threshold, 2))
print("Validation F1:", round(best_f1, 4))

# ==========================================
# FINAL TEST EVALUATION
# ==========================================

probabilities = model.predict_proba(
    X_test
)[:, 1]

predictions = (
    probabilities >= best_threshold
).astype(int)

report = classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["Normal", "Fault"],
    output_dict=True,
    zero_division=0
)

matrix = confusion_matrix(
    y_test,
    predictions,
    labels=[0, 1]
)

tn, fp, fn, tp = matrix.ravel()

metrics = {
    "model": "RandomForestClassifier",
    "data_source": "synthetic",
    "decision_threshold": best_threshold,
    "validation_f1": float(best_f1),

    "average_precision": float(
        average_precision_score(
            y_test,
            probabilities
        )
    ),

    "classification_report": report,

    "confusion_matrix": {
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp)
    }
}

# ==========================================
# EXPORT PREDICTIONS
# ==========================================

test["predicted_fault"] = predictions

test["fault_probability"] = probabilities.round(4)

test["equipment_status"] = np.where(
    predictions == 1,
    "INSPECTION REQUIRED",
    "NORMAL"
)

test.to_csv(
    DATA / "hvac_predictions_v2.csv",
    index=False
)

# ==========================================
# SAVE MODEL AND FEATURE ENGINEERING
# ==========================================

bundle = {
    "model": model,
    "reference_models": reference_models,
    "base_features": BASE_FEATURES,
    "features": list(X_train.columns),
    "threshold": best_threshold,
    "data_source": "synthetic"
}

joblib.dump(
    bundle,
    MODELS / "hvac_model_v2.pkl"
)

with open(
    MODELS / "hvac_metrics_v2.json",
    "w"
) as file:

    json.dump(metrics, file, indent=4)

# ==========================================
# DISPLAY FINAL RESULTS
# ==========================================

print("\n" + "=" * 50)
print("HVAC V2 - MODEL EVALUATION")
print("=" * 50)

print(classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["Normal", "Fault"],
    zero_division=0
))

print("Actual faults:", int(y_test.sum()))
print("Correctly detected faults:", int(tp))
print("Missed faults:", int(fn))
print("False alarms:", int(fp))

print("\nFault precision:",
      round(report["Fault"]["precision"], 4))

print("Fault recall:",
      round(report["Fault"]["recall"], 4))

print("Fault F1-score:",
      round(report["Fault"]["f1-score"], 4))

print("\nHVAC V2 model saved successfully!")
print("ARCHTWIN AI - OPTIMIZATION COMPLETE")
