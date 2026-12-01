
import streamlit as st
import streamlit.components.v1 as components
import base64
import json
import math
from pathlib import Path

# ==========================================
# ARCHTWIN AI - INTELLIGENT FLOOR EXPLORER
# ==========================================

ROOT = Path(__file__).resolve().parent
FLOOR_DIR = ROOT / "floor_models"
DATA_FILE = ROOT / "data" / "building_state.json"

# ==========================================
# DEPARTMENT CONFIGURATION
# ==========================================

FLOORS = {
    1: {
        "name": "Reception & Administration",
        "icon": "🏢",
        "color": "#38bdf8",
        "area": 660,
        "flooring": "White Marble",
        "lighting": "Warm White LED",
        "facilities": {
            "Office Desks": 6,
            "Visitor Sofas": 4,
            "Reception Counter": 1
        },
        "purpose": "Visitor management and administration",
        "ai": "Visitor Flow Optimization"
    },

    2: {
        "name": "Cafeteria & Recreation",
        "icon": "☕",
        "color": "#22c55e",
        "area": 660,
        "flooring": "Natural Oak",
        "lighting": "Warm Ambient LED",
        "facilities": {
            "Dining Seats": 36,
            "Dining Tables": 9,
            "Coffee Bar": 1
        },
        "purpose": "Dining and employee recreation",
        "ai": "Crowd & Ventilation Management"
    },

    3: {
        "name": "Engineering Workspace",
        "icon": "💻",
        "color": "#06b6d4",
        "area": 660,
        "flooring": "Office Grey",
        "lighting": "Neutral White LED",
        "facilities": {
            "Workstations": 24,
            "Collaboration Table": 1,
            "Collaboration Seats": 3
        },
        "purpose": "Software development and collaboration",
        "ai": "Workspace & Energy Optimization"
    },

    4: {
        "name": "AI & Robotics Laboratory",
        "icon": "🤖",
        "color": "#3b82f6",
        "area": 660,
        "flooring": "Lab Charcoal",
        "lighting": "Cool White & Blue LED",
        "facilities": {
            "Research Workstations": 9,
            "Server Racks": 4,
            "Robotic Arms": 3
        },
        "purpose": "AI research and robotics development",
        "ai": "Server Cooling Optimization"
    },

    5: {
        "name": "Executive Offices",
        "icon": "💼",
        "color": "#a78bfa",
        "area": 660,
        "flooring": "Premium Walnut",
        "lighting": "Warm Luxury LED",
        "facilities": {
            "Executive Desks": 2,
            "Boardroom Seats": 12,
            "Boardroom Table": 1
        },
        "purpose": "Executive management and meetings",
        "ai": "Meeting Room Optimization"
    }
}


# ==========================================
# LOAD 3D MODEL
# ==========================================

@st.cache_data(show_spinner=False)
def load_model(path, modified_time):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


# ==========================================
# LOAD AI BUILDING STATE
# ==========================================

def load_floor_data(floor):

    if not DATA_FILE.exists():
        return {}

    try:

        with open(DATA_FILE, encoding="utf-8") as file:
            state = json.load(file)

        records = state.get("floors", [])

        return next(
            (
                item for item in records
                if str(item.get("floor_number")) == str(floor)
                or str(item.get("floor_id")) == f"F{floor:02d}"
            ),
            {}
        )

    except (OSError, ValueError, TypeError, AttributeError):
        return {}


# ==========================================
# OCCUPANCY CLASSIFICATION
# ==========================================

def occupancy_status(occupancy):

    if occupancy < 30:
        return "LOW OCCUPANCY", "#22c55e"

    elif occupancy < 70:
        return "MEDIUM OCCUPANCY", "#eab308"

    return "HIGH OCCUPANCY", "#ef4444"


# ==========================================
# ENERGY RECOMMENDATION ENGINE
# ==========================================

