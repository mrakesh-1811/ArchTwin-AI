
import bpy
import math

# ==========================================
# ARCHTWIN AI - ARCHITECTURAL INTERIOR V2
# ==========================================

INTERIORS = bpy.data.collections["ArchTwin_Interiors"]

# Preserve old furniture in a separate collection
archive = bpy.data.collections.get("ArchTwin_Interior_Backup")

if archive is None:
    archive = bpy.data.collections.new("ArchTwin_Interior_Backup")
    bpy.context.scene.collection.children.link(archive)

archive.hide_viewport = True
archive.hide_render = True

for obj in list(INTERIORS.objects):
    if obj.name.startswith("V2_"):
        bpy.data.objects.remove(obj, do_unlink=True)
    elif not obj.name.startswith("SENSOR"):
        archive.objects.link(obj)
        INTERIORS.objects.unlink(obj)

# ==========================================
# MATERIALS
# ==========================================

def material(name, color, metallic=0):
    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = 0.4

    return mat


wood = material("V2_Walnut", (0.32, 0.16, 0.07))
white = material("V2_White", (0.85, 0.88, 0.92))
black = material("V2_Charcoal", (0.035, 0.045, 0.06))
blue = material("V2_Technology_Blue", (0.03, 0.35, 0.75))
green = material("V2_Plant_Green", (0.05, 0.45, 0.12))
metal = material("V2_Steel", (0.45, 0.48, 0.52), 0.7)
gold = material("V2_Gold", (0.75, 0.48, 0.12), 0.6)
fabric = material("V2_Fabric", (0.12, 0.25, 0.35))
marble = material("V2_Marble", (0.88, 0.86, 0.82))
screen = material("V2_Screen", (0.02, 0.12, 0.20))

# Actual floor surface heights
FLOORS = {}

for floor in range(1, 6):
    slab = bpy.data.objects[f"Slab_{floor-1:02d}"]
    FLOORS[floor] = slab.location.z + slab.dimensions.z / 2

# ==========================================
# GEOMETRY FUNCTIONS
# ==========================================

def register(obj, name, floor, mat):
    obj.name = f"V2_F{floor:02d}_{name}"

    for col in list(obj.users_collection):
        col.objects.unlink(obj)

    INTERIORS.objects.link(obj)
    obj.data.materials.append(mat)

    return obj


def cube(name, floor, x, y, z, sx, sy, sz, mat):
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(x, y, FLOORS[floor] + z)
    )

    obj = bpy.context.object
    obj.dimensions = (sx, sy, sz)

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    bevel = obj.modifiers.new("Soft Edges", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 2

    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")

    return register(obj, name, floor, mat)


def cylinder(name, floor, x, y, z, radius, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=radius,
        depth=depth,
        location=(x, y, FLOORS[floor] + z)
    )

    return register(bpy.context.object, name, floor, mat)


def chair(f, x, y, angle=0, mat=fabric):
    cube("Chair_Seat", f, x, y, 0.48,
         0.55, 0.55, 0.12, mat)

    back = cube(
        "Chair_Back", f,
        x + math.sin(angle) * 0.26,
        y - math.cos(angle) * 0.26,
        0.85, 0.55, 0.10, 0.65, mat
    )

    back.rotation_euler.z = angle

    cylinder("Chair_Base", f, x, y,
             0.22, 0.08, 0.40, metal)

    cylinder("Chair_Foot", f, x, y,
             0.06, 0.28, 0.08, black)


def desk(f, x, y, width=1.8, mat=wood, computer=True):
    cube("Desk_Top", f, x, y, 0.78,
         width, 0.85, 0.10, mat)

    for dx in [-width/2 + 0.10, width/2 - 0.10]:
        for dy in [-0.32, 0.32]:
            cube("Desk_Leg", f, x+dx, y+dy,
                 0.36, 0.08, 0.08, 0.72, metal)

    if computer:
        cube("Monitor", f, x, y+0.20, 1.15,
             0.65, 0.07, 0.40, screen)

        cube("Monitor_Stand", f, x, y+0.20,
             0.92, 0.08, 0.08, 0.22, black)

        cube("Keyboard", f, x, y-0.15,
             0.85, 0.45, 0.18, 0.03, black)

    chair(f, x, y-0.95)


def sofa(f, x, y, width=2.8, mat=fabric):
    cube("Sofa_Base", f, x, y, 0.25,
         width, 0.95, 0.40, mat)

    cube("Sofa_Cushion", f, x, y, 0.49,
         width-0.25, 0.75, 0.15, mat)

    cube("Sofa_Back", f, x, y+0.40, 0.85,
         width, 0.18, 0.85, mat)

    for dx in [-width/2+0.10, width/2-0.10]:
        cube("Sofa_Arm", f, x+dx, y, 0.60,
             0.20, 0.95, 0.40, mat)


def plant(f, x, y):
    cylinder("Plant_Pot", f, x, y,
             0.25, 0.30, 0.50, white)

    cylinder("Plant_Stem", f, x, y,
             0.75, 0.05, 0.75, wood)

    for i in range(5):
        angle = i * math.tau / 5

        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12,
            ring_count=8,
            radius=0.32,
            location=(
                x + math.cos(angle)*0.25,
                y + math.sin(angle)*0.25,
                FLOORS[f]+1.1
            )
        )

        obj = bpy.context.object
        obj.scale = (0.65, 0.65, 1.2)
        register(obj, "Plant_Leaves", f, green)


def partition(f, x, y, sx, sy):
    cube("Partition", f, x, y, 1.15,
         sx, sy, 2.30, white)


