
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

DATA.mkdir(exist_ok=True)

rng = np.random.default_rng(42)

# ==========================================
# DEPARTMENT CONFIGURATION
# ==========================================

DEPARTMENTS = {
    "F01": {
        "name": "Reception & Administration",
        "capacity": 30,
        "equipment_kw": 3.0
    },
    "F02": {
        "name": "Cafeteria & Recreation",
        "capacity": 45,
        "equipment_kw": 12.0
    },
    "F03": {
        "name": "Engineering Workspace",
        "capacity": 30,
        "equipment_kw": 8.0
    },
    "F04": {
        "name": "AI & Robotics Laboratory",
        "capacity": 20,
        "equipment_kw": 18.0
    },
    "F05": {
        "name": "Executive Offices",
        "capacity": 18,
        "equipment_kw": 4.0
    }
}

# ==========================================
# OCCUPANCY PATTERNS
# ==========================================

def peak(hour, center, width):

    return np.exp(
        -0.5 * ((hour - center) / width) ** 2
    )


def occupancy_pattern(floor, hour, weekend):

    if floor == "F01":

        value = (
            0.75 * peak(hour, 9, 2)
            + 0.55 * peak(hour, 15, 2.5)
        )

    elif floor == "F02":

        value = (
            0.65 * peak(hour, 8.5, 1)
            + 0.95 * peak(hour, 13, 1.2)
            + 0.55 * peak(hour, 17.5, 1)
        )

    elif floor == "F03":

        value = (
            0.90 * peak(hour, 13.5, 4)
            - 0.20 * peak(hour, 13, 0.6)
        )

    elif floor == "F04":

        value = (
            0.85 * peak(hour, 15, 5)
            + 0.12 * peak(hour, 21, 3)
        )

    else:

        value = (
            0.55 * peak(hour, 10, 2)
            + 0.80 * peak(hour, 15, 2)
        )

    if weekend:

        value *= 0.45 if floor == "F04" else 0.20

    value += rng.normal(0, 0.06)

    return float(np.clip(value, 0, 1))


# ==========================================
# GENERATE 180 DAYS OF SENSOR DATA
# ==========================================

timestamps = pd.date_range(
    start="2026-01-01",
    periods=180 * 96,
    freq="15min"
)

rows = []

for timestamp in timestamps:

    hour = (
        timestamp.hour
        + timestamp.minute / 60
    )

    weekend = int(timestamp.dayofweek >= 5)

    outdoor_temp = (
        30
        + 5 * np.sin(
            2 * np.pi * (hour - 8) / 24
        )
        + rng.normal(0, 0.8)
    )

    for floor, config in DEPARTMENTS.items():

        capacity = config["capacity"]

        ratio = occupancy_pattern(
            floor,
            hour,
            weekend
        )

        occupants = int(
            round(ratio * capacity)
        )

        occupancy_pct = (
            occupants / capacity
        ) * 100

        indoor_temp = (
            23
            + 2.5 * ratio
            + 0.12 * (outdoor_temp - 25)
            + rng.normal(0, 0.4)
        )

        humidity = np.clip(
            48 + 12 * ratio
            + rng.normal(0, 3),
            30,
            80
        )

        co2 = max(
            400,
            420 + 850 * ratio
            + rng.normal(0, 35)
        )

        hvac_load = np.clip(
            15
            + 50 * ratio
            + 2 * max(outdoor_temp - 25, 0)
            + rng.normal(0, 4),
            0,
            100
        )

        lighting_kw = 0.8 + 2.5 * ratio

        equipment_kw = (
            config["equipment_kw"]
            * (0.2 + 0.8 * ratio)
        )

        hvac_kw = hvac_load / 100 * 12

        power_kw = max(
            0,
            lighting_kw
            + equipment_kw
            + hvac_kw
            + rng.normal(0, 0.3)
        )

        energy_kwh = power_kw * 0.25

        rows.append({
            "timestamp": timestamp,
            "floor_id": floor,
            "department": config["name"],
            "capacity": capacity,
            "hour": hour,
            "day_of_week": timestamp.dayofweek,
            "is_weekend": weekend,
            "occupants": occupants,
            "occupancy_pct": round(occupancy_pct, 2),
            "temperature_c": round(indoor_temp, 2),
            "outdoor_temperature_c": round(outdoor_temp, 2),
            "humidity_pct": round(float(humidity), 2),
            "co2_ppm": round(co2, 2),
            "hvac_load_pct": round(float(hvac_load), 2),
            "lighting_kw": round(lighting_kw, 3),
            "equipment_kw": round(equipment_kw, 3),
            "hvac_kw": round(hvac_kw, 3),
            "power_kw": round(power_kw, 3),
            "energy_kwh": round(energy_kwh, 4)
        })

# ==========================================
# PREPARE FUTURE PREDICTION TARGETS
# ==========================================

df = pd.DataFrame(rows)

df = df.sort_values(
    ["floor_id", "timestamp"]
).reset_index(drop=True)

df["target_occupancy_15min"] = (
    df.groupby("floor_id")["occupancy_pct"]
    .shift(-1)
)

df["target_energy_15min"] = (
    df.groupby("floor_id")["energy_kwh"]
    .shift(-1)
)

df = df.dropna().reset_index(drop=True)

# ==========================================
# SAVE DATASET
# ==========================================

output = DATA / "department_sensor_data_v3.csv"

df.to_csv(output, index=False)

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("=" * 55)
print("ARCHTWIN AI V3 - DEPARTMENT DATASET")
print("=" * 55)

print("Total records:", len(df))
print("Total features:", len(df.columns))
print("Simulation days: 180")
print("Sensor interval: 15 minutes")
print("Departments:", df["floor_id"].nunique())

print(
    "Simulated building capacity:",
    sum(
        item["capacity"]
        for item in DEPARTMENTS.values()
    )
)

print("\nDEPARTMENT SUMMARY")

summary = df.groupby("department").agg(
    records=("floor_id", "count"),
    avg_occupancy=("occupancy_pct", "mean"),
    avg_energy=("energy_kwh", "mean"),
    avg_temperature=("temperature_c", "mean")
)

print(summary.round(2).to_string())

print("\nDataset saved to:")
print(output)

print("\nDATASET GENERATION SUCCESSFUL")
