
import ast
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

ENGINE = ROOT / "navigation_engine.py"

BACKUP = ROOT / "app_backup_before_navigation.py"


print("=" * 60)

print("ARCHTWIN AI V4.0")

print("PROFESSIONAL NAVIGATION INSTALLER")

print("=" * 60)


if not APP.is_file():

    raise FileNotFoundError(APP)


if not ENGINE.is_file():

    raise FileNotFoundError(ENGINE)


ast.parse(
    ENGINE.read_text(encoding="utf-8")
)


source = APP.read_text(
    encoding="utf-8"
)


tree = ast.parse(source)


if any(

    isinstance(node, ast.ImportFrom)

    and node.module == "navigation_engine"

    for node in ast.walk(tree)

):

    print(
        "[SKIP] Navigation engine already imported."
    )

    raise SystemExit(0)


candidates = []


for node in ast.walk(tree):

    if not isinstance(node, ast.Assign):

        continue

    if not any(

        isinstance(target, ast.Name)

        and target.id == "page"

        for target in node.targets

    ):

        continue

    call = node.value

    if not isinstance(call, ast.Call):

        continue

    function = call.func

    if not isinstance(function, ast.Attribute):

        continue

    if function.attr != "radio":

        continue

    candidates.append(node)


if len(candidates) != 1:

    raise RuntimeError(

        "Could not uniquely identify the existing "
        "page navigation. app.py was not modified."

    )


navigation = candidates[0]

call = navigation.value


options = next(

    (

        keyword.value

        for keyword in call.keywords

        if keyword.arg == "options"

    ),

    None

)


if options is None:

    if len(call.args) >= 2:

        options = call.args[1]


if options is None:

    raise RuntimeError(

        "Navigation options could not be located. "
        "app.py was not modified."

    )


options_code = ast.get_source_segment(

    source,

    options

)


if not options_code:

    raise RuntimeError(

        "Unable to preserve navigation options."

    )


index_node = next(

    (

        keyword.value

        for keyword in call.keywords

        if keyword.arg == "index"

    ),

    None

)


if index_node is not None:

    index_code = ast.get_source_segment(

        source,

        index_node

    )

elif len(call.args) >= 3:

    index_code = ast.get_source_segment(

        source,

        call.args[2]

    )

else:

    index_code = "0"


lines = source.splitlines(
    keepends=True
)


start = navigation.lineno - 1

end = navigation.end_lineno


indent = " " * navigation.col_offset


replacement = (

    f"{indent}from navigation_engine "

    f"import professional_navigation\n"

    f"{indent}page = professional_navigation(\n"

    f"{indent}    available_pages={options_code},\n"

    f"{indent}    default_index={index_code}\n"

    f"{indent})\n"

)


updated = (

    "".join(lines[:start])

    + replacement

    + "".join(lines[end:])

)


ast.parse(updated)


if not BACKUP.exists():

    shutil.copy2(
        APP,
        BACKUP
    )


APP.write_text(

    updated,

    encoding="utf-8"

)


print("[OK] Original navigation options preserved")

print("[OK] Existing dashboard code preserved")

print("[OK] Python syntax validated")

print("[OK] Backup created or preserved")

print("[OK] Professional navigation installed")

print("=" * 60)

print("NAVIGATION UPGRADE COMPLETE")

print("=" * 60)
