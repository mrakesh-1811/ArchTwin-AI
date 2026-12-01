
import bpy
import json
import math

from pathlib import Path
from mathutils import Vector

# ==========================================
# ARCHTWIN AI V3.4
# AUTOMATED ARCHITECTURAL LAYOUT GENERATOR
# ==========================================

ROOT = Path(bpy.data.filepath).parent

REPORT = ROOT / "optimization/F03_Optimization.json"

if not REPORT.exists():
    raise FileNotFoundError(str(REPORT))

data = json.loads(
    REPORT.read_text(encoding="utf-8")
)

floor_id = data["floor_id"]
department = data["department"]
result = data["optimization"]

WIDTH = 30.0
DEPTH = 22.0

OUTPUT = ROOT / f"{floor_id}_Optimized.glb"

COLLECTION_NAME = f"AI_Optimized_{floor_id}"

# ==========================================
# CREATE SEPARATE SCENE
# ==========================================

scene_name = f"Optimized_{floor_id}"

scene = bpy.data.scenes.get(scene_name)

if scene is None:
    scene = bpy.data.scenes.new(scene_name)

bpy.context.window.scene = scene

collection = bpy.data.collections.get(
    COLLECTION_NAME
)

if collection is None:

    collection = bpy.data.collections.new(
        COLLECTION_NAME
    )

if collection.name not in scene.collection.children:

    scene.collection.children.link(collection)

# Remove previous generated layout only

for obj in list(collection.objects):

    bpy.data.objects.remove(
        obj,
        do_unlink=True
    )

# ==========================================
# MATERIALS
# ==========================================

def material(name, color, metallic=0):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.use_nodes = True

    bsdf = next(
        n for n in mat.node_tree.nodes
        if n.type == "BSDF_PRINCIPLED"
    )

    bsdf.inputs["Base Color"].default_value = (
        *color, 1
    )

    bsdf.inputs["Metallic"].default_value = metallic

    bsdf.inputs["Roughness"].default_value = 0.4

    mat.diffuse_color = (*color, 1)

    return mat


materials = {

    "base": material(
        "OPT_Concrete",
        (0.18, 0.22, 0.28)
    ),

    "activity": material(
        "OPT_Activity",
        (0.08, 0.35, 0.65)
    ),

    "circulation": material(
        "OPT_Circulation",
        (0.04, 0.65, 0.18)
    ),

    "service": material(
        "OPT_Service",
        (0.35, 0.38, 0.43)
    ),

    "flex": material(
        "OPT_Flexible",
        (0.85, 0.48, 0.04)
    ),

    "wood": material(
        "OPT_Wood",
        (0.48, 0.25, 0.10)
    ),

    "metal": material(
        "OPT_Metal",
        (0.08, 0.10, 0.14),
        0.7
    ),

    "screen": material(
        "OPT_Screen",
        (0.02, 0.45, 0.7)
    ),

    "wall": material(
        "OPT_Wall",
        (0.82, 0.85, 0.9)
    ),

    "seat": material(
        "OPT_Seat",
        (0.10, 0.15, 0.22)
    )
}

# ==========================================
# GEOMETRY FUNCTIONS
# ==========================================

def move_to_collection(obj):

    if collection not in obj.users_collection:

        collection.objects.link(obj)

    for col in list(obj.users_collection):

        if col != collection:
            col.objects.unlink(obj)


def cube(name, location, dimensions, mat):

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=location
    )

    obj = bpy.context.object

    obj.name = name

    obj.dimensions = dimensions

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    obj.data.materials.append(mat)

    move_to_collection(obj)

    return obj


def zone(name, x0, y0, x1, y1, mat):

    if x1 <= x0 or y1 <= y0:
        return

    cube(
        name,
        (
            (x0 + x1) / 2,
            (y0 + y1) / 2,
            0.035
        ),
        (
            x1 - x0,
            y1 - y0,
            0.07
        ),
        mat
    )


# ==========================================
# BASE FLOOR
# ==========================================

cube(
    "Optimized_Floor_Slab",
    (15, 11, -0.15),
    (30, 22, 0.3),
    materials["base"]
)

# ==========================================
# CALCULATE ARCHITECTURAL ZONES
# ==========================================

service_depth = (
    result["service_area"] / WIDTH
)

usable_depth = DEPTH - service_depth

corridor_width = (
    result["circulation_area"]
    / usable_depth
)