def recommendations(floor, occupancy):

    advice = []

    if occupancy < 30:

        advice.append(
            "Consider reducing lighting in unused zones."
        )

        advice.append(
            "Review opportunities to reduce unnecessary cooling."
        )

    elif occupancy < 70:

        advice.append(
            "Maintain normal ventilation and lighting."
        )

        advice.append(
            "Review energy demand in occupied zones."
        )

    else:

        advice.append(
            "Check ventilation demand and indoor air quality."
        )

        advice.append(
            "Monitor peak electricity consumption."
        )

    department_advice = {

        1: [
            "Monitor visitor movement near reception.",
            "Adjust lobby lighting according to daylight."
        ],

        2: [
            "Monitor ventilation during peak dining hours.",
            "Review kitchen equipment energy consumption."
        ],

        3: [
            "Enable power-saving mode on idle computers.",
            "Optimize lighting for occupied workstations."
        ],

        4: [
            "Maintain dedicated server cooling.",
            "Monitor server temperatures and equipment load.",
            "Do not reduce critical cooling based on occupancy alone."
        ],

        5: [
            "Review meeting room usage before scheduling HVAC.",
            "Reduce lighting in unused executive cabins."
        ]
    }

    advice.extend(department_advice[floor])

    return advice


# ==========================================
# MAIN FLOOR EXPLORER
# ==========================================

