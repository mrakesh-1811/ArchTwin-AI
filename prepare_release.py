
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

print("=" * 55)
print("ARCHTWIN AI V4.0")
print("GITHUB RELEASE PREPARATION")
print("=" * 55)

# ==========================================
# CREATE DOCUMENTATION FOLDERS
# ==========================================

folders = [
    "docs",
    "assets",
    "assets/screenshots",
    "assets/diagrams"
]

for folder in folders:

    path = ROOT / folder

    path.mkdir(
        parents=True,
        exist_ok=True
    )

    print("[OK] Folder:", folder)


# ==========================================
# CREATE GITIGNORE
# ==========================================

gitignore = """
# Virtual environments
.venv/
venv/
env/

# Python cache
__pycache__/
*.pyc
*.pyo

# Secrets
.env
.env.*
!.env.example
.streamlit/secrets.toml
*.pem
*.key

# IDE
.vscode/
.idea/

# Operating system
.DS_Store
Thumbs.db
desktop.ini

# Blender backups
*.blend1
*.blend2
*.blend@

# Python development backups
*backup*.py
heatmap_before_v3.py
*.backup.toml

# Temporary files
*.log
*.tmp
*.temp

# Archives
*.zip
*.rar
*.7z

# Testing cache
.pytest_cache/
.coverage
htmlcov/

# Local dependencies
requirements-local.txt

# Build artifacts
build/
dist/
*.egg-info/
"""

path = ROOT / ".gitignore"

if not path.exists():

    path.write_text(
        gitignore.strip() + "\n",
        encoding="utf-8"
    )

    print("[OK] .gitignore created")

else:

    print("[SKIP] Existing .gitignore preserved")


# ==========================================
# CAPTURE INSTALLED DEPENDENCIES
# ==========================================

installed = subprocess.check_output(
    [sys.executable, "-m", "pip", "freeze"],
    text=True
)

(ROOT / "requirements-local.txt").write_text(
    installed,
    encoding="utf-8"
)

print("[OK] Local dependencies recorded")


# ==========================================
# CREATE DEPLOYMENT REQUIREMENTS
# ==========================================

packages = [
    "streamlit",
    "pandas",
    "numpy",
    "scikit-learn",
    "joblib",
    "plotly",
    "matplotlib",
    "scipy",
    "psutil",
    "reportlab"
]

versions = {}

for line in installed.splitlines():

    if "==" in line:

        name, version = line.split("==", 1)

        versions[name.lower()] = version

requirements = []

for package in packages:

    version = versions.get(package.lower())

    if version:

        requirements.append(
            f"{package}=={version}"
        )

    else:

        requirements.append(package)

        print(
            "[WARNING] Installed version not found:",
            package
        )

path = ROOT / "requirements.txt"

if not path.exists():

    path.write_text(
        "\n".join(requirements) + "\n",
        encoding="utf-8"
    )

    print("[OK] requirements.txt created")

else:

    print("[SKIP] Existing requirements preserved")


# ==========================================
# VERIFY ARCHITECTURAL ASSETS
# ==========================================

alternatives = list(
    (ROOT / "alternatives" / "models").glob("*.glb")
)

metadata = list(
    (ROOT / "alternatives" / "models").glob(
        "*_metadata.json"
    )
)

originals = list(
    (ROOT / "floor_models").glob("*.glb")
)

print("\nARCHITECTURAL ASSETS")

print("Original floor models:", len(originals))
print("Alternative models:", len(alternatives))
print("Alternative metadata:", len(metadata))


# ==========================================
# CHECK LARGE FILES
# ==========================================

print("\nLARGE FILE ANALYSIS")

excluded = {
    ".venv",
    "venv",
    ".git",
    "__pycache__"
}

large_files = []

for path in ROOT.rglob("*"):

    relative = path.relative_to(ROOT)

    if any(
        part in excluded
        for part in relative.parts
    ):
        continue

    if not path.is_file():
        continue

    size = path.stat().st_size / 1024**2

    if size >= 50:

        large_files.append(
            (str(relative), size)
        )

for name, size in sorted(
    large_files,
    key=lambda item: item[1],
    reverse=True
):

    status = (
        "GITHUB LIMIT"
        if size > 100
        else "LARGE FILE"
    )

    print(
        f"[{status}] {name}: {size:.2f} MiB"
    )

if not large_files:

    print("No files of 50 MiB or larger found.")


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 55)

print("RELEASE PREPARATION COMPLETE")

print("[OK] Existing Python files preserved")
print("[OK] Existing Blender files preserved")
print("[OK] Documentation folders prepared")
print("[OK] Dependency information recorded")

print("Review large files and test results before upload.")

print("=" * 55)
