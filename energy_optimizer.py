
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# ARCHTWIN AI - ENERGY OPTIMIZATION ENGINE
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = DATA / "energy_optimization.csv"

df = pd.read_csv(DATA / "building_sensor_data.csv")

df["timestamp"] = pd.to_datetime(df["timestamp"])

# ==========================================
# CONFIGURATION
# ==========================================

ELECTRICITY_RATE = 8.0  # INR per kWh
CARBON_FACTOR = 0.70   # Assumed kg CO2 per kWh

HVAC_ENERGY_SHARE = 0.55
LIGHTING_ENERGY_SHARE = 0.20

# ==========================================
# OCCUPANCY CLASSIFICATION
# ==========================================

def occupancy_status(value):
    if value < 30:
        return "LOW"
    elif value < 70:
        return "MEDIUM"
    return "HIGH"


df["optimization_status"] = df[
    "occupancy_pct"
].apply(occupancy_status)

# ==========================================
# HVAC OPTIMIZATION
# ==========================================

def hvac_reduction(row):

    occupancy = row["occupancy_pct"]
    temperature = row["temperature_c"]
    co2 = row["co2_ppm"]
    humidity = row["humidity_pct"]

    # Avoid reductions during poor indoor conditions
    if co2 >= 1000:
        return 0.0

    if temperature >= 26 or temperature < 20:
        return 0.0

    if humidity > 65 or humidity < 30:
        return 0.0

    if occupancy < 30:
        return 0.30

    elif occupancy < 70:
        return 0.15

    return 0.05


df["hvac_reduction"] = df.apply(
    hvac_reduction,
    axis=1
)

# ==========================================
# LIGHTING OPTIMIZATION
# ==========================================

df["lighting_reduction"] = np.select(
    [
        df["occupancy_pct"] < 30,
        df["occupancy_pct"] < 70
    ],
    [
        0.40,
        0.20
    ],
    default=0.05
)

# ==========================================
# ENERGY CALCULATIONS
# ==========================================

df["baseline_energy_kwh"] = df["energy_kwh"]

df["hvac_energy_saved_kwh"] = (
    df["baseline_energy_kwh"]
    * HVAC_ENERGY_SHARE
    * df["hvac_reduction"]
)

df["lighting_energy_saved_kwh"] = (
    df["baseline_energy_kwh"]
    * LIGHTING_ENERGY_SHARE
    * df["lighting_reduction"]
)

df["energy_saved_kwh"] = (
    df["hvac_energy_saved_kwh"]
    + df["lighting_energy_saved_kwh"]
)

df["optimized_energy_kwh"] = (
    df["baseline_energy_kwh"]
    - df["energy_saved_kwh"]
).clip(lower=0)

df["savings_pct"] = (
    df["energy_saved_kwh"]
    / df["baseline_energy_kwh"].replace(0, np.nan)
    * 100
).fillna(0)

df["cost_saved_inr"] = (
    df["energy_saved_kwh"]
    * ELECTRICITY_RATE
)

df["carbon_saved_kg"] = (
    df["energy_saved_kwh"]
    * CARBON_FACTOR
)

# ==========================================
# SMART RECOMMENDATIONS
# ==========================================

def recommendation(row):

    if row["co2_ppm"] >= 1000:
        return "Review ventilation - high CO2"

    if row["temperature_c"] >= 26:
        return "Maintain cooling - high temperature"

    if row["temperature_c"] < 20:
        return "Review thermal comfort"

    if not 30 <= row["humidity_pct"] <= 65:
        return "Review humidity control"

    if row["occupancy_pct"] < 30:
        return "Consider reduced HVAC and lighting"

    elif row["occupancy_pct"] < 70:
        return "Consider moderate energy reduction"

    return "Maintain occupied operating mode"


df["recommendation"] = df.apply(
    recommendation,
    axis=1
)

# ==========================================
# FLOOR-WISE ANALYSIS
# ==========================================

floor_summary = df.groupby("floor_id").agg(
    baseline_energy_kwh=("baseline_energy_kwh", "sum"),
    optimized_energy_kwh=("optimized_energy_kwh", "sum"),
    energy_saved_kwh=("energy_saved_kwh", "sum"),
    average_occupancy_pct=("occupancy_pct", "mean"),
    cost_saved_inr=("cost_saved_inr", "sum"),
    carbon_saved_kg=("carbon_saved_kg", "sum")
).reset_index()

floor_summary["savings_pct"] = (
    floor_summary["energy_saved_kwh"]
    / floor_summary["baseline_energy_kwh"].replace(0, np.nan)
    * 100
).fillna(0)

# ==========================================
# BUILDING SUMMARY
# ==========================================

baseline = float(df["baseline_energy_kwh"].sum())
optimized = float(df["optimized_energy_kwh"].sum())
saved = float(df["energy_saved_kwh"].sum())

savings_pct = saved / baseline * 100 if baseline else 0

summary = {
    "project": "ArchTwin AI",
    "version": "1.0",
    "data_source": "synthetic",
    "method": "rule_based_scenario_estimation",
    "total_records": len(df),
    "simulation_days": int(
        df["timestamp"].dt.normalize().nunique()
    ),
    "baseline_energy_kwh": round(baseline, 2),
    "optimized_energy_kwh": round(optimized, 2),
    "energy_saved_kwh": round(saved, 2),
    "savings_pct": round(savings_pct, 2),
    "cost_saved_inr": round(
        float(df["cost_saved_inr"].sum()), 2
    ),
    "carbon_saved_kg": round(
        float(df["carbon_saved_kg"].sum()), 2
    ),
    "assumptions": {
        "electricity_rate_inr": ELECTRICITY_RATE,
        "carbon_factor_kg_per_kwh": CARBON_FACTOR,
        "hvac_energy_share": HVAC_ENERGY_SHARE,
        "lighting_energy_share": LIGHTING_ENERGY_SHARE
    },
    "floors": floor_summary.round(2).to_dict(
        orient="records"
    )
}

# ==========================================
# EXPORT RESULTS
# ==========================================

df.to_csv(OUTPUT, index=False)

floor_summary.round(2).to_csv(
    DATA / "floor_energy_summary.csv",
    index=False
)

with open(
    DATA / "energy_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("=" * 50)
print("ARCHTWIN AI - ENERGY OPTIMIZATION")
print("=" * 50)

print(f"Records analyzed: {len(df)}")
print(f"Baseline energy: {baseline:,.2f} kWh")
print(f"Optimized energy: {optimized:,.2f} kWh")
print(f"Potential energy saved: {saved:,.2f} kWh")
print(f"Potential savings: {savings_pct:.2f}%")

print(
    f"Estimated cost saved: "
    f"INR {summary['cost_saved_inr']:,.2f}"
)

print(
    f"Estimated carbon saved: "
    f"{summary['carbon_saved_kg']:,.2f} kg"
)

print("\nFLOOR-WISE ENERGY ANALYSIS")
print(floor_summary.round(2).to_string(index=False))

print("\nResults exported successfully!")
print("ARCHTWIN AI - OPTIMIZATION COMPLETE")

