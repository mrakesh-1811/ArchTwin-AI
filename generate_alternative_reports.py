
import json
import math
from pathlib import Path

from floor_optimizer import (
    DEPARTMENTS,
    recommendations
)

from design_alternatives import (
    STRATEGIES,
    historical_demand,
    evaluate_design
)

ROOT = Path(__file__).resolve().parent

STATE = (
    ROOT / "data"
    / "department_building_state_v3.json"
)

OUTPUT = ROOT / "alternatives" / "reports"

OUTPUT.mkdir(parents=True, exist_ok=True)

state = json.loads(
    STATE.read_text(encoding="utf-8")
)

weights = {
    "Capacity": 40,
    "Circulation": 25,
    "Compactness": 20,
    "Flexibility": 15
}

count = 0

for row in state["floors"]:

    fid = row["floor_id"]

    if fid not in DEPARTMENTS:
        continue

    config = DEPARTMENTS[fid]

    capacity = int(row["capacity"])

    current = float(
        row["predicted_occupancy_pct"]
    )

    typical, peak, historical = historical_demand(
        fid,
        capacity,
        current
    )

    occupancy = peak

    basis = (
        "95th-percentile historical demand"
        if historical
        else "Current prediction fallback"
    )

    common_demand = math.ceil(
        math.ceil(capacity * occupancy / 100)
        * 1.10
    )

    for key, strategy in STRATEGIES.items():

        result, scores, seats = evaluate_design(
            fid,
            occupancy,
            capacity,
            strategy,
            common_demand
        )

        final_score = sum(
            scores[name] * weights[name]
            for name in weights
        ) / sum(weights.values())

        report = {

            "floor_id": fid,

            "department": config["name"],

            "strategy_id": key,

            "strategy": strategy["name"],

            "gross_area_m2": 660,

            "occupancy_pct": occupancy,

            "occupancy_basis": basis,

            "historical_data_available": historical,

            "space_per_person_assumption":
                config["space_per_person"],

            "circulation_pct":
                strategy["circulation"],

            "growth_pct":
                strategy["growth"],

            "common_demand": common_demand,

            "planned_seats": seats,

            "planning_score": round(
                final_score, 2
            ),

            "criterion_scores": scores,

            "optimization": result,

            "recommendations": recommendations(
                fid,
                occupancy,
                result
            ),

            "data_source": "synthetic",

            "design_status": "conceptual"

        }

        filename = (
            f"{fid}_Design_{key}.json"
        )

        path = OUTPUT / filename

        path.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        count += 1

        print(
            f"[SUCCESS] {filename} | "
            f"Seats: {seats} | "
            f"Score: {final_score:.2f}"
        )

print("=" * 60)

print("ARCHTWIN AI V3.8.1")

print("Total design reports generated:", count)

print("Output folder:", OUTPUT)

if count != 15:
    print("WARNING: Expected 15 reports.")

print("=" * 60)

