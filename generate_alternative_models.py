
import bpy
import json
import hashlib
import ast

from pathlib import Path

# ==========================================
# ARCHTWIN AI V3.8.1
# AUTOMATED ARCHITECTURAL ALTERNATIVES
# ==========================================

if not bpy.data.filepath:
    raise RuntimeError(
        "Open a saved ArchTwin Blender file first."
    )

ROOT = Path(bpy.data.filepath).parent

REPORTS = ROOT / "alternatives" / "reports"

MODELS = ROOT / "alternatives" / "models"

MODELS.mkdir(
    parents=True,
    exist_ok=True
)

# ==========================================
# LOAD EXISTING V3.7 GENERATOR
# ==========================================

wrapper = (
    ROOT / "generate_all_floors.py"
).read_text(encoding="utf-8")

tree = ast.parse(wrapper)

loop = next(
    n for n in tree.body
    if isinstance(n, ast.Try)
)

setup = "\n".join(
    wrapper.splitlines()[:loop.lineno - 1]
)

prepared = {}

exec(
    compile(
        setup,
        "v37_setup",
        "exec"
    ),
    prepared
)

source = prepared["source"]

# ==========================================
# PRESERVE EXISTING MODELS AND SCENES
# ==========================================

replacements = {

    'OUTPUT = ROOT / f"{floor_id}_Optimized.glb"':
        'OUTPUT = ALT_OUTPUT',

    'COLLECTION_NAME = f"AI_Optimized_{floor_id}"':
        'COLLECTION_NAME = "AI_Alternative_" + ALT_ID',

    'scene_name = f"Optimized_{floor_id}"':
        'scene_name = "Alternative_" + ALT_ID',

    'mat = bpy.data.materials.get(name)':
        'name = "ALT_" + name\n    mat = bpy.data.materials.get(name)'

}

for old, new in replacements.items():

    if source.count(old) != 1:

        raise RuntimeError(
            "Unexpected generator source: " + old
        )

    source = source.replace(
        old,
        new,
        1
    )

compiled = compile(
    source,
    "alternative_generator",
    "exec"
)

# ==========================================
# PREPARE ALL 15 DESIGN REPORTS
# ==========================================

jobs = []

FLOORS = [
    "F01",
    "F02",
    "F03",
    "F04",
    "F05"
]

STRATEGIES = [
    "A",
    "B",
    "C"
]

for fid in FLOORS:

    for strategy in STRATEGIES:

        name = f"{fid}_Design_{strategy}"

        path = REPORTS / f"{name}.json"

        if not path.exists():

            raise FileNotFoundError(
                f"Missing design report: {path.name}"
            )

        report = json.loads(
            path.read_text(encoding="utf-8")
        )

        if (
            report["floor_id"] != fid
            or report["strategy_id"] != strategy
        ):

            raise ValueError(
                "Report identity mismatch: "
                + path.name
            )

        jobs.append(
            (name, path, report)
        )

# ==========================================
# AUTOMATIC BLENDER GENERATION
# ==========================================

original = bpy.context.window.scene

count = 0

print("=" * 60)

print("ARCHTWIN AI V3.8.1")

print("Starting architectural generation")

print("Total models:", len(jobs))

print("=" * 60)

try:

    for name, path, report in jobs:

        print("\nGenerating:", name)

        output = MODELS / f"{name}.glb"

        ns = {

            "REPORT_PATH": path,

            "ALT_OUTPUT": output,

            "ALT_ID": name,

            "__name__": "__main__"

        }

        exec(
            compiled,
            ns
        )

        if (
            "FINISHED" not in ns["export_status"]
            or not output.is_file()
        ):

            raise RuntimeError(
                "Export failed: " + name
            )

        # ==================================
        # MODEL VERIFICATION METADATA
        # ==================================

        meta = {

            "floor_id":
                report["floor_id"],

            "strategy_id":
                report["strategy_id"],

            "report_sha256":
                hashlib.sha256(
                    path.read_bytes()
                ).hexdigest(),

            "glb_sha256":
                hashlib.sha256(
                    output.read_bytes()
                ).hexdigest(),

            "generated_seats":
                ns["placed"],

            "future_demand":
                ns["target"],

            "actual_activity_area":
                ns["actual_activity"],

            "actual_flexible_area":
                ns["actual_flex"]

        }

        metadata_path = (
            MODELS / f"{name}_metadata.json"
        )

        metadata_path.write_text(
            json.dumps(meta, indent=2),
            encoding="utf-8"
        )

        count += 1

        print(
            f"[OK] {name}: "
            f"{meta['generated_seats']} seats"
        )

        print(
            f"Progress: {count}/15"
        )

finally:

    bpy.context.window.scene = original

# ==========================================
# FINAL GENERATION REPORT
# ==========================================

print("=" * 60)

print("ARCHTWIN AI V3.8.1")

print(
    f"ALTERNATIVE EXPORTS COMPLETE: {count}/15"
)

print("Output directory:", MODELS)

print("=" * 60)
