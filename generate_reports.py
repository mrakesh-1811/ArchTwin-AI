
import json
from pathlib import Path
from floor_optimizer import (
    optimize_space,
    recommendations,
    DEPARTMENTS
)

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data/department_building_state_v3.json"

OUTPUT = ROOT / "optimization"
OUTPUT.mkdir(exist_ok=True)

state = json.loads(
    STATE.read_text(encoding="utf-8")
)

for row in state["floors"]:

    floor_id = row["floor_id"]
    config = DEPARTMENTS[floor_id]

    occupancy = float(
        row["predicted_occupancy_pct"]
    )

    capacity = int(row["capacity"])

    circulation = 25
    growth = 10

    result = optimize_space(
        floor_id,
        occupancy,
        capacity,
        circulation,
        growth
    )

    report = {
        "floor_id": floor_id,
        "department": config["name"],
        "gross_area_m2": 660,
        "occupancy_pct": occupancy,
        "space_per_person_assumption":
            config["space_per_person"],
        "circulation_pct": circulation,
        "growth_pct": growth,
        "optimization": result,
        "recommendations": recommendations(
            floor_id,
            occupancy,
            result
        ),
        "data_source": "synthetic",
        "design_status": "conceptual"
    }

    path = OUTPUT / f"{floor_id}_Optimization.json"

    if path.exists():
        print(f"SKIPPED existing: {path.name}")
        continue

    path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(f"SUCCESS: {path.name}")

print("REPORT GENERATION COMPLETE")

