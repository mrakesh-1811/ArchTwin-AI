
from pathlib import Path
from urllib.parse import quote
from html import escape

# ==========================================
# ARCHTWIN AI V4.0
# AUTOMATIC README GALLERY GENERATOR
# ==========================================

ROOT = Path(__file__).resolve().parent

README = ROOT / "README.md"

SCREENSHOTS = ROOT / "assets" / "screenshots"

SCREENSHOTS.mkdir(parents=True, exist_ok=True)

START = "<!-- ARCHTWIN_GALLERY_START -->"
END = "<!-- ARCHTWIN_GALLERY_END -->"


# ==========================================
# VALIDATE README
# ==========================================

if not README.is_file():

    raise SystemExit(
        "README.md is missing. Create your README first."
    )


# ==========================================
# AUTOMATIC SCREENSHOT DETECTION
# ==========================================

SUPPORTED_FORMATS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp"
}

images = sorted(
    [
        path
        for path in SCREENSHOTS.iterdir()
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_FORMATS
    ],
    key=lambda path: path.name.lower()
)

if not images:

    print("No screenshots found.")
    print("Existing README preserved.")

    raise SystemExit(0)


# ==========================================
# RECOGNIZED SCREENSHOT TITLES
# ==========================================

TITLES = {

    "building-overview": "Building Overview",

    "floor-explorer": "Interactive Floor Explorer",

    "design-studio": "Interactive 3D Design Studio",

    "design-alternatives": "AI Design Alternatives",

    "layout-comparison": "3D Layout Comparison",

    "department-intelligence": "Department Intelligence",

    "building-simulator": "24-Hour Building Simulation",

    "system-performance": "System Performance",

    "pdf-reports": "Architectural PDF Reports",

    "floor-optimization": "Intelligent Floor Optimization",

    "ai-assistant": "AI Architectural Assistant",

    "occupancy-heatmap": "3D Occupancy Heatmap",

    "occupancy-monitoring": "Occupancy Monitoring",

    "energy-optimization": "Energy Optimization",

    "hvac-monitoring": "HVAC Monitoring"

}


# ==========================================
# READ EXISTING README
# ==========================================

content = README.read_text(encoding="utf-8")


# ==========================================
# CREATE PROFESSIONAL GALLERY
# ==========================================

gallery = [

    START,

    "",

    "## Project Gallery",

    "",

    "ArchTwin AI V4.0 — Intelligent Architectural Digital Twin",

    "",

    "Explore the architectural models, machine learning "
    "dashboards, building simulations and design tools.",

    "",

    f"**Total project screenshots: {len(images)}**",

    ""

]


# ==========================================
# TWO-COLUMN SCREENSHOT GALLERY
# ==========================================

BATCH_SIZE = 6

for start in range(0, len(images), BATCH_SIZE):

    batch = images[start:start + BATCH_SIZE]

    first = start + 1

    last = min(
        start + BATCH_SIZE,
        len(images)
    )

    gallery.extend([

        "<details>",

        f"<summary><b>Project Views "
        f"{first:02d}–{last:02d}</b></summary>",

        "",

        '<table width="100%">'

    ])

    for index in range(0, len(batch), 2):

        gallery.append("<tr>")

        row = batch[index:index + 2]

        for offset, image in enumerate(row):

            number = start + index + offset + 1

            title = TITLES.get(

                image.stem.lower(),

                f"ArchTwin AI — View {number:02d}"

            )

            relative_path = image.relative_to(
                ROOT
            ).as_posix()

            image_url = quote(
                relative_path,
                safe="/"
            )

            safe_title = escape(title, quote=True)

            gallery.extend([

                '<td width="50%" align="center">',

                f'<img src="{image_url}" '
                f'width="100%" '
                f'alt="{safe_title}">',

                "<br>",

                f"<b>{safe_title}</b>",

                "</td>"

            ])

            print(
                f"[OK] View {number:02d}: "
                f"{image.name}"
            )

        if len(row) == 1:

            gallery.append("<td></td>")

        gallery.append("</tr>")

    gallery.extend([

        "</table>",

        "",

        "</details>",

        ""

    ])


# ==========================================
# GALLERY FOOTER
# ==========================================

gallery.extend([

    "",

    "> Educational research prototype using "
    "synthetic building data and conceptual "
    "architectural designs.",

    "",

    END

])

section = "\n".join(gallery)


# ==========================================
# UPDATE README WITHOUT DUPLICATES
# ==========================================

if START in content and END in content:

    if (
        content.count(START) != 1
        or content.count(END) != 1
        or content.index(START) > content.index(END)
    ):

        raise RuntimeError(
            "Invalid gallery markers. README preserved."
        )

    before, remainder = content.split(
        START,
        1
    )

    _, after = remainder.split(
        END,
        1
    )

    updated_content = (
        before
        + section
        + after
    )

elif START in content or END in content:

    raise RuntimeError(

        "Incomplete gallery markers. "
        "README preserved."

    )

else:

    updated_content = (

        content.rstrip()

        + "\n\n"

        + section

        + "\n"

    )


# ==========================================
# SAVE UPDATED README
# ==========================================

README.write_text(

    updated_content,

    encoding="utf-8"

)


# ==========================================
# SUCCESS SUMMARY
# ==========================================

print("\n" + "=" * 60)

print("ARCHTWIN AI V4.0")

print("PROFESSIONAL README GALLERY UPDATED")

print("=" * 60)

print(
    "Screenshots detected:",
    len(images)
)

print(
    "Screenshots integrated:",
    len(images)
)

print("[OK] Automatic screenshot detection")

print("[OK] Two-column gallery created")

print("[OK] Collapsible sections created")

print("[OK] Existing README content preserved")

print("[OK] Original screenshots preserved")

print("[OK] Duplicate galleries prevented")

print("=" * 60)

print("README UPDATE SUCCESSFUL")

print("=" * 60)
