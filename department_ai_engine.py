
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path
from datetime import datetime

# ==========================================
# ARCHTWIN AI V3 - PREDICTION ENGINE
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MODELS = ROOT / "models"

DATASET = DATA / "department_sensor_data_v3.csv"

OCCUPANCY_MODEL = MODELS / "department_occupancy_v3.pkl"

ENERGY_MODEL = MODELS / "department_energy_v3.pkl"

FEATURE_CONFIG = MODELS / "department_features_v3.json"

OUTPUT = DATA / "department_building_state_v3.json"

# ==========================================
# VERIFY REQUIRED FILES
# ==========================================

required = [
    DATASET,
    OCCUPANCY_MODEL,
    ENERGY_MODEL,
    FEATURE_CONFIG
]

for path in required:

    if not path.exists():

        raise FileNotFoundError(
            f"Missing {path.name}. "
            "Wait for model training to complete."
        )

print("=" * 60)
print("ARCHTWIN AI V3 - PREDICTION ENGINE")
print("=" * 60)

# ==========================================
# LOAD TRAINED MODELS
# ==========================================

occupancy_model = joblib.load(
    OCCUPANCY_MODEL
)

energy_model = joblib.load(
    ENERGY_MODEL
)

with open(
    FEATURE_CONFIG,
    encoding="utf-8"
) as file:

    config = json.load(file)

FEATURES = config["features"]

print("Occupancy model loaded.")
print("Energy model loaded.")

# ==========================================
# LOAD SENSOR DATA
# ==========================================

df = pd.read_csv(DATASET)

df["timestamp"] = pd.to_datetime(
    df["timestamp"]
)

df = df.sort_values(
    ["floor_id", "timestamp"]
)

# Latest available synthetic reading
# from each department

latest = (
    df.groupby("floor_id")
    .tail(1)
    .sort_values("floor_id")
    .copy()
)

# ==========================================
# FEATURE ENGINEERING
# ==========================================

latest["hour_sin"] = np.sin(
    2 * np.pi * latest["hour"] / 24
)

latest["hour_cos"] = np.cos(
    2 * np.pi * latest["hour"] / 24
)

latest["day_sin"] = np.sin(
    2 * np.pi * latest["day_of_week"] / 7
)

latest["day_cos"] = np.cos(
    2 * np.pi * latest["day_of_week"] / 7
)

X = latest[FEATURES]

# ==========================================
# GENERATE 15-MINUTE PREDICTIONS
# ==========================================

latest["predicted_occupancy_pct"] = np.clip(

    occupancy_model.predict(X),

    0,

    100

)

latest["predicted_energy_kwh"] = np.maximum(

    energy_model.predict(X),

    0

)

latest["predicted_occupants"] = (

    latest["predicted_occupancy_pct"]
    / 100
    * latest["capacity"]

).round().astype(int)

latest["prediction_timestamp"] = (

    latest["timestamp"]

    + pd.Timedelta(minutes=15)

)

# ==========================================
# OCCUPANCY CLASSIFICATION
# ==========================================

def classify_occupancy(value):

    if value < 30:
        return "LOW", "#22c55e"

    if value < 70:
        return "MEDIUM", "#eab308"

    return "HIGH", "#ef4444"


# ==========================================
# ARCHITECTURAL RECOMMENDATION ENGINE
# ==========================================

def recommendations(floor, occupancy, co2):

    advice = []

    if occupancy < 30:

        advice.append(
            "Consider reducing lighting in unused zones."
        )

        advice.append(
            "Review HVAC demand while maintaining "
            "required ventilation."
        )

    elif occupancy < 70:

        advice.append(
            "Maintain normal operating conditions."
        )

    else:

        advice.append(
            "Review circulation and available workspace."
        )

        advice.append(
            "Check ventilation demand for increased occupancy."
        )

    if floor == "F01":

        advice.append(
            "Monitor reception waiting areas "
            "and visitor circulation."
        )

    elif floor == "F02":

        advice.append(
            "Review cafeteria seating and "
            "peak-hour queue management."
        )

    elif floor == "F03":

        advice.append(
            "Optimize workstation allocation "
            "and collaboration spaces."
        )

    elif floor == "F04":

        advice.append(
            "Monitor server cooling and "
            "robotics equipment heat loads."
        )

    elif floor == "F05":

        advice.append(
            "Review meeting room utilization "
            "and executive office scheduling."
        )

    if co2 > 1000:

        advice.append(
            "Elevated simulated CO2: "
            "review ventilation conditions."
        )

    return advice


