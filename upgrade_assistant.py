
from pathlib import Path
import shutil
import ast

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

ASSISTANT = ROOT / "architectural_assistant.py"

BACKUP = ROOT / "app_backup_before_assistant.py"

if not ASSISTANT.exists():

    raise FileNotFoundError(
        "architectural_assistant.py not found"
    )

code = APP.read_text(encoding="utf-8")

ast.parse(code)

ast.parse(
    ASSISTANT.read_text(encoding="utf-8")
)

# ==========================================
# ADD SIDEBAR NAVIGATION
# ==========================================

if '"AI Architectural Assistant",' not in code:

    marker = '"Building Overview",'

    if marker not in code:

        raise RuntimeError(
            "Navigation marker not found"
        )

    code = code.replace(

        marker,

        '''"Building Overview",
        "AI Architectural Assistant",''',

        1
    )

# ==========================================
# ADD ASSISTANT PAGE
# ==========================================

if 'elif page == "AI Architectural Assistant":' not in code:

    marker = 'elif page == "Floor Explorer":'

    if marker not in code:

        raise RuntimeError(
            "Floor Explorer marker not found"
        )

    code = code.replace(

        marker,

        '''elif page == "AI Architectural Assistant":

    from architectural_assistant import architectural_assistant

    architectural_assistant()


elif page == "Floor Explorer":''',

        1
    )

# ==========================================
# UPDATE VERSION
# ==========================================

code = code.replace(
    "Version: 3.1",
    "Version: 3.2"
)

# Validate updated dashboard

ast.parse(code)

# Backup original dashboard

if not BACKUP.exists():

    shutil.copy2(APP, BACKUP)

# Save upgraded dashboard

APP.write_text(
    code,
    encoding="utf-8"
)

print("=" * 55)

print("ARCHTWIN AI V3.2 UPGRADE SUCCESSFUL")

print("=" * 55)

print("[OK] AI Architectural Assistant added")

print("[OK] Existing dashboard preserved")

print("[OK] Python syntax validated")

print("[OK] Original ML models unchanged")

print("[OK] Backup created")

print("Ready to launch.")

