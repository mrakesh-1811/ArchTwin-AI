
import ast
import json
import hashlib
import math
import struct

from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent

REPORTS = ROOT / "alternatives" / "reports"
MODELS = ROOT / "alternatives" / "models"

RESULTS = []

FLOORS = ["F01", "F02", "F03", "F04", "F05"]
STRATEGIES = ["A", "B", "C"]


# ==========================================
# TEST RESULT ENGINE
# ==========================================

def check(name, condition, details=""):

    passed = bool(condition)

    RESULTS.append({
        "test": name,
        "status": "PASS" if passed else "FAIL",
        "details": str(details)
    })

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")

    if not passed and details:
        print("       ", details)

    return passed


def sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def read_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


# ==========================================
# GLB FILE STRUCTURE VALIDATION
# ==========================================

def valid_glb(path):

    with path.open("rb") as file:

        header = file.read(12)

        if len(header) != 12:
            return False

        magic, version, length = struct.unpack(
            "<4sII", header
        )

        return (
            magic == b"glTF"
            and version == 2
            and length == path.stat().st_size
            and length > 20
        )


# ==========================================
# 1. PYTHON SOURCE TESTS
# ==========================================

print("\n" + "=" * 60)
print("ARCHTWIN AI V3.9.1")
print("AUTOMATED PROJECT VALIDATION")
print("=" * 60)

print("\n1. PYTHON SOURCE VALIDATION")

modules = [
    "app.py",
    "floor_optimizer.py",
    "design_alternatives.py",
    "design_studio.py",
    "generate_all_floors.py",
    "generate_alternative_models.py",
    "generate_alternative_reports.py"
]

for name in modules:

    path = ROOT / name

    if not check(
        f"File exists: {name}",
        path.is_file()
    ):
        continue

    try:

        ast.parse(
            path.read_text(
                encoding="utf-8-sig"
            )
        )

        check(
            f"Python syntax: {name}",
            True
        )

    except Exception as error:

        check(
            f"Python syntax: {name}",
            False,
            error
        )


# ==========================================
# 2. ORIGINAL ARCHITECTURE
# ==========================================

print("\n2. ORIGINAL ARCHITECTURE")

for floor in FLOORS:

    path = (
        ROOT / "floor_models"
        / f"Floor_{floor[1:]}.glb"
    )

    exists = check(
        f"Original floor: {floor}",
        path.is_file()
    )

    if exists:

        check(
            f"Original GLB header: {floor}",
            valid_glb(path)
        )

        try:
            with path.open("rb") as model_file:
                model_file.seek(12)
                length, kind = struct.unpack("<I4s", model_file.read(8))
                if (
                    kind != b"JSON"
                    or length == 0
                    or length % 4 != 0
                    or length > path.stat().st_size - 20
                ):
                    raise ValueError("Invalid first GLB JSON chunk")
                model = json.loads(model_file.read(length).decode("utf-8"))

            if not isinstance(model, dict):
                raise ValueError("Expected a glTF JSON object")

            scenes = model.get("scenes", [])
            scene_index = model.get("scene", 0)
            if (
                not isinstance(scenes, list)
                or type(scene_index) is not int
                or not 0 <= scene_index < len(scenes)
                or not isinstance(scenes[scene_index], dict)
            ):
                raise ValueError("Missing or invalid default scene")

            roots = scenes[scene_index].get("nodes")
            nodes = model.get("nodes")
            if (
                not isinstance(roots, list)
                or not roots
                or not isinstance(nodes, list)
                or any(type(index) is not int or not 0 <= index < len(nodes)
                       for index in roots)
            ):
                raise ValueError("Floor scene has no valid root nodes")

            meshes = model.get("meshes")
            if not isinstance(meshes, list) or not meshes:
                raise ValueError("Floor model contains no meshes")
        except (OSError, ValueError, struct.error) as error:
            check(f"Original GLB scene: {floor}", False, error)
        else:
            check(f"Original GLB scene: {floor}", True)


# ==========================================
# 3. MACHINE LEARNING FILES
# ==========================================

print("\n3. MACHINE LEARNING ASSETS")

ml_files = [

    "data/department_sensor_data_v3.csv",

    "data/department_building_state_v3.json",

    "models/department_occupancy_v3.pkl",

    "models/department_energy_v3.pkl",

    "models/department_features_v3.json",

    "models/department_metrics_v3.json"

]

for name in ml_files:

    path = ROOT / name

    check(
        f"ML asset: {name}",
        path.is_file()
        and path.stat().st_size > 0
    )


