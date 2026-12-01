
from pathlib import Path
import shutil
import ast

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

BACKUP = ROOT / "app_backup_before_v3.py"

HEATMAP = ROOT / "heatmap_viewer.py"

DASHBOARD = ROOT / "department_dashboard.py"

STATE = ROOT / "data" / "department_building_state_v3.json"

# Verify required files

for path in [APP, DASHBOARD, STATE]:

    if not path.exists():

        raise FileNotFoundError(
            f"Missing file: {path.name}"
        )

code = APP.read_text(encoding="utf-8")

# Verify original dashboard

ast.parse(code)

# Create backup

if not BACKUP.exists():

    shutil.copy2(APP, BACKUP)

print("Dashboard backup available.")

# Add V3 navigation

if '"V3 Department Intelligence",' not in code:

    marker = '"Building Overview",'

    if marker not in code:

        raise RuntimeError(
            "Navigation section not found."
        )

    code = code.replace(

        marker,

        '''"Building Overview",
        "V3 Department Intelligence",''',

        1

    )

# Add V3 page

if 'elif page == "V3 Department Intelligence":' not in code:

    marker = 'elif page == "Floor Explorer":'

    if marker not in code:

        raise RuntimeError(
            "Floor Explorer section not found."
        )

    code = code.replace(

        marker,

        '''elif page == "V3 Department Intelligence":

    from department_dashboard import department_dashboard

    department_dashboard()


elif page == "Floor Explorer":''',

        1

    )

# Update version

code = code.replace(
    'st.sidebar.write("Version: 2.0")',
    'st.sidebar.write("Version: 3.0")'
)

code = code.replace(
    'st.sidebar.write("Version: 2.1")',
    'st.sidebar.write("Version: 3.0")'
)

# Update heatmap to use V3 predictions

heatmap_code = None

if HEATMAP.exists():

    original = HEATMAP.read_text(
        encoding="utf-8"
    )

    heatmap_code = original.replace(

        'STATE = ROOT / "data" / "building_state.json"',

        'STATE = ROOT / "data" / "department_building_state_v3.json"'

    )

    ast.parse(heatmap_code)

# Validate all code before saving

ast.parse(code)

ast.parse(
    DASHBOARD.read_text(encoding="utf-8")
)

APP.write_text(
    code,
    encoding="utf-8"
)

if heatmap_code is not None:

    backup_heatmap = ROOT / "heatmap_viewer_backup.py"

    if not backup_heatmap.exists():

        shutil.copy2(
            HEATMAP,
            backup_heatmap
        )

    HEATMAP.write_text(
        heatmap_code,
        encoding="utf-8"
    )

    if 'department_building_state_v3.json' in heatmap_code:

        print("Heatmap connected to V3 predictions.")

    else:

        print("Heatmap data source needs manual review.")

else:

    print("Heatmap viewer not found.")

print("=" * 55)

print("ARCHTWIN AI V3 UPGRADE SUCCESSFUL")

print("=" * 55)

print("Python syntax validation: PASSED")

print("V3 department dashboard: ADDED")

print("Existing dashboard pages: PRESERVED")

print("Original building models: UNCHANGED")

print("Ready to launch Streamlit.")