left = (
    WIDTH - corridor_width
) / 2

right = left + corridor_width

available_width = WIDTH - corridor_width

if available_width <= 0:
    raise ValueError("Invalid circulation allocation")

activity_depth = min(
    usable_depth,
    result["allocated_area"] / available_width
)

activity_start = DEPTH - activity_depth

# Service zone

zone(
    "Service_Area",
    0, 0,
    WIDTH, service_depth,
    materials["service"]
)

# Central circulation

zone(
    "Central_Circulation",
    left, service_depth,
    right, DEPTH,
    materials["circulation"]
)

# Activity areas

zone(
    "Activity_Left",
    0, activity_start,
    left, DEPTH,
    materials["activity"]
)

zone(
    "Activity_Right",
    right, activity_start,
    WIDTH, DEPTH,
    materials["activity"]
)

# Flexible areas

zone(
    "Flexible_Left",
    0, service_depth,
    left, activity_start,
    materials["flex"]
)

zone(
    "Flexible_Right",
    right, service_depth,
    WIDTH, activity_start,
    materials["flex"]
)

# ==========================================
# CUTAWAY WALLS
# ==========================================

cube(
    "Back_Wall",
    (15, 21.9, 0.65),
    (30, 0.2, 1.3),
    materials["wall"]
)

cube(
    "Left_Wall",
    (0.1, 11, 0.65),
    (0.2, 22, 1.3),
    materials["wall"]
)

# ==========================================
# FURNITURE GENERATORS
# ==========================================

def chair(x, y, name):

    cube(
        name + "_Seat",
        (x, y, 0.52),
        (0.48, 0.48, 0.10),
        materials["seat"]
    )

    cube(
        name + "_Back",
        (x, y - 0.20, 0.83),
        (0.48, 0.08, 0.60),
        materials["seat"]
    )

    cube(
        name + "_Support",
        (x, y, 0.27),
        (0.12, 0.12, 0.45),
        materials["metal"]
    )


def workstation(x, y, name, width=1.5):

    cube(
        name + "_Desk",
        (x, y, 0.82),
        (width, 0.8, 0.09),
        materials["wood"]
    )

    for offset in [-width/2 + 0.1,
                   width/2 - 0.1]:

        cube(
            name + "_Leg",
            (x + offset, y, 0.42),
            (0.08, 0.65, 0.70),
            materials["metal"]
        )

    cube(
        name + "_Monitor",
        (x, y + 0.22, 1.15),
        (0.55, 0.06, 0.34),
        materials["screen"]
    )

    cube(
        name + "_MonitorStand",
        (x, y + 0.22, 0.96),
        (0.08, 0.08, 0.20),
        materials["metal"]
    )

    chair(x, y - 0.85, name + "_Chair")


def dining_table(x, y, name):

    cube(
        name + "_Table",
        (x, y, 0.82),
        (1.6, 1.6, 0.10),
        materials["wood"]
    )

    cube(
        name + "_Support",
        (x, y, 0.42),
        (0.20, 0.20, 0.70),
        materials["metal"]
    )

    for i, (dx, dy) in enumerate([
        (0, -1.15),
        (0, 1.15),
        (-1.15, 0),
        (1.15, 0)
    ]):

        chair(
            x + dx,
            y + dy,
            name + f"_Chair_{i}"
        )


# ==========================================
# AUTOMATIC FURNITURE ALLOCATION
# ==========================================


target = int(result["future_demand"])

placed = 0
furniture_count = 0

if floor_id == "F02":
    spacing_x = 4.0
    spacing_y = 4.0
    margin_x = 1.7
    margin_y = 1.7
    front_clearance = 1.7
    back_clearance = 1.7
else:
    spacing_x = 3.0
    spacing_y = 3.0
    margin_x = 1.3
    margin_y = 1.2
    front_clearance = 0.5
    back_clearance = 1.2

# Try activity zones first.
# If necessary, use available flexible space.

zones = [
    (activity_start, DEPTH),
    (service_depth, activity_start)
]

