
from pathlib import Path
import shutil
import ast

ROOT = Path(__file__).resolve().parent

FILE = ROOT / "generate_optimized_layout.py"

BACKUP = ROOT / "generate_optimized_layout_backup.py"

code = FILE.read_text(encoding="utf-8")

start = code.index(
    "target = int(result"
)

end = code.index(
    "# ARCHITECTURAL LABELS",
    start
)

replacement = '''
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
'''

updated = code[:start] + replacement + code[end:]

ast.parse(updated)

if not BACKUP.exists():
    shutil.copy2(FILE, BACKUP)

FILE.write_text(updated, encoding="utf-8")

print("=" * 50)
print("FURNITURE PLACEMENT UPGRADE SUCCESSFUL")
print("=" * 50)
print("Activity zones supported")
print("Flexible zones supported")
print("Original script backed up")
print("Python syntax validated")
