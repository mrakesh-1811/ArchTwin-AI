
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

# ==========================================
# ARCHTWIN AI - 3D OCCUPANCY HEATMAP
# ==========================================

ROOT = Path(bpy.data.filepath).parent
DATA = ROOT / "data" / "building_state.json"
OUTPUT = ROOT / "ArchTwin_Heatmap.glb"

if Path(bpy.data.filepath).name != "ArchTwin_AI_V2.blend":
    raise RuntimeError("Open ArchTwin_AI_V2.blend first!")

if not DATA.exists():
    raise FileNotFoundError(DATA)

with open(DATA, encoding="utf-8") as file:
    state = json.load(file)

records = state.get("floors", [])

# ==========================================
# HEATMAP COLLECTION
# ==========================================

NAME = "ArchTwin_Heatmap_V2"

collection = bpy.data.collections.get(NAME)

if collection is None:
    collection = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(collection)

collection.hide_viewport = False
collection.hide_render = False

# Remove previously generated heatmap objects only

for obj in list(collection.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# ==========================================
# OCCUPANCY DATA
# ==========================================

def get_occupancy(floor):

    for record in records:

        if (
            str(record.get("floor_number")) == str(floor)
            or str(record.get("floor_id")) == f"F{floor:02d}"
        ):

            value = record.get(
                "occupancy_pct",
                record.get("predicted_occupancy_pct")
            )

            try:
                value = float(value)

                if math.isfinite(value) and 0 <= value <= 100:
                    return value

            except (ValueError, TypeError):
                pass

    return None


def get_color(value):

    if value is None:
        return (0.4, 0.4, 0.4), "UNKNOWN"

    if value < 30:
        return (0.02, 0.8, 0.15), "LOW"

    if value < 70:
        return (1.0, 0.65, 0.02), "MEDIUM"

    return (1.0, 0.03, 0.03), "HIGH"


# ==========================================
# HEATMAP MATERIAL
# ==========================================

def create_material(floor, color):

    name = f"Heatmap_F{floor:02d}"

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.diffuse_color = (*color, 0.55)

    bsdf = mat.node_tree.nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = (*color, 1)

    bsdf.inputs["Alpha"].default_value = 0.55

    bsdf.inputs["Roughness"].default_value = 0.4

    bsdf.inputs["Emission Color"].default_value = (*color, 1)

    bsdf.inputs["Emission Strength"].default_value = 0.3

    mat.surface_render_method = "BLENDED"

    return mat


# ==========================================
# GENERATE FIVE HEATMAP LAYERS
# ==========================================

for floor in range(1, 6):

    slab = bpy.data.objects.get(
        f"Slab_{floor-1:02d}"
    )

    if slab is None:
        raise RuntimeError(f"Missing slab for floor {floor}")

    corners = [
        slab.matrix_world @ Vector(corner)
        for corner in slab.bound_box
    ]

    min_x = min(v.x for v in corners)
    max_x = max(v.x for v in corners)

    min_y = min(v.y for v in corners)
    max_y = max(v.y for v in corners)

    top_z = max(v.z for v in corners)

    occupancy = get_occupancy(floor)

    color, status = get_color(occupancy)

    mat = create_material(floor, color)

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(
            (min_x + max_x) / 2,
            (min_y + max_y) / 2,
            top_z + 0.065
        )
    )

    obj = bpy.context.object

    obj.name = f"Occupancy_Heatmap_F{floor:02d}"

    obj.dimensions = (
        max_x - min_x - 0.4,
        max_y - min_y - 0.4,
        0.04
    )

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    collection.objects.link(obj)

    for col in list(obj.users_collection):

        if col != collection:
            col.objects.unlink(obj)

    obj.data.materials.append(mat)

    obj["floor"] = floor
    obj["occupancy_status"] = status

    if occupancy is not None:
        obj["occupancy_pct"] = occupancy

    print(
        f"Floor {floor:02d}: "
        f"{occupancy}% - {status}"
    )


# ==========================================
# EXPORT BUILDING WITH HEATMAP
# ==========================================

EXPORT_COLLECTIONS = [
    "Collection",
    "ArchTwin_Interiors",
    "ArchTwin_Finish",
    "ArchTwin_HVAC",
    "ArchTwin_Heatmap_V2"
]

collection_states = []
object_states = []

original_selection = list(bpy.context.selected_objects)
original_active = bpy.context.view_layer.objects.active

try:

    objects = {}

    for name in EXPORT_COLLECTIONS:

        col = bpy.data.collections.get(name)

        if col:

            collection_states.append(
                (col, col.hide_viewport)
            )

            col.hide_viewport = False

            for obj in col.all_objects:

                if obj.type == "MESH":
                    objects[obj.name] = obj

    bpy.context.view_layer.update()

    bpy.ops.object.select_all(action="DESELECT")

    for obj in objects.values():

        if obj.name not in bpy.context.view_layer.objects:
            continue

        object_states.append(
            (obj, obj.hide_get(), obj.hide_viewport)
        )

        obj.hide_viewport = False
        obj.hide_set(False)
        obj.select_set(True)

    bpy.context.view_layer.update()

    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT),
        export_format="GLB",
        use_selection=True,
        export_animations=False,
        export_lights=False
    )

    print("HEATMAP EXPORT COMPLETE")
    print("Saved to:", OUTPUT)

finally:

    bpy.ops.object.select_all(action="DESELECT")

    for obj, hidden, viewport in object_states:
        obj.hide_set(hidden)
        obj.hide_viewport = viewport

    for col, hidden in collection_states:
        col.hide_viewport = hidden

    bpy.context.view_layer.update()

    for obj in original_selection:

        if obj.visible_get():
            obj.select_set(True)

    bpy.context.view_layer.objects.active = original_active

print("ARCHTWIN AI OCCUPANCY HEATMAP READY")

