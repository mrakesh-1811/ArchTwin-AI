
from pathlib import Path
import ast
import shutil

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

MODULE = ROOT / "design_studio.py"

BACKUP = ROOT / "app_backup_before_studio.py"

if not MODULE.exists():

    raise FileNotFoundError(
        "design_studio.py is missing"
    )

ast.parse(
    MODULE.read_text(encoding="utf-8")
)

code = APP.read_text(
    encoding="utf-8"
)

page = "3D Design Studio"

navigation = '"Building Overview",'

dispatch = 'elif page == "Floor Explorer":'

if page not in code:

    if navigation not in code:

        raise RuntimeError(
            "Navigation marker not found"
        )

    if dispatch not in code:

        raise RuntimeError(
            "Page dispatch marker not found"
        )

    code = code.replace(

        navigation,

        navigation
        + '\n        "3D Design Studio",',

        1

    )

    code = code.replace(

        dispatch,

        '''elif page == "3D Design Studio":

    from design_studio import design_studio

    design_studio()

''' + dispatch,

        1

    )

    ast.parse(code)

    if not BACKUP.exists():

        shutil.copy2(
            APP,
            BACKUP
        )

    APP.write_text(

        code,

        encoding="utf-8"

    )

    print("=" * 50)

    print("ARCHTWIN AI V3.8.2")

    print("INSTALLATION SUCCESSFUL")

    print("[OK] 3D Design Studio installed")

    print("[OK] Existing app backed up")

    print("[OK] Python syntax validated")

    print("[OK] Existing models unchanged")

    print("=" * 50)

else:

    print(
        "3D Design Studio already installed"
    )
