import bpy
from pathlib import Path

ROOT = Path(bpy.data.filepath).parent
OUTPUT = ROOT / "ArchTwin_AI_V2.glb"

if Path(bpy.data.filepath).name != "ArchTwin_AI_V2.blend":
    raise RuntimeError("Open ArchTwin_AI_V2.blend first!")

collections = [
    "Collection",
    "ArchTwin_Interiors",
    "ArchTwin_Finish",
    "ArchTwin_HVAC",
    "Glass_Facade"
]

objects = {}

for name in collections:
    col = bpy.data.collections.get(name)

    if col:
        for obj in col.all_objects:
            if obj.type == "MESH":
                objects[obj.name] = obj

original_selection = list(bpy.context.selected_objects)
original_active = bpy.context.view_layer.objects.active

collection_states = []
object_states = []

try:
    for name in collections:
        col = bpy.data.collections.get(name)

        if col:
            collection_states.append(
                (col, col.hide_viewport)
            )
            col.hide_viewport = False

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

    if not bpy.context.selected_objects:
        raise RuntimeError("No objects selected for export")

    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT),
        export_format="GLB",
        use_selection=True,
        export_animations=False,
        export_lights=False
    )

    print("BUILDING EXPORT COMPLETE")
    print("Saved to:", OUTPUT)
    print("Size:", round(OUTPUT.stat().st_size / 1024**2, 2), "MB")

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