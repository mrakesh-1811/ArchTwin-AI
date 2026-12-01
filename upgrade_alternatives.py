
from pathlib import Path
import ast
import shutil

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

MODULE = ROOT / "design_alternatives.py"

BACKUP = ROOT / "app_backup_before_v38.py"

ast.parse(
    MODULE.read_text(encoding="utf-8")
)

code = APP.read_text(encoding="utf-8")

page = "AI Design Alternatives"

navigation = '"Building Overview",'

dispatch = 'elif page == "Floor Explorer":'

if page not in code:

    if navigation not in code:

        raise RuntimeError(
            "Navigation marker not found."
        )

    if dispatch not in code:

        raise RuntimeError(
            "Page dispatch marker not found."
        )

    code = code.replace(
        navigation,
        navigation + '\n        "AI Design Alternatives",',
        1
    )

    code = code.replace(
        dispatch,
        '''elif page == "AI Design Alternatives":

    from design_alternatives import design_alternatives

    design_alternatives()

''' + dispatch,
        1
    )

    ast.parse(code)

    if not BACKUP.exists():

        shutil.copy2(APP, BACKUP)

    APP.write_text(
        code,
        encoding="utf-8"
    )

    print("ARCHTWIN AI V3.8 INSTALLATION SUCCESSFUL")

    print("[OK] Design alternatives installed")
    print("[OK] Existing app backed up")
    print("[OK] Python syntax validated")
    print("[OK] Blender models unchanged")

else:

    print("Design alternatives already installed.")
