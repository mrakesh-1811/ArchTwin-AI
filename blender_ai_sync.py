
import bpy
import json
from pathlib import Path

# ==========================================
# ARCHTWIN AI - BLENDER INTEGRATION
# Compatible with Blender 5.1
# ==========================================

scene = bpy.context.scene

# ==========================================
# LOCATE PROJECT DATA
# ==========================================

if not bpy.data.filepath:
    raise RuntimeError("Save your Blender file first.")

ROOT = Path(bpy.data.filepath).parent
DATA = ROOT / "data" / "building_state.json"

if not DATA.exists():
    raise FileNotFoundError(
        f"Building state not found: {DATA}"
    )

with open(DATA, "r", encoding="utf-8") as file:
    state = json.load(file)

floors = state["floors"]

if len(floors) != 5:
    raise ValueError("Expected five floors.")

if {f["floor_number"] for f in floors} != set(range(1, 6)):
    raise ValueError("Invalid floor numbers.")

# ==========================================
# BUILDING DIMENSIONS
# ==========================================

WIDTH = 30.0
DEPTH = 22.0

HEIGHT = float(
    scene.get("building_height_m", 18.0)
)

FLOOR_HEIGHT = HEIGHT / 5

# ==========================================
# CREATE DEDICATED AI COLLECTION
# ==========================================

COLLECTION_NAME = "ArchTwin_AI_LiveOverlay"

old = bpy.data.collections.get(COLLECTION_NAME)

if old:
    for obj in list(old.objects):
        bpy.data.objects.remove(
            obj, do_unlink=True
        )

    bpy.data.collections.remove(old)

overlay = bpy.data.collections.new(
    COLLECTION_NAME
)

scene.collection.children.link(overlay)

# Hide previous static visualization layers
# without deleting their objects.

for collection in bpy.data.collections:

    name = collection.name.lower()

    if (
        "heatmap" in name
        or collection.name == "ArchTwin_DigitalTwin"
    ):

        collection.hide_viewport = True
        collection.hide_render = True

# ==========================================
# MATERIALS
# ==========================================

def make_material(name, color):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    bsdf = mat.node_tree.nodes.get(
        "Principled BSDF"
    )

    bsdf.inputs["Base Color"].default_value = (
        *color, 1
    )

    bsdf.inputs["Roughness"].default_value = 0.35

    bsdf.inputs["Emission Color"].default_value = (
        *color, 1
    )

    bsdf.inputs["Emission Strength"].default_value = 1.5

    return mat


materials = {
    "LOW": make_material(
        "AI_Low_Occupancy",
        (0.02, 0.8, 0.15)
    ),

    "MODERATE": make_material(
        "AI_Moderate_Occupancy",
        (1.0, 0.55, 0.02)
    ),

    "HIGH": make_material(
        "AI_High_Occupancy",
        (1.0, 0.025, 0.025)
    )
}

# ==========================================
# OBJECT CREATION
# ==========================================

def move_to_overlay(obj):

    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)

    overlay.objects.link(obj)


def create_cube(name, location, dimensions, mat):

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=location
    )

    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions

    obj.data.materials.append(mat)

    move_to_overlay(obj)

    return obj


# ==========================================
# FLOOR OCCUPANCY INDICATORS
# ==========================================

for floor in floors:

    number = floor["floor_number"]
    status = floor["status"]
    percent = floor["occupancy_pct"]

    mat = materials[status]

    z = (number - 1) * FLOOR_HEIGHT + 0.18

    # Front and back indicators

    for side in [-1, 1]:

        obj = create_cube(
            f"AI_Floor_{number:02d}_X_{side}",
            (0, side * (DEPTH / 2 + 0.10), z),
            (WIDTH + 0.2, 0.12, 0.10),
            mat
        )

        obj["floor_id"] = floor["floor_id"]
        obj["occupancy_pct"] = percent
        obj["occupancy_status"] = status

    # Left and right indicators

    for side in [-1, 1]:

        obj = create_cube(
            f"AI_Floor_{number:02d}_Y_{side}",
            (side * (WIDTH / 2 + 0.10), 0, z),
            (0.12, DEPTH + 0.2, 0.10),
            mat
        )

        obj["floor_id"] = floor["floor_id"]
        obj["occupancy_pct"] = percent
        obj["occupancy_status"] = status

# ==========================================
# STORE AI DATA IN BLENDER
# ==========================================

summary = state["building"]

scene["ai_data_source"] = "synthetic"
scene["ai_mode"] = "historical_prediction_replay"

scene["ai_timestamp"] = state["timestamp"]

scene["ai_forecast_timestamp"] = (
    state["forecast_timestamp"]
)

scene["ai_predicted_occupancy"] = (
    summary["predicted_total_occupancy"]
)

scene["ai_average_occupancy_pct"] = (
    summary["average_occupancy_pct"]
)

scene["ai_predicted_energy_kwh"] = (
    summary["predicted_total_energy_kwh"]
)

scene["ai_hvac_alerts"] = (
    summary["active_alerts"]
)

scene["ai_building_state"] = json.dumps(state)

# ==========================================
# LIGHTWEIGHT VIEWPORT SETTINGS
# ==========================================

for screen in bpy.data.screens:

    for area in screen.areas:

        if area.type == "VIEW_3D":

            shading = area.spaces.active.shading

            shading.type = "SOLID"
            shading.color_type = "MATERIAL"

scene.render.engine = "BLENDER_EEVEE"

bpy.ops.object.select_all(action="DESELECT")

# ==========================================
# RESULTS
# ==========================================

print("=" * 50)
print("ARCHTWIN AI - BLENDER SYNCHRONIZED")
print("=" * 50)

for floor in floors:

    print(
        floor["floor_id"],
        floor["occupancy_pct"],
        "%",
        floor["status"]
    )

print("HVAC alerts:", summary["active_alerts"])
print("AI overlay created successfully!")
print("ARCHTWIN AI - SYNC COMPLETE")
