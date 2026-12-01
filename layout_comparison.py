
import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
import json
import base64
import hashlib
import re

ROOT = Path(__file__).resolve().parent

DEPARTMENTS = {
    "F01": "Reception & Administration",
    "F02": "Cafeteria & Recreation",
    "F03": "Engineering Workspace",
    "F04": "AI & Robotics Laboratory",
    "F05": "Executive Offices"
}


# ==========================================
# ORIGINAL MODEL DETECTION
# ==========================================

def find_original_models(fid):

    folder = ROOT / "floor_models"

    if not folder.exists():
        return []

    number = int(fid[1:])

    pattern = re.compile(
        rf"(?<![a-z0-9])(?:floor|f)[ _-]*0?{number}(?!\d)",
        re.IGNORECASE
    )

    matches = []

    for path in folder.rglob("*"):

        if not path.is_file():
            continue

        if path.suffix.lower() != ".glb":
            continue

        if "optimized" in path.stem.lower():
            continue

        if (
            pattern.search(path.stem)
            or path.stem.startswith(fid)
            or path.stem in [str(number), f"{number:02d}"]
        ):
            matches.append(path)

    return sorted(matches)


# ==========================================
# MODEL CACHE
# ==========================================

@st.cache_data
def encoded(path, mtime):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode()


# ==========================================
# PROFESSIONAL 3D VIEWER
# ==========================================

def viewer(path):

    if not path.exists():

        st.warning(
            "Missing model: " + path.name
        )

        return

    data = encoded(
        str(path),
        path.stat().st_mtime_ns
    )

    html = """
    <script type="module"
    src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
    </script>

    <style>

    body {
        margin: 0;
        background: #111F32;
        font-family: Arial, sans-serif;
        color: #E2E8F0;
    }

    model-viewer {
        width: 100%;
        height: 480px;
        background: #142034;
        border-radius: 12px;
    }

    .controls {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 8px;
        padding: 12px;
    }

    button {
        background: #164E63;
        color: white;
        border: 1px solid #28536A;
        border-radius: 6px;
        padding: 9px 13px;
        cursor: pointer;
    }

    button:hover {
        background: #0891B2;
    }

    .brightness {
        text-align: center;
        padding: 10px;
        font-size: 13px;
    }

    </style>

    <model-viewer
        id="building"
        camera-controls
        shadow-intensity="0.7"
        exposure="1.0"
        camera-orbit="45deg 60deg auto"
        src="data:model/gltf-binary;base64,MODEL_DATA">
    </model-viewer>

    <div class="controls">

        <button onclick="view('45deg 60deg auto')">
            Isometric
        </button>

        <button onclick="view('0deg 0deg auto')">
            Top
        </button>

        <button onclick="view('0deg 90deg auto')">
            Front
        </button>

        <button onclick="view('90deg 90deg auto')">
            Side
        </button>

        <button onclick="rotate()">
            Rotate / Stop
        </button>

        <button onclick="resetView()">
            Reset
        </button>

    </div>

    <div class="brightness">

        Brightness

        <input type="range"
            min="0.5"
            max="2"
            step="0.1"
            value="1"
            oninput="document.getElementById('building').exposure=Number(this.value)">

    </div>

    <script>

    const model = document.getElementById("building");

    function view(orbit) {
        model.cameraOrbit = orbit;
    }

    function rotate() {
        model.autoRotate = !model.autoRotate;
    }

    function resetView() {
        model.autoRotate = false;
        model.cameraOrbit = "45deg 60deg auto";
        model.cameraTarget = "auto auto auto";
        model.fieldOfView = "auto";
        model.exposure = 1;
        document.querySelector('input[type="range"]').value = 1;
    }

    </script>
    """

    html = html.replace("MODEL_DATA", data)

    components.html(
        html,
        height=650,
        scrolling=False
    )

    st.caption(path.name)


# ==========================================
# COMPARISON DASHBOARD
# ==========================================

