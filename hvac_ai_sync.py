import bpy
import json
from pathlib import Path
from mathutils import Vector

# ==========================================
# ARCHTWIN AI - HVAC SYNCHRONIZATION
# Blender 5.1.2
# ==========================================

scene = bpy.context.scene

if not bpy.data.filepath:
    raise RuntimeError("Save your Blender project first.")

ROOT = Path(bpy.data.filepath).parent
DATA = ROOT / "data" / "building_state.json"

if not DATA.exists():
    raise FileNotFoundError(str(DATA))

with open(DATA, encoding="utf-8") as file:
    state = json.load(file)

# Find HVAC records automatically

def find_records(node):
    if isinstance(node, dict):
        if "unit_id" in node and "predicted_fault" in node:
            yield node
        else:
            for value in node.values():
                yield from find_records(value)

    elif isinstance(node, list):
        for value in node:
            yield from find_records(value)


records = list(find_records(state))

expected = {
    "HVAC_01",
    "HVAC_02",
    "HVAC_03",
    "HVAC_04"
}

if len(records) != 4:
    raise ValueError("Expected four HVAC records.")

if {r["unit_id"] for r in records} != expected:
    raise ValueError("Invalid HVAC equipment IDs.")

# Validate equipment before modifying scene

equipment = {}

for record in records:
    unit_id = record["unit_id"]
    number = unit_id.split("_")[-1]

    obj = bpy.data.objects.get(
        f"TWIN_AHU_{number}"
    )

    if obj is None:
        raise RuntimeError(
            f"Equipment not found: {unit_id}"
        )

    if record["predicted_fault"] not in (0, 1):
        raise ValueError(
            f"Invalid prediction: {unit_id}"
        )

    equipment[unit_id] = obj

# ==========================================
# CREATE INDICATOR COLLECTION
# ==========================================

collection_name = "ArchTwin_AI_HVAC_Status"

collection = bpy.data.collections.get(
    collection_name
)

if collection is None:
    collection = bpy.data.collections.new(
        collection_name
    )

if collection.name not in scene.collection.children:
    scene.collection.children.link(collection)

# Remove only previous generated indicators

for obj in list(collection.objects):
    bpy.data.objects.remove(
        obj,
        do_unlink=True
    )

collection.hide_render = False
collection.hide_viewport = False

# ==========================================
# STATUS MATERIALS
# ==========================================

def create_material(name, color):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    nodes.clear()

    emission = nodes.new(
        "ShaderNodeEmission"
    )

    emission.inputs["Color"].default_value = (
        *color, 1
    )

    emission.inputs["Strength"].default_value = 2

    output = nodes.new(
        "ShaderNodeOutputMaterial"
    )

    mat.node_tree.links.new(
        emission.outputs[0],
        output.inputs["Surface"]
    )

    return mat


green = create_material(
    "AI_HVAC_Normal",
    (0.02, 0.8, 0.12)
)

red = create_material(
    "AI_HVAC_Fault",
    (1.0, 0.025, 0.025)
)

# ==========================================
# CREATE EQUIPMENT INDICATORS
# ==========================================

def move_to_collection(obj):

    for old in list(obj.users_collection):
        old.objects.unlink(obj)

    collection.objects.link(obj)


alerts = 0

for record in records:

    unit_id = record["unit_id"]
    obj = equipment[unit_id]

    fault = bool(record["predicted_fault"])

    material = red if fault else green
    status = "FAULT" if fault else "NORMAL"

    alerts += int(fault)

    # Actual equipment geometry boundaries

    corners = [
        obj.matrix_world @ Vector(v)
        for v in obj.bound_box
    ]

    x = sum(v.x for v in corners) / 8
    y = sum(v.y for v in corners) / 8
    z = max(v.z for v in corners) + 0.65

    # Status sphere

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        radius=0.20,
        location=(x, y, z)
    )

    indicator = bpy.context.object

    indicator.name = f"AI_{unit_id}_Indicator"

    move_to_collection(indicator)

    indicator.data.materials.append(material)

    # Store actual AI prediction metadata

    indicator["unit_id"] = unit_id
    indicator["status"] = status
    indicator["predicted_fault"] = int(fault)

    indicator["temperature_c"] = float(
        record["temperature_c"]
    )

    indicator["fault_probability"] = float(
        record["fault_probability"]
    )

    indicator["vibration_mm_s"] = float(
        record["vibration_mm_s"]
    )

    indicator["data_source"] = state.get(
        "data_source", "unknown"
    )

    # Equipment label

    bpy.ops.object.text_add(
        location=(x, y, z + 0.5)
    )

    label = bpy.context.object

    label.name = f"AI_{unit_id}_Label"

    label.data.body = (
        f"{unit_id}\n"
        f"{status}\n"
        f"{record['temperature_c']:.1f} C"
    )

    label.data.align_x = "CENTER"
    label.data.align_y = "CENTER"
    label.data.size = 0.32

    if scene.camera:
        label.rotation_euler = (
            scene.camera.matrix_world
            .to_quaternion()
            .to_euler()
        )

    move_to_collection(label)

    label.data.materials.append(material)

    print(
        unit_id,
        status,
        record["temperature_c"]
    )

# ==========================================
# FINAL SETTINGS
# ==========================================

scene["hvac_units"] = len(records)
scene["hvac_active_alerts"] = alerts
scene["hvac_data_source"] = state.get(
    "data_source", "unknown"
)

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_percentage = 50

bpy.ops.object.select_all(action="DESELECT")

print("=" * 45)
print("ARCHTWIN AI - HVAC SYNC COMPLETE")
print("Equipment monitored:", len(records))
print("Active alerts:", alerts)
print("=" * 45)
