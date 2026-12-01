
from pathlib import Path
import shutil
import ast

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

OPTIMIZER = ROOT / "floor_optimizer.py"

BACKUP = ROOT / "app_backup_before_optimizer.py"

if not OPTIMIZER.exists():
    raise FileNotFoundError(
        "floor_optimizer.py not found"
    )

code = APP.read_text(encoding="utf-8")

ast.parse(code)

ast.parse(
    OPTIMIZER.read_text(encoding="utf-8")
)

# Add navigation option

title = "Intelligent Floor Plan Optimization"

if f'"{title}",' not in code:

    marker = '"Building Overview",'

    if marker not in code:

        raise RuntimeError(
            "Navigation marker not found"
        )

    code = code.replace(
        marker,
        marker + f'\n        "{title}",',
        1
    )

# Add optimizer page

if f'elif page == "{title}":' not in code:

    marker = 'elif page == "Floor Explorer":'

    if marker not in code:

        raise RuntimeError(
            "Floor Explorer marker not found"
        )

    section = '''

elif page == "Intelligent Floor Plan Optimization":

    from floor_optimizer import floor_optimizer

    floor_optimizer()


'''

    code = code.replace(
        marker,
        section + marker,
        1
    )

# Update version

code = code.replace(
    "Version: 3.2",
    "Version: 3.3"
)

code = code.replace(
    "Version: 3.1",
    "Version: 3.3"
)

# Validate before modifying app

ast.parse(code)

if not BACKUP.exists():

    shutil.copy2(APP, BACKUP)

APP.write_text(
    code,
    encoding="utf-8"
)

print("=" * 55)
print("ARCHTWIN AI V3.3 UPGRADE SUCCESSFUL")
print("=" * 55)

print("[OK] Floor Plan Optimizer added")
print("[OK] Python syntax validated")
print("[OK] Existing dashboard backed up")
print("[OK] Existing ML models preserved")
print("[OK] Blender files unchanged")
print("Ready to launch.")
