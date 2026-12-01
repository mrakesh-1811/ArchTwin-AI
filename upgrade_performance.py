
from pathlib import Path

import ast
import shutil

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

STUDIO = ROOT / "design_studio.py"

ENGINE = ROOT / "performance_engine.py"

# ==========================================
# VERIFY FILES
# ==========================================

for path in [APP, STUDIO, ENGINE]:

    if not path.exists():

        raise FileNotFoundError(path.name)

    ast.parse(
        path.read_text(encoding="utf-8")
    )

app_code = APP.read_text(
    encoding="utf-8"
)

studio_code = STUDIO.read_text(
    encoding="utf-8"
)

# ==========================================
# ADD PERFORMANCE DASHBOARD
# ==========================================

page = "System Performance"

navigation = '"Building Overview",'

dispatch = 'elif page == "Floor Explorer":'

if page not in app_code:

    if navigation not in app_code:

        raise RuntimeError(
            "Navigation marker not found"
        )

    if dispatch not in app_code:

        raise RuntimeError(
            "Dispatch marker not found"
        )

    app_code = app_code.replace(

        navigation,

        navigation
        + '\n        "System Performance",',

        1

    )

    app_code = app_code.replace(

        dispatch,

        '''elif page == "System Performance":

    from performance_engine import performance_dashboard

    performance_dashboard()

''' + dispatch,

        1

    )

# ==========================================
# OPTIMIZE DESIGN STUDIO CACHE
# ==========================================

new_import = (
    "from performance_engine import "
    "cached_model, file_hash, load_json"
)

if new_import not in studio_code:

    marker = "from pathlib import Path"

    if marker not in studio_code:

        raise RuntimeError(
            "Studio import marker missing"
        )

    studio_code = studio_code.replace(

        marker,

        marker + "\n" + new_import,

        1

    )

studio_code = studio_code.replace(

    "data = encode_model(",

    "data = cached_model("

)

studio_code = studio_code.replace(

    "hashlib.sha256(\n"
    "            report_path.read_bytes()\n"
    "        ).hexdigest()",

    "file_hash(report_path)"

)

studio_code = studio_code.replace(

    "hashlib.sha256(\n"
    "            model_path.read_bytes()\n"
    "        ).hexdigest()",

    "file_hash(model_path)"

)

# ==========================================
# DEFAULT TO SINGLE MODEL
# ==========================================

studio_code = studio_code.replace(

    '"Compare All Three",\n'
    '            "Single Design",',

    '"Single Design",\n'
    '            "Compare All Three",'

)

# ==========================================
# VALIDATE BEFORE SAVING
# ==========================================

ast.parse(app_code)

ast.parse(studio_code)

backups = {

    APP:
        ROOT / "app_backup_before_v392.py",

    STUDIO:
        ROOT / "design_studio_backup_before_v392.py"

}

for source, backup in backups.items():

    if not backup.exists():

        shutil.copy2(source, backup)

APP.write_text(
    app_code,
    encoding="utf-8"
)

STUDIO.write_text(
    studio_code,
    encoding="utf-8"
)

print("=" * 55)

print("ARCHTWIN AI V3.9.2")

print("PERFORMANCE UPGRADE INSTALLED")

print("[OK] Python syntax validated")

print("[OK] Original source files backed up")

print("[OK] System diagnostics added")

print(
    "[OK] Bounded model cache connected:",
    "data = cached_model(" in studio_code
)

print(
    "[OK] Cached model hash connected:",
    "file_hash(model_path)" in studio_code
)

print(
    "[OK] Cached report hash connected:",
    "file_hash(report_path)" in studio_code
)

print("[OK] Existing GLB files unchanged")

print("=" * 55)