def table(f, x, y, radius=0.85):
    cylinder("Round_Table", f, x, y,
             0.78, radius, 0.10, wood)

    cylinder("Table_Stand", f, x, y,
             0.38, 0.12, 0.76, metal)

    for i in range(4):
        a = i * math.pi / 2

        chair(
            f,
            x + math.sin(a)*(radius+0.48),
            y - math.cos(a)*(radius+0.48),
            a
        )


# ==========================================
# FLOOR 01 - RECEPTION AND ADMINISTRATION
# ==========================================

f = 1

cube("Reception_Counter", f, 0, -5, 0.55,
     6, 1.2, 1.1, marble)

cube("Reception_Gold_Trim", f, 0, -5.62, 0.3,
     6, 0.05, 0.12, gold)

desk(f, -1.5, -3.5)
desk(f, 1.5, -3.5)

# Visitor lounges
for x in [-10, 10]:
    sofa(f, x, -5, 3.2)
    sofa(f, x, -1, 3.2)

    cube("Coffee_Table", f, x, -3, 0.40,
         1.8, 0.8, 0.12, marble)

# Administration area
for x in [-9, -3, 3, 9]:
    desk(f, x, 5, 2.2)
    partition(f, x, 7, 3.8, 0.12)

for x in [-12, 12]:
    plant(f, x, -8)
    plant(f, x, 8)

# ==========================================
# FLOOR 02 - CAFETERIA AND RECREATION
# ==========================================

f = 2

# Dining zone
for x in [-10, -5, 0]:
    for y in [-5, 0, 5]:
        table(f, x, y)

# Coffee bar
cube("Coffee_Bar", f, 8, 6, 0.60,
     7, 1.4, 1.2, wood)

cube("Coffee_Machine", f, 7, 6, 1.5,
     0.8, 0.7, 0.6, metal)

cube("Food_Display", f, 10, 6, 1.45,
     1.8, 0.7, 0.5, white)

# Relaxation zone
for y in [-6, -1]:
    sofa(f, 9, y, 3.5, green)

    cube("Lounge_Table", f, 9, y-1.4,
         0.4, 1.6, 0.7, 0.12, wood)

for x in [-12, 4, 12]:
    plant(f, x, -8)
    plant(f, x, 8)

# ==========================================
# FLOOR 03 - ENGINEERING WORKSPACE
# ==========================================

f = 3

# 24 engineering workstations
for x in [-10, -6, -2, 2, 6, 10]:
    for y in [-6, -2, 2, 6]:
        desk(f, x, y, 1.8, white)

# Collaboration area
cube("Collaboration_Table", f, 0, 8.5,
     0.78, 5, 1.2, 0.12, wood)

for x in [-2, 0, 2]:
    chair(f, x, 9.5, math.pi)

for x in [-12, 12]:
    plant(f, x, 8)

# ==========================================
# FLOOR 04 - AI AND ROBOTICS LAB
# ==========================================

f = 4

# AI research workstations
for x in [-10, -6, -2]:
    for y in [-5, 0, 5]:
        desk(f, x, y, 2.0, white)

# Server room
for y in [-6, -3, 0, 3]:
    cube("Server_Rack", f, 11, y, 1.1,
         1.0, 1.2, 2.2, black)

    for level in range(8):
        cube("Server_Unit", f, 10.48, y,
             0.30+level*0.22,
             0.06, 0.85, 0.14, blue)

partition(f, 8.5, -1.5, 0.12, 12)

# Robotics testing stations
for y in [-5, 0, 5]:
    cube("Robot_Test_Platform", f, 4, y,
         0.42, 3, 2.2, 0.84, metal)

    cylinder("Robot_Base", f, 4, y,
             0.98, 0.35, 0.28, black)

    arm = cube("Robot_Arm", f, 4, y,
               1.45, 0.25, 0.25, 0.95, blue)

    arm.rotation_euler.y = 0.4

    arm = cube("Robot_Forearm", f, 4.4, y,
               1.85, 0.85, 0.20, 0.20, blue)

    arm.rotation_euler.y = -0.3

# ==========================================
# FLOOR 05 - EXECUTIVE OFFICES
# ==========================================

f = 5

# Executive cabins
for x in [-9, 9]:
    desk(f, x, 5, 3.2, wood)

    sofa(f, x, 1, 2.6, black)

    partition(f, x, 8, 6, 0.15)

    plant(f, x+2.5, 7)

# Central boardroom
cube("Boardroom_Table", f, 0, -3, 0.78,
     8, 2.8, 0.15, wood)

for x in [-3, -1.5, 0, 1.5, 3]:
    chair(f, x, -5, 0, black)
    chair(f, x, -1, math.pi, black)

chair(f, -4.7, -3, math.pi/2, black)
chair(f, 4.7, -3, -math.pi/2, black)

# Executive presentation screen
cube("Presentation_Display", f, 0, -7.5,
     1.8, 4.5, 0.15, 2.1, screen)

# Private lounges
for x in [-10, 10]:
    sofa(f, x, -6, 3.0, black)

    cube("Executive_Coffee_Table", f, x, -7.5,
         0.4, 1.8, 0.8, 0.12, marble)

    plant(f, x, -9)

# ==========================================
# FINISH
# ==========================================

INTERIORS.hide_viewport = False
INTERIORS.hide_render = False

bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.update()

print("=" * 50)
print("ARCHTWIN AI - INTERIOR V2 COMPLETE")
print("F01: Reception and Administration")
print("F02: Cafeteria and Recreation")
print("F03: Engineering Workspace")
print("F04: AI and Robotics Laboratory")
print("F05: Executive Offices")
print("Original furniture preserved in backup collection.")
print("=" * 50)