# ==========================================
# CREATE DIGITAL TWIN FLOOR STATE
# ==========================================

floors = []

for _, row in latest.iterrows():

    floor_id = str(row["floor_id"])

    occupancy = float(
        row["predicted_occupancy_pct"]
    )

    status, color = classify_occupancy(
        occupancy
    )

    floor = {

        "floor_id": floor_id,

        "floor_number": int(floor_id[1:]),

        "department": row["department"],

        "capacity": int(row["capacity"]),

        "current_occupancy_pct": round(
            float(row["occupancy_pct"]),
            2
        ),

        "occupancy_pct": round(
            occupancy,
            2
        ),

        "predicted_occupancy_pct": round(
            occupancy,
            2
        ),

        "predicted_occupants": int(
            row["predicted_occupants"]
        ),

        "predicted_energy_kwh": round(
            float(row["predicted_energy_kwh"]),
            4
        ),

        "temperature_c": round(
            float(row["temperature_c"]),
            2
        ),

        "humidity_pct": round(
            float(row["humidity_pct"]),
            2
        ),

        "co2_ppm": round(
            float(row["co2_ppm"]),
            2
        ),

        "hvac_load_pct": round(
            float(row["hvac_load_pct"]),
            2
        ),

        "occupancy_status": status,

        "heatmap_color": color,

        "sensor_timestamp": str(
            row["timestamp"]
        ),

        "prediction_timestamp": str(
            row["prediction_timestamp"]
        ),

        "recommendations": recommendations(

            floor_id,

            occupancy,

            float(row["co2_ppm"])

        )

    }

    floors.append(floor)

# ==========================================
# BUILDING LEVEL INTELLIGENCE
# ==========================================

total_capacity = sum(

    floor["capacity"]

    for floor in floors

)

total_occupants = sum(

    floor["predicted_occupants"]

    for floor in floors

)

total_energy = sum(

    floor["predicted_energy_kwh"]

    for floor in floors

)

average_occupancy = (

    total_occupants

    / total_capacity

    * 100

)

state = {

    "project": "ArchTwin AI",

    "version": "3.0",

    "data_source": "synthetic",

    "generated_at": datetime.now()
    .astimezone().isoformat(),

    "simulation_timestamp": str(
        latest["timestamp"].max()
    ),

    "prediction_interval_minutes": 15,

    "building": {

        "total_floors": len(floors),

        "total_capacity": total_capacity,

        "predicted_total_occupants": (
            total_occupants
        ),

        "average_occupancy_pct": round(
            average_occupancy,
            2
        ),

        "predicted_total_energy_kwh": round(
            total_energy,
            4
        ),

        "low_occupancy_floors": sum(

            floor["occupancy_status"] == "LOW"

            for floor in floors

        ),

        "medium_occupancy_floors": sum(

            floor["occupancy_status"] == "MEDIUM"

            for floor in floors

        ),

        "high_occupancy_floors": sum(

            floor["occupancy_status"] == "HIGH"

            for floor in floors

        )

    },

    "floors": floors

}

# ==========================================
# SAVE PREDICTION STATE
# ==========================================

with open(
    OUTPUT,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        state,
        file,
        indent=4
    )

# ==========================================
# DISPLAY AI PREDICTIONS
# ==========================================

print("\nDEPARTMENT PREDICTIONS")

for floor in floors:

    print("\n" + "-" * 50)

    print(
        floor["floor_id"],
        floor["department"]
    )

    print(
        "Predicted occupancy:",
        floor["predicted_occupancy_pct"],
        "%"
    )

    print(
        "Predicted occupants:",
        floor["predicted_occupants"]
    )

    print(
        "Predicted energy:",
        floor["predicted_energy_kwh"],
        "kWh"
    )

    print(
        "Occupancy status:",
        floor["occupancy_status"]
    )

    print("Recommendations:")

    for advice in floor["recommendations"]:

        print("-", advice)

print("\n" + "=" * 60)

print("BUILDING INTELLIGENCE SUMMARY")

print("=" * 60)

print("Total floors:", len(floors))

print("Simulated capacity:", total_capacity)

print("Predicted occupants:", total_occupants)

print(
    "Building occupancy:",
    round(average_occupancy, 2),
    "%"
)

print(
    "Predicted 15-minute energy:",
    round(total_energy, 4),
    "kWh"
)

print("\nPrediction state saved:")

print(OUTPUT)

print("\nARCHTWIN AI V3 ENGINE SUCCESSFUL")