# ==========================================
# 4. ALL 15 ARCHITECTURAL DESIGNS
# ==========================================

print("\n4. ARCHITECTURAL DESIGN VALIDATION")

for floor in FLOORS:

    for strategy in STRATEGIES:

        name = f"{floor}_Design_{strategy}"

        print("\nTesting:", name)

        report_path = REPORTS / f"{name}.json"

        model_path = MODELS / f"{name}.glb"

        meta_path = (
            MODELS / f"{name}_metadata.json"
        )

        files_ready = all([
            report_path.is_file(),
            model_path.is_file(),
            meta_path.is_file()
        ])

        if not check(
            f"{name}: required files",
            files_ready
        ):
            continue

        try:

            report = read_json(report_path)
            meta = read_json(meta_path)

            optimization = report["optimization"]

            # Model format

            check(
                f"{name}: GLB header",
                valid_glb(model_path)
            )

            # Report identity

            check(
                f"{name}: report identity",
                report["floor_id"] == floor
                and report["strategy_id"] == strategy
            )

            check(
                f"{name}: metadata identity",
                meta["floor_id"] == floor
                and meta["strategy_id"] == strategy
            )

            # Integrity hashes

            check(
                f"{name}: report integrity",
                sha256(report_path)
                == meta["report_sha256"]
            )

            check(
                f"{name}: model integrity",
                sha256(model_path)
                == meta["glb_sha256"]
            )

            # Architectural area calculations

            activity = float(
                meta["actual_activity_area"]
            )

            flexible = float(
                meta["actual_flexible_area"]
            )

            circulation = float(
                optimization["circulation_area"]
            )

            service = float(
                optimization["service_area"]
            )

            areas = [
                activity,
                flexible,
                circulation,
                service
            ]

            total = sum(areas)

            check(
                f"{name}: nonnegative areas",
                all(
                    math.isfinite(a) and a >= 0
                    for a in areas
                )
            )

            check(
                f"{name}: total floor area",
                abs(total - 660.0) <= 0.1,
                f"Calculated area: {total:.3f} m2"
            )

            # Seating validation

            generated = meta["generated_seats"]

            planned = report["planned_seats"]

            target = report["common_demand"]

            check(
                f"{name}: valid seating counts",
                all(
                    isinstance(v, int)
                    and not isinstance(v, bool)
                    and v >= 0
                    for v in [
                        generated,
                        planned,
                        target
                    ]
                )
            )

            check(
                f"{name}: valid planning score",
                0 <= report["planning_score"] <= 100
            )

            print("  Planned seats:", planned)
            print("  Generated seats:", generated)
            print("  Common demand:", target)

            print(
                "  Demand gap:",
                max(0, target - generated)
            )

            # A demand gap is a design limitation,
            # not necessarily a software failure.

            if generated < target:

                print(
                    "  [ADVISORY] "
                    "Design does not meet common demand."
                )

        except Exception as error:

            check(
                f"{name}: data validation",
                False,
                error
            )


# ==========================================
# 5. FINAL TEST SUMMARY
# ==========================================

passed = sum(
    r["status"] == "PASS"
    for r in RESULTS
)

failed = sum(
    r["status"] == "FAIL"
    for r in RESULTS
)

total = len(RESULTS)

rate = (
    passed / total * 100
    if total else 0
)

summary = {

    "project": "ArchTwin AI",

    "version": "3.9.1",

    "tested_at":
        datetime.now().isoformat(),

    "total_tests": total,

    "passed": passed,

    "failed": failed,

    "pass_rate": round(rate, 2),

    "results": RESULTS

}

output = ROOT / "reports"

output.mkdir(
    parents=True,
    exist_ok=True
)

report_file = (
    output / "project_validation.json"
)

report_file.write_text(

    json.dumps(summary, indent=4),

    encoding="utf-8"

)

print("\n" + "=" * 60)

print("ARCHTWIN AI VALIDATION SUMMARY")

print("=" * 60)

print("Total checks:", total)

print("Passed:", passed)

print("Failed:", failed)

print(f"Pass rate: {rate:.2f}%")

print("Report saved:", report_file)

if failed == 0:

    print("ALL AUTOMATED CHECKS PASSED")

else:

    print("\nFAILED CHECKS:")

    for result in RESULTS:

        if result["status"] == "FAIL":

            print(
                "-",
                result["test"],
                result["details"]
            )

print("=" * 60)

raise SystemExit(1 if failed else 0)
