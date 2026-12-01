
from pathlib import Path
import shutil
import ast

# ==========================================
# ARCHTWIN AI - AUTOMATIC DASHBOARD UPGRADE
# ==========================================

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"
BACKUP = ROOT / "app_backup_before_heatmap.py"

if not APP.exists():
    raise FileNotFoundError("app.py not found!")

code = APP.read_text(encoding="utf-8")

# Create backup

if not BACKUP.exists():
    shutil.copy2(APP, BACKUP)

print("Original dashboard backup available.")

# ==========================================
# ADD HEATMAP NAVIGATION
# ==========================================

old_navigation = '"Floor Explorer",'

new_navigation = '''"Floor Explorer",
        "3D Occupancy Heatmap",'''

if '"3D Occupancy Heatmap",' not in code:

    if old_navigation not in code:
        raise RuntimeError("Navigation section not found.")

    code = code.replace(
        old_navigation,
        new_navigation,
        1
    )

    print("Heatmap navigation added.")

else:
    print("Heatmap navigation already exists.")

# ==========================================
# ADD HEATMAP PAGE
# ==========================================

old_section = 'elif page == "Occupancy Monitoring":'

new_section = '''elif page == "3D Occupancy Heatmap":

    from heatmap_viewer import heatmap_viewer

    heatmap_viewer()


elif page == "Occupancy Monitoring":'''

if 'elif page == "3D Occupancy Heatmap":' not in code:

    if old_section not in code:
        raise RuntimeError("Occupancy page not found.")

    code = code.replace(
        old_section,
        new_section,
        1
    )

    print("3D heatmap page integrated.")

else:
    print("Heatmap page already exists.")

# ==========================================
# UPDATE VERSION
# ==========================================

code = code.replace(
    'st.sidebar.write("Version: 2.0")',
    'st.sidebar.write("Version: 2.1")'
)

# ==========================================
# VALIDATE PYTHON CODE
# ==========================================

ast.parse(code)

# Save updated dashboard

APP.write_text(code, encoding="utf-8")

print("=" * 50)
print("ARCHTWIN AI V2.1 UPGRADE SUCCESSFUL")
print("=" * 50)

print("Python syntax validation: PASSED")
print("Existing dashboard pages: PRESERVED")
print("Heatmap navigation: ADDED")
print("Backup:", BACKUP.name)

required_files = [
    "ArchTwin_AI_V2.glb",
    "ArchTwin_Heatmap.glb",
    "floor_inspection.py",
    "heatmap_viewer.py",
    "data/building_state.json"
]

print("\nFILE VERIFICATION")

for name in required_files:

    path = ROOT / name

    if path.exists():
        print("[OK]", name)
    else:
        print("[MISSING]", name)

print("\nDashboard upgrade complete.")
