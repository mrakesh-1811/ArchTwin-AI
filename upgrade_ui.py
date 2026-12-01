
from pathlib import Path
import ast
import shutil
import re

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

MODULE = ROOT / "professional_ui.py"

BACKUP = ROOT / "app_backup_before_ui.py"

if not MODULE.exists():

    raise FileNotFoundError(
        "professional_ui.py not found"
    )

code = APP.read_text(encoding="utf-8")

tree = ast.parse(code)

ast.parse(
    MODULE.read_text(encoding="utf-8")
)

marker = "# ARCHTWIN PROFESSIONAL UI V3.6"

if marker not in code:

    config_node = None

    for node in tree.body:

        if isinstance(node, ast.Expr):

            call = node.value

            if isinstance(call, ast.Call):

                function = call.func

                if isinstance(function, ast.Attribute):

                    if function.attr == "set_page_config":

                        config_node = node

                        break

    if config_node is None:

        raise RuntimeError(
            "Streamlit page configuration not found."
        )

    lines = code.splitlines(keepends=True)

    position = config_node.end_lineno

    section = '''

# ARCHTWIN PROFESSIONAL UI V3.6

from professional_ui import (
    apply_professional_ui,
    professional_header,
    professional_footer
)

apply_professional_ui()

professional_header()

'''

    lines.insert(position, section)

    code = "".join(lines)

    # Reapply styling after existing dashboard CSS.
    # Add footer after all page content.

    code += '''

# ARCHTWIN PROFESSIONAL FOOTER

apply_professional_ui()

professional_footer()

'''

code = re.sub(

    r"Version: 3\\.[0-5]\\b".replace("\\\\", "\\"),

    "Version: 3.6",

    code

)

ast.parse(code)

if not BACKUP.exists():

    shutil.copy2(APP, BACKUP)

APP.write_text(

    code,

    encoding="utf-8"

)

print("=" * 55)

print("ARCHTWIN AI V3.6 UI UPGRADE SUCCESSFUL")

print("=" * 55)

print("[OK] Professional design installed")

print("[OK] Responsive styling added")

print("[OK] Brand header added")

print("[OK] Professional footer added")

print("[OK] Python syntax validated")

print("[OK] Original dashboard backed up")

print("[OK] ML and Blender files unchanged")
