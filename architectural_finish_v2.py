
import bpy
import math

# ARCHTWIN AI - ARCHITECTURAL FINISH V2

interiors = bpy.data.collections["ArchTwin_Interiors"]

# Remove only previously generated V3 finishes
for obj in list(interiors.objects):
    if obj.name.startswith("V3_"):
        bpy.data.objects.remove(obj, do_unlink=True)


def material(name, color, roughness=0.4, emission=0):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)

    bsdf = mat.node_tree.nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    bsdf.inputs["Emission Strength"].default_value = emission

    return mat


# Floor materials

marble = material("V3_Marble", (0.88, 0.86, 0.82), 0.18)
oak = material("V3_Oak", (0.55, 0.32, 0.16))
grey = material("V3_Office_Grey", (0.48, 0.52, 0.56))
dark = material("V3_Lab_Charcoal", (0.08, 0.10, 0.13))
walnut = material("V3_Walnut", (0.28, 0.13, 0.06))

white = material("V3_White", (0.9, 0.9, 0.9))
black = material("V3_Black", (0.025, 0.035, 0.045))

warm_led = material("V3_Warm_LED", (1, 0.8, 0.55), emission=3)
neutral_led = material("V3_Neutral_LED", (1, 1, 0.95), emission=3)
cool_led = material("V3_Cool_LED", (0.65, 0.85, 1), emission=3)
blue_led = material("V3_Blue_LED", (0.02, 0.4, 1), emission=4)

glass = material("V3_Interior_Glass", (0.45, 0.75, 0.85), 0.12)

bsdf = glass.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Alpha"].default_value = 0.18
glass.surface_render_method = "BLENDED"


# Floor configuration

config = {
    1: ("RECEPTION & ADMIN", marble, warm_led),
    2: ("CAFETERIA & LOUNGE", oak, warm_led),
    3: ("ENGINEERING WORKSPACE", grey, neutral_led),
    4: ("AI & ROBOTICS LAB", dark, cool_led),
    5: ("EXECUTIVE OFFICES", walnut, warm_led)
}

heights = {}

for f in range(1, 6):
    slab = bpy.data.objects[f"Slab_{f-1:02d}"]
    heights[f] = slab.location.z + slab.dimensions.z / 2


def register(obj, floor, name, mat=None):

    obj.name = f"V3_F{floor:02d}_{name}"

    if interiors not in obj.users_collection:
        interiors.objects.link(obj)

    for col in list(obj.users_collection):
        if col != interiors:
            col.objects.unlink(obj)

    if mat is not None:
        obj.data.materials.append(mat)

    return obj


def cube(f, name, x, y, z, sx, sy, sz, mat):

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(x, y, heights[f] + z)
    )

    obj = bpy.context.object
    obj.dimensions = (sx, sy, sz)

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    return register(obj, f, name, mat)


def light(f, x, y, color):

    data = bpy.data.lights.new(
        name=f"V3_F{f:02d}_Light",
        type="AREA"
    )

    data.energy = 350
    data.color = color
    data.shape = "DISK"
    data.size = 4

    obj = bpy.data.objects.new(data.name, data)
    interiors.objects.link(obj)

    obj.location = (x, y, heights[f] + 3.35)


def signage(f, label):

    bpy.ops.object.text_add(
        location=(-12.5, -9.5, heights[f] + 2.5)
    )

    obj = bpy.context.object

    obj.data.body = f"F{f:02d} | {label}"
    obj.data.size = 0.42
    obj.data.extrude = 0.015
    obj.rotation_euler = (math.pi / 2, 0, 0)

    register(obj, f, "Department_Sign", white)

    bpy.ops.object.convert(target="MESH")


# Apply architectural finishes

for f, (label, flooring, led) in config.items():

    # Thin decorative flooring
    cube(
        f, "Floor_Finish",
        0, 0, 0.012,
        28, 20, 0.024,
        flooring
    )

    # LED ceiling strips
    for x in [-9, -3, 3, 9]:

        for y in [-5, 5]:

            cube(
                f, "LED_Housing",
                x, y, 3.43,
                4, 0.25, 0.12,
                black
            )

            cube(
                f, "LED_Strip",
                x, y, 3.35,
                3.8, 0.18, 0.04,
                led
            )

    # Interior illumination
    color = (
        (0.75, 0.85, 1.0)
        if f == 4 else
        (1.0, 0.85, 0.7)
        if f in [1, 2, 5] else
        (1.0, 1.0, 1.0)
    )

    for x in [-8, 0, 8]:
        for y in [-5, 5]:
            light(f, x, y, color)

    # Department signboard
    cube(
        f, "Signboard",
        0, -9.65, 2.65,
        26, 0.12, 0.85,
        black
    )

    signage(f, label)


# Glass partition for AI server zone

cube(
    4, "Server_Glass",
    8.5, 6.5, 1.3,
    0.10, 3.0, 2.6,
    glass
)

# Executive cabin glass partitions

for x in [-5, 5]:

    cube(
        5, "Executive_Glass",
        x, 5, 1.3,
        0.10, 5.0, 2.6,
        glass
    )

# AI laboratory blue accent strips

for y in [-8, 8]:

    cube(
        4, "Blue_Accent",
        0, y, 3.2,
        24, 0.08, 0.08,
        blue_led
    )


bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.update()

print("ARCHTWIN AI - ARCHITECTURAL FINISH COMPLETE")