def layout_comparison():

    st.header("Architectural 3D Layout Comparison")

    st.caption(
        "ArchTwin AI V3.7 | "
        "Original Architecture vs Optimized Design"
    )

    fid = st.selectbox(
        "Select Department",
        list(DEPARTMENTS.keys()),
        format_func=lambda x:
            f"{x} — {DEPARTMENTS[x]}"
    )

    report = (
        ROOT / "optimization"
        / f"{fid}_Optimization.json"
    )

    model = ROOT / f"{fid}_Optimized.glb"

    meta = ROOT / f"{fid}_Optimized_metadata.json"

    st.subheader(DEPARTMENTS[fid])

    a, b = st.columns(2)

    # ======================================
    # ORIGINAL MODEL
    # ======================================

    with a:

        st.subheader("Original Architecture")

        candidates = list((ROOT / "floor_models").glob(f"Floor_{fid[1:]}.glb"))

        if candidates:

            selected = st.selectbox(
                "Original model",
                candidates,
                format_func=lambda p: p.name,
                key=f"original_{fid}"
            )

            viewer(selected)

        else:

            st.warning(
                "Original floor model not automatically found."
            )

            folder = ROOT / "floor_models"

            available = sorted(
                p for p in folder.rglob("*")
                if p.is_file()
                and p.suffix.lower() == ".glb"
                and "optimized" not in p.stem.lower()
            ) if folder.exists() else []

            if available:

                selected = st.selectbox(
                    "Manually select the matching floor",
                    [None] + available,
                    format_func=lambda p:
                        p.name if p else "Select original model",
                    key=f"manual_{fid}"
                )

                if selected is not None:

                    st.caption(
                        "Verify that this model belongs "
                        "to the selected department."
                    )

                    viewer(selected)

            else:

                st.error(
                    "No GLB files found inside floor_models."
                )

                st.code(str(folder))


    # ======================================
    # OPTIMIZED MODEL
    # ======================================

    with b:

        st.subheader("Optimized Architecture")

        viewer(model)


    st.divider()

    # ======================================
    # ZONE LEGEND
    # ======================================

    st.subheader("Architectural Zone Legend")

    st.markdown("""
    🔵 **Blue:** Activity / Furniture Zone

    🟢 **Green:** Circulation Zone

    🟡 **Yellow:** Flexible / Future Expansion

    ⚪ **Gray:** Service and Support Area
    """)

    # ======================================
    # VALIDATE GENERATED DATA
    # ======================================

    if not all(
        p.exists()
        for p in [report, meta, model]
    ):

        st.warning(
            "Optimization report, model or metadata missing."
        )

        return

    m = json.loads(
        meta.read_text(encoding="utf-8")
    )

    report_hash = hashlib.sha256(
        report.read_bytes()
    ).hexdigest()

    model_hash = hashlib.sha256(
        model.read_bytes()
    ).hexdigest()

    if (
        m["report_sha256"] != report_hash
        or m["glb_sha256"] != model_hash
    ):

        st.warning(
            "Report or model changed. "
            "Regenerate before comparing metrics."
        )

        return

    r = json.loads(
        report.read_text(encoding="utf-8")
    )

    st.subheader("Architectural Intelligence")

    a, b, c, d = st.columns(4)

    a.metric(
        "Gross Floor Area",
        "660 m²"
    )

    b.metric(
        "Future Demand",
        m["future_demand"]
    )

    c.metric(
        "Generated Seats",
        m["generated_seats"]
    )

    d.metric(
        "Unallocated Demand",
        max(
            0,
            m["future_demand"]
            - m["generated_seats"]
        )
    )

    # ======================================
    # SPACE ALLOCATION
    # ======================================

    st.subheader("Generated Space Allocation")

    allocation = {

        "Activity":
            m["actual_activity_area"],

        "Flexible":
            m["actual_flexible_area"],

        "Circulation":
            r["optimization"]["circulation_area"],

        "Service":
            r["optimization"]["service_area"]

    }

    st.table({

        "Architectural Zone":
            list(allocation.keys()),

        "Area (m²)":
            [round(v, 2) for v in allocation.values()],

        "Percentage":
            [
                f"{v / 660 * 100:.1f}%"
                for v in allocation.values()
            ]

    })

    st.bar_chart(allocation_to_table(allocation))

    st.subheader("Design Recommendations")

    for advice in r.get("recommendations", []):

        st.info(advice)

    st.success(
        "Optimization report and generated model verified."
    )

    st.caption(
        "Synthetic-data research prototype. "
        "Conceptual architectural zoning, "
        "not a building-code compliance assessment."
    )


def allocation_to_table(allocation):

    import pandas as pd

    return pd.DataFrame({

        "Zone": list(allocation.keys()),

        "Area (m²)": list(allocation.values())

    }).set_index("Zone")
