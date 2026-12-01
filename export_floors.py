
import bpy
from pathlib import Path

ROOT = Path(bpy.data.filepath).parent
OUTPUT = ROOT / "floor_models"

OUTPUT.mkdir(exist_ok=True)

interiors = bpy.data.collections["ArchTwin_Interiors"]

original_selection = list(bpy.context.selected_objects)
original_active = bpy.context.view_layer.objects.active

try:
    for floor in range(1, 6):

        bpy.ops.object.select_all(action="DESELECT")

        prefixes = (
            f"V2_F{floor:02d}_",
            f"V3_F{floor:02d}_"
        )

        objects = [
            o for o in interiors.objects
            if o.name.startswith(prefixes)
            and o.type == "MESH"
        ]

        if not objects:
            raise RuntimeError(
                f"No interior objects for floor {floor}"
            )

        slab = bpy.data.objects.get(
            f"Slab_{floor-1:02d}"
        )

        if slab:
            objects.append(slab)

        visibility = [
            (o, o.hide_get(), o.hide_viewport)
            for o in objects
        ]

        try:
            for obj in objects:
                obj.hide_viewport = False
                obj.hide_set(False)
                obj.select_set(True)

            bpy.context.view_layer.update()

            filepath = OUTPUT / f"Floor_{floor:02d}.glb"

            bpy.ops.export_scene.gltf(
                filepath=str(filepath),
                export_format="GLB",
                use_selection=True,
                export_animations=False,
                export_lights=False
            )

            print(
                f"Floor {floor:02d}: "
                f"{len(objects)} objects exported"
            )

        finally:
            for obj, hidden, viewport in visibility:
                obj.select_set(False)
                obj.hide_set(hidden)
                obj.hide_viewport = viewport

finally:
    bpy.ops.object.select_all(action="DESELECT")

    for obj in original_selection:
        if obj.visible_get():
            obj.select_set(True)

    bpy.context.view_layer.objects.active = original_active

print("=" * 45)
print("ALL FIVE REDESIGNED FLOORS EXPORTED")
print("=" * 45)
