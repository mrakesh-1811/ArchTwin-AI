
import numpy as np
import pandas as pd
from pathlib import Path

# ArchTwin AI - IoT Data Simulation

rng = np.random.default_rng(42)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

FLOORS = 5
CAPACITY = 24
DAYS = 90

timestamps = pd.date_range(
    start="2026-01-01",
    periods=DAYS * 96,
    freq="15min"
)

records = []

for timestamp in timestamps:

    hour = timestamp.hour + timestamp.minute / 60
    weekday = timestamp.dayofweek
    weekend = int(weekday >= 5)

    outdoor_temp = (
        29
        + 5 * np.sin(2 * np.pi * (hour - 9) / 24)
        + rng.normal(0, 0.8)
    )

    for floor in range(1, FLOORS + 1):

        # Occupancy simulation
        if weekend:
            rate = rng.uniform(0.01, 0.15)

        elif 8 <= hour < 18:
            rate = (
                0.85
                - 0.025 * abs(hour - 13)
                + rng.normal(0, 0.08)
            )

            if 12.5 <= hour < 14:
                rate *= 0.65

        else:
            rate = rng.uniform(0, 0.10)

        rate *= 0.85 + floor * 0.05
        rate = np.clip(rate, 0, 1)

        people = int(round(CAPACITY * rate))
        occupancy = people / CAPACITY * 100

        # Environmental sensor simulation
        temperature = (
            23
            + 0.06 * people
            + 0.12 * (outdoor_temp - 29)
            + rng.normal(0, 0.5)
        )

        humidity = np.clip(
            48 + people * 0.35 + rng.normal(0, 3),
            30, 85
        )

        co2 = max(
            400,
            420 + people * 22 + rng.normal(0, 25)
        )

        # HVAC simulation
        hvac_load = np.clip(
            20
            + occupancy * 0.5
            + max(0, outdoor_temp - 24) * 2
            + rng.normal(0, 4),
            5, 100
        )

        # Energy consumption
        lighting_kw = 0.8 + rate * 3.5
        computer_kw = people * 0.12
        hvac_kw = hvac_load * 0.08

        power = max(
            0,
            lighting_kw
            + computer_kw
            + hvac_kw
            + 1.5
            + rng.normal(0, 0.2)
        )

        energy = power * 0.25

        if occupancy < 50:
            status = "LOW"
        elif occupancy < 80:
            status = "MEDIUM"
        else:
            status = "HIGH"

        records.append({
            "timestamp": timestamp,
            "floor_id": f"F{floor:02d}",
            "hour": hour,
            "day_of_week": weekday,
            "is_weekend": weekend,
            "occupancy_count": people,
            "occupancy_pct": round(occupancy, 2),
            "temperature_c": round(temperature, 2),
            "outdoor_temperature_c": round(outdoor_temp, 2),
            "humidity_pct": round(humidity, 2),
            "co2_ppm": round(co2, 2),
            "hvac_load_pct": round(hvac_load, 2),
            "power_kw": round(power, 3),
            "energy_kwh": round(energy, 3),
            "occupancy_status": status,
            "data_source": "synthetic"
        })

df = pd.DataFrame(records)

# Data quality validation
assert len(df) == 43200
assert not df.isnull().any().any()
assert df["occupancy_pct"].between(0, 100).all()
assert df["energy_kwh"].ge(0).all()
assert not df.duplicated(
    ["timestamp", "floor_id"]
).any()

# Save dataset
output = DATA_DIR / "building_sensor_data.csv"
df.to_csv(output, index=False)

print("=" * 45)
print("ARCHTWIN AI - DATASET GENERATED")
print("=" * 45)
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Building floors:", FLOORS)
print("Simulation days:", DAYS)
print("Missing values:", df.isnull().sum().sum())
print("Dataset saved to:", output)
print("Data validation successful!")