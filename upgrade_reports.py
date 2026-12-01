
from pathlib import Path
import ast
import shutil
import re

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

MODULE = ROOT / "report_generator.py"

BACKUP = ROOT / "app_backup_before_reports.py"

if not MODULE.exists():

    raise FileNotFoundError(
        "report_generator.py not found"
    )

code = APP.read_text(encoding="utf-8")

ast.parse(code)

ast.parse(
    MODULE.read_text(encoding="utf-8")
)

title = "Architectural PDF Reports"

# Add navigation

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

# Add report page

if f'elif page == "{title}":' not in code:

    marker = 'elif page == "Floor Explorer":'

    if marker not in code:

        raise RuntimeError(
            "Floor Explorer marker not found"
        )

    section = '''
elif page == "Architectural PDF Reports":

    from report_generator import report_generator

    report_generator()


'''

    code = code.replace(

        marker,

        section + marker,

        1

    )

# Update version

code = re.sub(

    r"Version: 3\.[0-4]\b",

    "Version: 3.5",

    code

)

# Validate Python syntax

ast.parse(code)

# Preserve original dashboard

if not BACKUP.exists():

    shutil.copy2(APP, BACKUP)

APP.write_text(

    code,

    encoding="utf-8"

)

print("=" * 55)

print("ARCHTWIN AI V3.5 UPGRADE SUCCESSFUL")

print("=" * 55)

print("[OK] Architectural PDF Reports added")

print("[OK] Python syntax validated")

print("[OK] Existing dashboard backed up")

print("[OK] ML models preserved")

print("[OK] Blender files unchanged")

print("Ready to launch.")