def floor_inspection():

    st.markdown(
        """
        <style>

        div[data-testid="stMetric"] {
            background: #111c30;
            border: 1px solid #164e63;
            padding: 16px;
            border-radius: 14px;
        }

        .archtwin-department {
            background: #111c30;
            border: 1px solid #164e63;
            border-radius: 14px;
            padding: 20px;
            margin-bottom: 18px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    st.header("Intelligent Floor Explorer")

    st.caption(
        "Architectural Digital Twin | "
        "Occupancy Analytics | Energy Intelligence"
    )

    # ======================================
    # FLOOR SELECTION
    # ======================================

    floor = st.selectbox(

        "Select Building Floor",

        [1, 2, 3, 4, 5],

        format_func=lambda f: (
            f"Floor {f:02d} — {FLOORS[f]['name']}"
        ),

        key="archtwin_floor_selector"
    )

    info = FLOORS[floor]

    model_path = FLOOR_DIR / f"Floor_{floor:02d}.glb"

    if not model_path.exists():

        st.error(
            f"3D model not found: {model_path.name}"
        )

        return

    # ======================================
    # DEPARTMENT HEADER
    # ======================================

    st.markdown(

        f"""
        <div class="archtwin-department"
        style="border-left:5px solid {info['color']};">

        <span style="color:{info['color']};
        font-size:13px;letter-spacing:3px;">
        DEPARTMENT F{floor:02d}
        </span>

        <h2 style="color:{info['color']};
        margin:8px 0;">
        {info['icon']} {info['name']}
        </h2>

        <p style="color:#94a3b8;margin:0;">
        {info['purpose']}
        </p>

        </div>
        """,

        unsafe_allow_html=True
    )

    # ======================================
    # VIEWER CONTROLS
    # ======================================

    c1, c2, c3 = st.columns([2, 2, 1])

    with c1:

        camera = st.selectbox(

            "Camera View",

            [
                "Isometric",
                "Top View",
                "Front View",
                "Side View",
                "Interior Angle"
            ],

            key="archtwin_camera"
        )

    with c2:

        rotation = st.toggle(

            "Auto Rotation",

            value=True,

            key="archtwin_rotation"
        )

    with c3:

        exposure = st.slider(

            "Brightness",

            0.5,
            2.0,
            1.1,
            0.1,

            key="archtwin_exposure"
        )

    angles = {
        "Isometric": "45deg 55deg auto",
        "Top View": "0deg 0deg auto",
        "Front View": "0deg 90deg auto",
        "Side View": "90deg 90deg auto",
        "Interior Angle": "35deg 75deg auto"
    }

    orbit = angles[camera]

    rotation_attribute = (
        "auto-rotate" if rotation else ""
    )

    # ======================================
    # LOAD MODEL AND AI DATA
    # ======================================

    model_data = load_model(
        str(model_path),
        model_path.stat().st_mtime_ns
    )

    record = load_floor_data(floor)

    occupancy = record.get("occupancy_pct")

    try:

        occupancy = float(occupancy)

        if not math.isfinite(occupancy):
            occupancy = None

        elif not 0 <= occupancy <= 100:
            occupancy = None

    except (TypeError, ValueError):

        occupancy = None

    # ======================================
    # 3D VIEWER
    # ======================================

    left, right = st.columns([3, 2])

    with left:

        html = f"""
        <script type="module"
        src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
        </script>

        <style>
            body {{
                margin: 0;
                background: transparent;
            }}
        </style>

        <model-viewer

            src="data:model/gltf-binary;base64,{model_data}"

            camera-controls

            {rotation_attribute}

            auto-rotate-delay="2000"

            rotation-per-second="12deg"

            shadow-intensity="1"

            exposure="{exposure}"

            camera-orbit="{orbit}"

            interaction-prompt="none"

            style="
                width:100%;
                height:600px;
                background:#111c30;
                border:1px solid #164e63;
                border-radius:16px;
                box-sizing:border-box;
            ">

        </model-viewer>
        """

        components.html(
            html,
            height=620
        )

        st.caption(
            "Drag to rotate | Scroll to zoom | "
            "Select camera angle above"
        )

    # ======================================
    # STATIONARY ANALYTICS PANEL
    # ======================================

    with right:

        st.subheader("Occupancy Analytics")

        if occupancy is not None:

            status, color = occupancy_status(occupancy)

            st.metric(
                "Predicted Occupancy",
                f"{occupancy:.1f}%"
            )

            st.progress(occupancy / 100)

            st.markdown(

                f"""
                <div style="
                    background:{color}20;
                    border:1px solid {color};
                    color:{color};
                    padding:14px;
                    border-radius:10px;
                    text-align:center;
                    font-weight:bold;
                ">
                    {status}
                </div>
                """,

                unsafe_allow_html=True
            )

            st.caption(
                "Legacy synthetic occupancy model"
            )

        else:

            st.info("Occupancy data unavailable")

        st.markdown("### Architectural Details")

        st.write(f"**Department:** {info['name']}")

        st.write(
            f"**Gross Floor Area:** {info['area']} m²"
        )

        st.write(
            f"**Flooring:** {info['flooring']}"
        )

        st.write(
            f"**Lighting:** {info['lighting']}"
        )

        st.write("**Forecast Interval:** 15 minutes")

        st.markdown("### Department Facilities")

        for label, value in info["facilities"].items():

            st.markdown(

                f"""
                <div style="
                    display:flex;
                    justify-content:space-between;
                    background:#111c30;
                    border:1px solid #164e63;
                    padding:12px;
                    border-radius:8px;
                    margin-bottom:8px;
                    color:#e2e8f0;
                ">

                <span>{label}</span>

                <strong style="color:{info['color']};">
                    {value}
                </strong>

                </div>
                """,

                unsafe_allow_html=True
            )

    # ======================================
    # INTELLIGENT RECOMMENDATIONS
    # ======================================

    st.divider()

    st.subheader("🧠 Intelligent Building Recommendations")

    st.markdown(
        f"**Department Focus:** {info['ai']}"
    )

    if occupancy is not None:

        advice = recommendations(
            floor,
            occupancy
        )

        for index, item in enumerate(advice, 1):

            st.markdown(
                f"**{index}.** {item}"
            )

    else:

        st.info(
            "Occupancy predictions are required "
            "for occupancy-based recommendations."
        )

    st.caption(
        "Recommendations are rule-based suggestions, "
        "not automatic building control commands."
    )

    # ======================================
    # DETAILED AI INFORMATION
    # ======================================

    with st.expander("Detailed AI Sensor Data"):

        if record:

            st.json(record)

        else:

            st.info("No sensor data available")

    with st.expander("Model & Architecture Information"):

        st.write(
            "**Project:** ArchTwin AI"
        )

        st.write(
            "**Architecture:** Five-storey Smart Office"
        )

        st.write(
            "**3D Modeling:** Blender"
        )

        st.write(
            "**Model Format:** GLB / glTF"
        )

        st.write(
            "**Machine Learning:** Occupancy Prediction"
        )

        st.write(
            "**Department:** " + info["name"]
        )

        st.write(
            "**Model File:** " + model_path.name
        )

        st.write(
            "**Model Size:** "
            f"{model_path.stat().st_size / 1024:.2f} KB"
        )

        st.warning(
            "Research prototype using synthetic sensor data. "
            "Department-specific ML retraining is pending."
        )