for zone_start, zone_end in zones:

    for x_start, x_end in [
        (0, left),
        (right, WIDTH)
    ]:

        y = zone_start + back_clearance

        while y <= zone_end - front_clearance:

            x = x_start + margin_x

            while x <= x_end - margin_x:

                if placed >= target:
                    break

                furniture_count += 1

                name = (
                    f"{floor_id}_Furniture_"
                    f"{furniture_count:03d}"
                )

                if floor_id == "F02":

                    dining_table(x, y, name)
                    placed += 4

                elif floor_id == "F04":

                    workstation(
                        x, y, name,
                        width=2.0
                    )
                    placed += 1

                else:

                    workstation(x, y, name)
                    placed += 1

                x += spacing_x

            if placed >= target:
                break

            y += spacing_y

        if placed >= target:
            break

    if placed >= target:
        break

print("Furniture placement completed")
print("Requested occupants:", target)
print("Generated seats:", placed)
print("Unallocated demand:", max(0, target - placed))

# ==========================================
# ARCHITECTURAL LABELS
# ==========================================

def text_label(name, text, location, size):

    curve = bpy.data.curves.new(
        name,
        type="FONT"
    )

    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"

    obj = bpy.data.objects.new(
        name, curve
    )

    collection.objects.link(obj)

    obj.location = location

    curve.materials.append(
        materials["wall"]
    )

    return obj


text_label(
    "Department_Title",
    department.upper(),
    (15, -2.0, 0.1),
    0.65
)

text_label(
    "Service_Label",
    "SERVICE AREA",
    (15, service_depth / 2, 0.09),
    0.45
)

if corridor_width >= 2:

    text_label(
        "Circulation_Label",
        "CIRCULATION",
        (15, service_depth + 1, 0.09),
        0.35
    )

# ==========================================
# ARCHITECTURAL LIGHTING
# ==========================================

for i, (x, y) in enumerate([
    (7.5, 5.5),
    (22.5, 5.5),
    (7.5, 16.5),
    (22.5, 16.5)
]):

    light_data = bpy.data.lights.new(
        f"OPT_Light_{i}",
        type="AREA"
    )

    light_data.energy = 1800
    light_data.shape = "DISK"
    light_data.size = 8

    light = bpy.data.objects.new(
        f"OPT_Light_{i}",
        light_data
    )

    collection.objects.link(light)

    light.location = (x, y, 9)

# ==========================================
# ARCHITECTURAL CAMERA
# ==========================================

camera_data = bpy.data.cameras.new(
    "Optimized_Camera"
)

camera = bpy.data.objects.new(
    "Optimized_Camera",
    camera_data
)

collection.objects.link(camera)

camera.location = (43, -34, 38)

target_point = Vector((15, 11, 0))

direction = (
    target_point - camera.location
)

camera.rotation_euler = (
    direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()
)

camera_data.type = "ORTHO"
camera_data.ortho_scale = 45

scene.camera = camera

# ==========================================
# RENDER SETTINGS
# ==========================================

scene.render.engine = "CYCLES"

scene.cycles.samples = 32

scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100

if scene.world is None:

    scene.world = bpy.data.worlds.new(
        "Optimized_World"
    )

scene.world.use_nodes = True

background = scene.world.node_tree.nodes.get(
    "Background"
)

background.inputs["Color"].default_value = (
    0.12, 0.16, 0.22, 1
)

background.inputs["Strength"].default_value = 0.5

# ==========================================
# EXPORT OPTIMIZED 3D MODEL
# ==========================================

bpy.ops.object.select_all(
    action="DESELECT"
)

meshes = [
    obj for obj in collection.objects
    if obj.type == "MESH"
]

for obj in meshes:
    obj.select_set(True)

if meshes:
    bpy.context.view_layer.objects.active = meshes[0]

bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT),
    export_format="GLB",
    use_selection=True,
    export_animations=False,
    export_lights=False
)

# ==========================================
# FINAL REPORT
# ==========================================

print("=" * 60)
print("ARCHTWIN AI OPTIMIZED LAYOUT GENERATED")
print("=" * 60)

print("Department:", department)

print("Gross floor area:", WIDTH * DEPTH, "m2")

print("Future occupant demand:", target)

print("Furniture units:", furniture_count)

print("Generated seating capacity:", placed)

print("Unallocated demand:", max(0, target - placed))

print(
    "Circulation area:",
    result["circulation_area"],
    "m2"
)

print(
    "Flexible area:",
    result["flexible_area"],
    "m2"
)

print("Exported model:", OUTPUT)

print("Original building geometry preserved.")

print("ARCHTWIN AI V3.4 GENERATION SUCCESSFUL")
