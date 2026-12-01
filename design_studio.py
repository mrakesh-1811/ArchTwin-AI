
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go

import json
import base64
import hashlib

from pathlib import Path
from performance_engine import cached_model, file_hash, load_json

# ==========================================
# ARCHTWIN AI V3.8.2
# INTERACTIVE ARCHITECTURAL DESIGN STUDIO
# ==========================================

ROOT = Path(__file__).resolve().parent

REPORTS = ROOT / "alternatives" / "reports"

MODELS = ROOT / "alternatives" / "models"

ORIGINALS = ROOT / "floor_models"

DEPARTMENTS = {
    "F01": "Reception & Administration",
    "F02": "Cafeteria & Recreation",
    "F03": "Engineering Workspace",
    "F04": "AI & Robotics Laboratory",
    "F05": "Executive Offices"
}

STRATEGIES = {
    "A": "Capacity First",
    "B": "Energy Conscious",
    "C": "Balanced Architecture"
}

COLORS = {
    "A": "#22D3EE",
    "B": "#22C55E",
    "C": "#A855F7"
}

# ==========================================
# MODEL CACHE
# ==========================================

@st.cache_data
def encode_model(path, modified):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


# ==========================================
# INTERACTIVE 3D VIEWER
# ==========================================

def model_viewer(path, height=400):

    if not path.exists():

        st.warning(
            f"Model missing: {path.name}"
        )

        return

    data = cached_model(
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
        background: #111C30;
        color: #E2E8F0;
        font-family: Arial, sans-serif;
    }

    model-viewer {
        width: 100%;
        height: VIEW_HEIGHTpx;
        background: #142034;
        border-radius: 12px;
    }

    .controls {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 6px;
        padding: 10px;
    }

    button {
        background: #164E63;
        color: white;
        border: 1px solid #28536A;
        border-radius: 6px;
        padding: 8px 10px;
        cursor: pointer;
        font-size: 12px;
    }

    button:hover {
        background: #0891B2;
    }

    .brightness {
        text-align: center;
        padding: 8px;
        font-size: 12px;
    }

    </style>

    <model-viewer
        id="model"
        camera-controls
        shadow-intensity="0.7"
        exposure="1"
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

        <input
            id="brightness"
            type="range"
            min="0.5"
            max="2"
            step="0.1"
            value="1"
            oninput="model.exposure=Number(this.value)">

    </div>

    <script>

    const model = document.getElementById("model");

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

        document.getElementById(
            "brightness"
        ).value = 1;

    }

    </script>
    """

    html = html.replace(
        "MODEL_DATA",
        data
    ).replace(
        "VIEW_HEIGHT",
        str(height)
    )

    components.html(
        html,
        height=height + 165,
        scrolling=False
    )

    st.caption(path.name)


# ==========================================
# LOAD AND VERIFY DESIGN
# ==========================================

def load_design(fid, strategy):

    name = f"{fid}_Design_{strategy}"

    report_path = REPORTS / f"{name}.json"

    model_path = MODELS / f"{name}.glb"

    meta_path = MODELS / f"{name}_metadata.json"

    for path in [
        report_path,
        model_path,
        meta_path
    ]:

        if not path.exists():

            return None, f"Missing: {path.name}"

    try:

        report = json.loads(
            report_path.read_text(
                encoding="utf-8"
            )
        )

        meta = json.loads(
            meta_path.read_text(
                encoding="utf-8"
            )
        )

        if (
            report["floor_id"] != fid
            or report["strategy_id"] != strategy
            or meta["floor_id"] != fid
            or meta["strategy_id"] != strategy
        ):

            return None, "Design identity mismatch"

        report_hash = file_hash(report_path)

        model_hash = file_hash(model_path)

        if (
            meta["report_sha256"] != report_hash
            or meta["glb_sha256"] != model_hash
        ):

            return None, "Report/model integrity mismatch"

        return {

            "report": report,

            "meta": meta,

            "model": model_path,

            "report_path": report_path

        }, None

    except Exception as error:

        return None, str(error)


# ==========================================
# INDIVIDUAL DESIGN CARD
# ==========================================

def display_design(key, design):

    report = design["report"]

    meta = design["meta"]

    st.subheader(f"Design {key}")

    st.markdown(
        f"**{STRATEGIES[key]}**"
    )

    model_viewer(
        design["model"],
        height=360
    )

    st.metric(
        "Planning Score",
        f"{report['planning_score']:.1f}/100"
    )

    st.metric(
        "Planned Seats",
        report["planned_seats"]
    )

    st.metric(
        "Generated Seats",
        meta["generated_seats"]
    )

    st.metric(
        "Common Demand Gap",
        max(
            0,
            report["common_demand"]
            - meta["generated_seats"]
        )
    )

    st.metric(
        "Flexible Area",
        f"{meta['actual_flexible_area']:.1f} m²"
    )

    st.download_button(

        "Download 3D Model",

        design["model"].read_bytes(),

        file_name=design["model"].name,

        mime="model/gltf-binary",

        key=f"download_model_{key}",

        width="stretch"

    )

    st.download_button(

        "Download Design Report",

        design["report_path"].read_bytes(),

        file_name=design["report_path"].name,

        mime="application/json",

        key=f"download_report_{key}",

        width="stretch"

    )


# ==========================================
# MAIN DESIGN STUDIO
# ==========================================

def design_studio():

    st.header(
        "Intelligent Architectural Design Studio"
    )

    st.caption(
        "ARCHTWIN AI V3.8.2 | "
        "Multi-Strategy 3D Architectural Intelligence"
    )

    fid = st.selectbox(

        "Select Department",

        list(DEPARTMENTS),

        format_func=lambda x:
            f"{x} — {DEPARTMENTS[x]}"

    )

    st.subheader(
        DEPARTMENTS[fid]
    )

    designs = {}

    for key in STRATEGIES:

        design, error = load_design(
            fid,
            key
        )

        if error:

            st.warning(
                f"Design {key}: {error}"
            )

        else:

            designs[key] = design

    if not designs:

        st.error(
            "No verified designs available."
        )

        return

    # ======================================
    # RECOMMENDATION ENGINE
    # ======================================

    feasible = {

        key: design

        for key, design in designs.items()

        if design["meta"]["generated_seats"]
        >= design["report"]["common_demand"]

    }

    pool = feasible if feasible else designs

    best = max(

        pool,

        key=lambda key:
            pool[key]["report"]["planning_score"]

    )

    winner = designs[best]

    a, b, c = st.columns(3)

    a.metric(
        "Verified Alternatives",
        f"{len(designs)}/3"
    )

    b.metric(
        "Gross Floor Area",
        "660 m²"
    )

    c.metric(
        "Common Planning Demand",
        winner["report"]["common_demand"]
    )

    if feasible:

        st.success(

            "Recommended verified design: "

            + STRATEGIES[best]

            + " — meets the common seating target."

        )

    else:

        st.warning(

            "No verified design meets the common "

            "seating target. Highest-scoring compromise: "

            + STRATEGIES[best]

        )

    st.caption(
        "Recommendation uses saved planning scores "
        "and actual generated seating counts."
    )

    if len(designs) < 3:

        st.warning(
            "Ranking is based only on available "
            "verified alternatives."
        )

    st.divider()

    # ======================================
    # VIEW MODES
    # ======================================

    mode = st.radio(

        "Studio View",

        [
            "Single Design",
            "Compare All Three",
            "Original vs Alternative"
        ],

        horizontal=True

    )

    if mode == "Compare All Three":

        stacked = st.checkbox(
            "Stack viewers vertically",
            value=False
        )

        if stacked:

            for key, design in designs.items():

                display_design(
                    key,
                    design
                )

                st.divider()

        else:

            columns = st.columns(
                len(designs)
            )

            for column, (key, design) in zip(
                columns,
                designs.items()
            ):

                with column:

                    display_design(
                        key,
                        design
                    )

    elif mode == "Single Design":

        selected = st.selectbox(

            "Select Strategy",

            list(designs),

            format_func=lambda x:
                STRATEGIES[x]

        )

        display_design(
            selected,
            designs[selected]
        )

    else:

        selected = st.selectbox(

            "Compare Strategy",

            list(designs),

            format_func=lambda x:
                STRATEGIES[x]

        )

        original = (

            ORIGINALS

            / f"Floor_{fid[1:]}.glb"

        )

        a, b = st.columns(2)

        with a:

            st.subheader(
                "Original Architecture"
            )

            model_viewer(original)

        with b:

            st.subheader(
                STRATEGIES[selected]
            )

            model_viewer(
                designs[selected]["model"]
            )

    # ======================================
    # ARCHITECTURAL ZONE LEGEND
    # ======================================

    st.divider()

    st.markdown(
        """
        🔵 **Activity Zone** — Furniture and workspaces

        🟢 **Circulation Zone** — Movement areas

        🟡 **Flexible Zone** — Future expansion

        ⚪ **Service Zone** — Support areas
        """
    )

    # ======================================
    # COMPARISON TABLE
    # ======================================

    st.subheader(
        "Architectural Performance Comparison"
    )

    rows = []

    for key, design in designs.items():

        r = design["report"]

        m = design["meta"]

        rows.append({

            "Design": key,

            "Strategy": STRATEGIES[key],

            "Planning Score":
                r["planning_score"],

            "Planned Seats":
                r["planned_seats"],

            "Generated Seats":
                m["generated_seats"],

            "Demand Gap":
                max(
                    0,
                    r["common_demand"]
                    - m["generated_seats"]
                ),

            "Activity m²":
                round(
                    m["actual_activity_area"],
                    2
                ),

            "Flexible m²":
                round(
                    m["actual_flexible_area"],
                    2
                ),

            "Circulation m²":
                r["optimization"]["circulation_area"],

            "Service m²":
                r["optimization"]["service_area"]

        })

    df = pd.DataFrame(rows)

    st.dataframe(

        df,

        width="stretch",

        hide_index=True

    )

    # ======================================
    # PLANNED VS GENERATED SEATS
    # ======================================

    st.subheader(
        "Seating Capacity Verification"
    )

    fig = go.Figure()

    fig.add_bar(

        name="Planned Seats",

        x=df["Strategy"],

        y=df["Planned Seats"],

        marker_color="#22D3EE"

    )

    fig.add_bar(

        name="Generated Seats",

        x=df["Strategy"],

        y=df["Generated Seats"],

        marker_color="#22C55E"

    )

    fig.update_layout(

        template="plotly_dark",

        barmode="group",

        height=380,

        yaxis_title="Seats"

    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ======================================
    # SPACE ALLOCATION ANALYTICS
    # ======================================

    st.subheader(
        "Architectural Space Allocation"
    )

    fig2 = go.Figure()

    zones = {

        "Activity m²": "#38BDF8",

        "Flexible m²": "#EAB308",

        "Circulation m²": "#22C55E",

        "Service m²": "#94A3B8"

    }

    for zone, color in zones.items():

        fig2.add_bar(

            name=zone,

            x=df["Strategy"],

            y=df[zone],

            marker_color=color

        )

    fig2.update_layout(

        template="plotly_dark",

        barmode="stack",

        height=420,

        yaxis_title="Area (m²)"

    )

    st.plotly_chart(

        fig2,

        width="stretch"

    )

    # ======================================
    # STRATEGY SCORING
    # ======================================

    st.subheader(
        "Design Strategy Scores"
    )

    fig3 = go.Figure()

    fig3.add_bar(

        x=df["Strategy"],

        y=df["Planning Score"],

        marker_color=[
            COLORS[key]
            for key in df["Design"]
        ],

        text=df["Planning Score"],

        textposition="outside"

    )

    fig3.update_layout(

        template="plotly_dark",

        height=380,

        yaxis=dict(
            range=[0, 110],
            title="Planning Score"
        )

    )

    st.plotly_chart(
        fig3,
        width="stretch"
    )

    # ======================================
    # DESIGN RECOMMENDATIONS
    # ======================================

    st.subheader(
        "Recommended Design Insights"
    )

    for advice in winner["report"].get(
        "recommendations",
        []
    ):

        st.info(advice)

    # ======================================
    # EXPORT COMPARISON
    # ======================================

    st.download_button(

        "Download Architectural Comparison CSV",

        df.to_csv(index=False),

        file_name=f"{fid}_Design_Comparison.csv",

        mime="text/csv",

        width="stretch"

    )

    st.caption(
        "Synthetic-data research prototype. "
        "Planning scores are heuristic estimates. "
        "Generated seating does not establish "
        "building-code compliance, accessibility, "
        "comfort or measured energy savings."
    )
