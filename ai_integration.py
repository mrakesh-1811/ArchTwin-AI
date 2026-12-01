
import pandas as pd
import json

from pathlib import Path

# ==========================================
# ARCHTWIN AI - INTEGRATION ENGINE
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

OUTPUT = DATA / "building_state.json"

# ==========================================
# LOAD MACHINE LEARNING PREDICTIONS
# ==========================================

building = pd.read_csv(
    DATA / "model_predictions.csv"
)

hvac = pd.read_csv(
    DATA / "hvac_predictions_v2.csv"
)

building["timestamp"] = pd.to_datetime(
    building["timestamp"]
)

hvac["timestamp"] = pd.to_datetime(
    hvac["timestamp"]
)

# ==========================================
# SYNCHRONIZE TIMESTAMPS
# ==========================================

common_times = sorted(
    set(building["timestamp"])
    & set(hvac["timestamp"])
)

if not common_times:
    raise ValueError(
        "No matching building and HVAC timestamps"
    )

valid_times = []

for time in common_times:

    b = building[building["timestamp"] == time]
    h = hvac[hvac["timestamp"] == time]

    if (
        len(b) == 5
        and b["floor_id"].nunique() == 5
        and len(h) == 4
        and h["unit_id"].nunique() == 4
    ):
        valid_times.append(time)

if not valid_times:
    raise ValueError(
        "No complete building snapshots found"
    )

# Select a daytime snapshot for demonstration

daytime = [
    t for t in valid_times
    if t.weekday() < 5 and 10 <= t.hour < 16
]

selected_time = (
    daytime[-1] if daytime else valid_times[-1]
)

floor_data = building[
    building["timestamp"] == selected_time
].sort_values("floor_id")

hvac_data = hvac[
    hvac["timestamp"] == selected_time
].sort_values("unit_id")

# ==========================================
# OCCUPANCY CLASSIFICATION
# ==========================================

def occupancy_status(percent):

    if percent < 35:
        return "LOW", "#22C55E"

    elif percent < 75:
        return "MODERATE", "#F59E0B"

    else:
        return "HIGH", "#EF4444"


# ==========================================
# BUILDING STATE
# ==========================================

floors = []

for _, row in floor_data.iterrows():

    occupancy = float(
        row["predicted_occupancy"]
    )

    percent = float(
        row["predicted_occupancy_pct"]
    )

    status, color = occupancy_status(percent)

    floors.append({
        "floor_id": str(row["floor_id"]),

        "floor_number": int(
            str(row["floor_id"])[1:]
        ),

        "predicted_occupancy": round(
            occupancy, 2
        ),

        "occupancy_pct": round(percent, 2),

        "predicted_energy_kwh": round(
            float(row["predicted_energy_kwh"]), 3
        ),

        "status": status,
        "color": color
    })

# ==========================================
# HVAC EQUIPMENT STATE
# ==========================================

equipment = []

for _, row in hvac_data.iterrows():

    fault = int(row["predicted_fault"])

    equipment.append({
        "unit_id": str(row["unit_id"]),

        "temperature_c": float(
            row["temperature_c"]
        ),

        "vibration_mm_s": float(
            row["vibration_mm_s"]
        ),

        "load_pct": float(row["load_pct"]),

        "fault_probability": float(
            row["fault_probability"]
        ),

        "predicted_fault": fault,

        "status": (
            "INSPECTION REQUIRED"
            if fault else "NORMAL"
        ),

        "color": (
            "#EF4444" if fault else "#22C55E"
        )
    })

# ==========================================
# SUMMARY
# ==========================================

total_occupancy = sum(
    f["predicted_occupancy"] for f in floors
)

total_energy = sum(
    f["predicted_energy_kwh"] for f in floors
)

active_alerts = sum(
    e["predicted_fault"] for e in equipment
)

state = {
    "project": "ArchTwin AI",
    "version": "1.0",
    "data_source": "synthetic",
    "mode": "historical_prediction_replay",

    "timestamp": selected_time.isoformat(),

    "forecast_minutes": 15,

    "forecast_timestamp": (
        selected_time + pd.Timedelta(minutes=15)
    ).isoformat(),

    "building": {
        "total_floors": 5,
        "occupancy_capacity": 120,

        "predicted_total_occupancy": round(
            total_occupancy, 2
        ),

        "average_occupancy_pct": round(
            total_occupancy / 120 * 100, 2
        ),

        "predicted_total_energy_kwh": round(
            total_energy, 3
        ),

        "hvac_units": 4,
        "active_alerts": active_alerts
    },

    "floors": floors,
    "hvac": equipment
}

# ==========================================
# EXPORT TO BLENDER
# ==========================================

with open(OUTPUT, "w", encoding="utf-8") as file:

    json.dump(
        state,
        file,
        indent=4,
        allow_nan=False
    )

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("=" * 45)
print("ARCHTWIN AI - INTEGRATION ENGINE")
print("=" * 45)

print("Timestamp:", selected_time)
print("Data source: Synthetic")

for floor in floors:

    print(
        floor["floor_id"],
        "| Occupancy:",
        floor["occupancy_pct"],
        "% | Status:",
        floor["status"]
    )

print("\nPredicted total occupancy:",
      round(total_occupancy, 2))

print("Predicted energy:",
      round(total_energy, 3), "kWh")

print("HVAC alerts:", active_alerts)

print("\nBuilding state exported to:")
print(OUTPUT)

print("\nARCHTWIN AI - INTEGRATION COMPLETE")
