
import numpy as np
import pandas as pd
import joblib
import json

from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report

# ==========================================
# ARCHTWIN AI - HVAC ANOMALY DETECTION
# ==========================================

ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data"
MODELS = ROOT / "models"

DATA.mkdir(exist_ok=True)
MODELS.mkdir(exist_ok=True)

rng = np.random.default_rng(42)

# ==========================================
# GENERATE HVAC EQUIPMENT DATA
# ==========================================

timestamps = pd.date_range(
    start="2026-01-01",
    periods=90 * 96,
    freq="15min"
)

records = []

for timestamp in timestamps:

    hour = timestamp.hour + timestamp.minute / 60

    working = (
        timestamp.dayofweek < 5
        and 8 <= hour < 18
    )

    for unit in range(1, 5):

        load = rng.normal(
            75 if working else 30, 8
        )

        load = np.clip(load, 10, 100)

        temperature = (
            35 + load * 0.35
            + rng.normal(0, 2)
        )

        vibration = (
            0.8 + load * 0.025
            + rng.normal(0, 0.25)
        )

        current = (
            4 + load * 0.18
            + rng.normal(0, 0.7)
        )

        efficiency = (
            94 - load * 0.06
            + rng.normal(0, 1.5)
        )

        # Inject simulated equipment faults
        fault = rng.random() < 0.025
        fault_type = "NORMAL"

        if fault:

            fault_type = rng.choice([
                "OVERHEATING",
                "EXCESS_VIBRATION",
                "ELECTRICAL_FAULT",
                "LOW_EFFICIENCY"
            ])

            if fault_type == "OVERHEATING":
                temperature += rng.uniform(15, 30)

            elif fault_type == "EXCESS_VIBRATION":
                vibration += rng.uniform(3, 6)

            elif fault_type == "ELECTRICAL_FAULT":
                current += rng.uniform(8, 15)

            elif fault_type == "LOW_EFFICIENCY":
                efficiency -= rng.uniform(20, 35)

        records.append({
            "timestamp": timestamp,
            "unit_id": f"HVAC_{unit:02d}",
            "load_pct": round(float(load), 2),
            "temperature_c": round(temperature, 2),
            "vibration_mm_s": round(
                max(0, vibration), 3
            ),
            "current_a": round(
                max(0, current), 2
            ),
            "efficiency_pct": round(
                float(np.clip(efficiency, 0, 100)), 2
            ),
            "actual_fault": int(fault),
            "fault_type": fault_type,
            "data_source": "synthetic"
        })

df = pd.DataFrame(records)

assert len(df) == 34560
assert not df.isnull().any().any()

# ==========================================
# FEATURE SELECTION
# ==========================================

FEATURES = [
    "load_pct",
    "temperature_c",
    "vibration_mm_s",
    "current_a",
    "efficiency_pct"
]

# Chronological train/test split

cutoff = timestamps[int(len(timestamps) * 0.8)]

train = df[df["timestamp"] < cutoff].copy()
test = df[df["timestamp"] >= cutoff].copy()

# Train using known normal simulated readings

normal_train = train[
    train["actual_fault"] == 0
]

# ==========================================
# TRAIN ISOLATION FOREST
# ==========================================

print("ARCHTWIN AI - HVAC INTELLIGENCE")
print("Total records:", len(df))
print("Training anomaly detection model...")

model = IsolationForest(
    n_estimators=100,
    contamination=0.01,
    random_state=42,
    n_jobs=2
)

model.fit(normal_train[FEATURES])

# ==========================================
# DETECT ANOMALIES
# ==========================================

predictions = model.predict(test[FEATURES])

test["predicted_fault"] = (
    predictions == -1
).astype(int)

test["anomaly_score"] = (
    -model.decision_function(test[FEATURES])
)

test["equipment_status"] = np.where(
    test["predicted_fault"] == 1,
    "INSPECTION REQUIRED",
    "NORMAL"
)

# ==========================================
# MODEL EVALUATION
# ==========================================

report = classification_report(
    test["actual_fault"],
    test["predicted_fault"],
    labels=[0, 1],
    target_names=["Normal", "Fault"],
    output_dict=True,
    zero_division=0
)

print("\nMODEL EVALUATION")

print(classification_report(
    test["actual_fault"],
    test["predicted_fault"],
    labels=[0, 1],
    target_names=["Normal", "Fault"],
    zero_division=0
))

# ==========================================
# SAVE DATA AND MODEL
# ==========================================

df.to_csv(
    DATA / "hvac_sensor_data.csv",
    index=False
)

test.to_csv(
    DATA / "hvac_predictions.csv",
    index=False
)

joblib.dump(
    model,
    MODELS / "hvac_anomaly_model.pkl"
)

with open(
    MODELS / "hvac_metrics.json", "w"
) as file:
    json.dump(report, file, indent=4)

with open(
    MODELS / "hvac_features.json", "w"
) as file:
    json.dump(FEATURES, file, indent=4)

print("\nActual faults:", test["actual_fault"].sum())

print(
    "Detected anomalies:",
    test["predicted_fault"].sum()
)

print("HVAC model saved successfully!")
print("ARCHTWIN AI - HVAC TRAINING COMPLETE")
