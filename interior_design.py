
import bpy

# ARCHTWIN AI
# Phase 1C - Optimized Office Interiors

FLOORS = 5
FLOOR_HEIGHT = 3.8

scene = bpy.context.scene

# Check that the building exists
if bpy.data.objects.get("Slab_00") is None:
    raise RuntimeError("Generate the building structure first.")

# Remove only previous interior objects
old = bpy.data.collections.get("ArchTwin_Interiors")

if old:
    for obj in list(old.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old)

# Create interior collection
interiors = bpy.data.collections.new(
    "ArchTwin_Interiors"
)
scene.collection.children.link(interiors)

# Material creation
def material(name, color, metallic=0, roughness=0.5):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    return mat

wood = material("Interior_Oak", (0.55, 0.34, 0.17))
steel = material("Furniture_Steel", (0.15, 0.18, 0.21), 0.7)
fabric = material("Chair_Fabric", (0.05, 0.07, 0.09))
screen = material("Computer_Display", (0.02, 0.06, 0.10))
carpet = material("Office_Carpet", (0.22, 0.25, 0.28))
white = material("Interior_Walls", (0.85, 0.85, 0.82))
cyan = material("IoT_Sensor", (0.02, 0.65, 0.85))

# Optimized geometry builder
class MeshBuilder:

    def __init__(self):
        self.vertices = []
        self.faces = []

    def box(self, location, dimensions):

        x, y, z = location
        a, b, c = [v / 2 for v in dimensions]

        offset = len(self.vertices)

        self.vertices.extend([
            (x-a, y-b, z-c),
            (x+a, y-b, z-c),
            (x+a, y+b, z-c),
            (x-a, y+b, z-c),
            (x-a, y-b, z+c),
            (x+a, y-b, z+c),
            (x+a, y+b, z+c),
            (x-a, y+b, z+c)
        ])

        faces = [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7)
        ]

        self.faces.extend([
            tuple(offset + i for i in face)
            for face in faces
        ])

    def build(self, name, mat, floor):

        mesh = bpy.data.meshes.new(name + "_Mesh")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()

        obj = bpy.data.objects.new(name, mesh)
        interiors.objects.link(obj)

        obj.data.materials.append(mat)
        obj["floor_id"] = floor

        return obj

# Generate each floor
for floor in range(1, FLOORS + 1):

    z = (floor - 1) * FLOOR_HEIGHT

    desks = MeshBuilder()
    frames = MeshBuilder()
    chairs = MeshBuilder()
    computers = MeshBuilder()
    flooring = MeshBuilder()
    walls = MeshBuilder()

    # Floor finish
    flooring.box(
        (0, 0, z + 0.025),
        (29.5, 21.5, 0.05)
    )

    # Office workstations
    for x in [-12, -9, -6, 6, 9, 12]:

        for y in [-7, -3, 1, 5]:

            # Desk surface
            desks.box(
                (x, y, z + 0.80),
                (1.6, 0.8, 0.07)
            )

            # Four desk legs
            for dx in [-0.68, 0.68]:
                for dy in [-0.30, 0.30]:

                    frames.box(
                        (x+dx, y+dy, z+0.41),
                        (0.06, 0.06, 0.72)
                    )

            # Computer monitor
            computers.box(
                (x, y+0.25, z+1.12),
                (0.60, 0.05, 0.36)
            )

            # Monitor stand
            frames.box(
                (x, y+0.25, z+0.91),
                (0.08, 0.08, 0.18)
            )

            # Keyboard
            computers.box(
                (x, y-0.10, z+0.85),
                (0.45, 0.16, 0.025)
            )

            # Chair seat
            cy = y - 0.95

            chairs.box(
                (x, cy, z+0.52),
                (0.48, 0.48, 0.12)
            )

            # Chair backrest
            chairs.box(
                (x, cy-0.21, z+0.85),
                (0.48, 0.09, 0.60)
            )

            # Chair support
            frames.box(
                (x, cy, z+0.28),
                (0.08, 0.08, 0.40)
            )

            # Chair base
            frames.box(
                (x, cy, z+0.09),
                (0.55, 0.08, 0.08)
            )

            frames.box(
                (x, cy, z+0.09),
                (0.08, 0.55, 0.08)
            )

    # Meeting table
    desks.box(
        (0, 7, z+0.82),
        (4.0, 1.6, 0.10)
    )

    for dx in [-1.6, 1.6]:
        for dy in [-0.55, 0.55]:

            frames.box(
                (dx, 7+dy, z+0.41),
                (0.1, 0.1, 0.72)
            )

    # Meeting room chairs
    for x in [-1.5, -0.5, 0.5, 1.5]:

        for side in [-1, 1]:

            y = 7 + side * 1.2

            chairs.box(
                (x, y, z+0.52),
                (0.48, 0.48, 0.12)
            )

            chairs.box(
                (x, y+side*0.21, z+0.85),
                (0.48, 0.09, 0.60)
            )

            frames.box(
                (x, y, z+0.28),
                (0.08, 0.08, 0.40)
            )

            frames.box(
                (x, y, z+0.09),
                (0.50, 0.08, 0.08)
            )

            frames.box(
                (x, y, z+0.09),
                (0.08, 0.50, 0.08)
            )

    # Central service core enclosure
    for x in [-2.3, 2.3]:

        walls.box(
            (x, 0, z+1.75),
            (0.18, 3.6, 3.5)
        )

    walls.box(
        (0, 1.8, z+1.75),
        (4.6, 0.18, 3.5)
    )

    # Build combined meshes
    prefix = f"F{floor:02d}"

    desks.build(prefix+"_Desks", wood, floor)
    frames.build(prefix+"_Frames", steel, floor)
    chairs.build(prefix+"_Chairs", fabric, floor)
    computers.build(prefix+"_Computers", screen, floor)
    flooring.build(prefix+"_Flooring", carpet, floor)
    walls.build(prefix+"_Service_Core", white, floor)

    # Separate IoT sensor objects
    for zone, x in enumerate([-10, 10], 1):

        sensor_mesh = MeshBuilder()

        sensor_mesh.box(
            (x, 0, z+3.35),
            (0.20, 0.20, 0.12)
        )

        sensor = sensor_mesh.build(
            f"SENSOR_F{floor:02d}_Z{zone:02d}",
            cyan,
            floor
        )

        sensor["sensor_id"] = (
            f"F{floor:02d}_Z{zone:02d}"
        )
        sensor["zone_id"] = zone
        sensor["temperature_c"] = 23.0
        sensor["occupancy_pct"] = 0.0
        sensor["data_source"] = "simulated"

# Keep viewport lightweight
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.shading.type = 'SOLID'
            area.spaces.active.shading.color_type = 'MATERIAL'

scene["workstation_count"] = 120
scene["sensor_count"] = 10

print("ArchTwin AI - Interiors completed")
print("Workstations: 120")
print("Interior mesh objects:", len(interiors.objects))
