
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import json
import base64
from pathlib import Path

# ==========================================
# ARCHTWIN AI V2 - ARCHITECTURAL DIGITAL TWIN
# ==========================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MODELS = ROOT / "models"

st.set_page_config(
    page_title="ArchTwin AI",
    page_icon="🏢",
    layout="wide"
)


# ARCHTWIN PROFESSIONAL UI V3.6

from professional_ui import (
    apply_professional_ui,
    professional_header,
    professional_footer
)

apply_professional_ui()

professional_header()


# ==========================================
# PROFESSIONAL DARK UI
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #080f1e;
    color: #e2e8f0;
}

[data-testid="stSidebar"] {
    background-color: #101a2e;
}

[data-testid="stMetric"] {
    background-color: #142034;
    border: 1px solid #164e63;
    border-radius: 12px;
    padding: 18px;
}

h1, h2, h3 {
    color: #22d3ee !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATA
# ==========================================

def load_json(path):

    if not path.exists():
        st.error(f"Missing file: {path.name}")
        st.stop()

    with open(path, encoding="utf-8") as file:
        return json.load(file)


state = load_json(DATA / "building_state.json")
energy = load_json(DATA / "energy_summary.json")
metrics = load_json(MODELS / "metrics.json")

sensor = pd.read_csv(
    DATA / "building_sensor_data.csv"
)

sensor["timestamp"] = pd.to_datetime(
    sensor["timestamp"]
)

floor_energy = pd.read_csv(
    DATA / "floor_energy_summary.csv"
)

floors = pd.DataFrame(state["floors"])
building = state["building"]

# ==========================================
# DEPARTMENT INFORMATION
# ==========================================

DEPARTMENTS = {
    "F01": "Reception & Administration",
    "F02": "Cafeteria & Recreation",
    "F03": "Engineering Workspace",
    "F04": "AI & Robotics Laboratory",
    "F05": "Executive Offices"
}

# ==========================================
# INTERACTIVE 3D BUILDING VIEWER
# ==========================================

@st.cache_data(show_spinner=False)
def encode_model(path, modified_time):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


def show_3d_building():

    candidates = [
        ROOT / "ArchTwin_AI_V2.glb",
        ROOT / "building.glb",
        ROOT / "ArchTwin_AI.glb"
    ]

    model_path = next(
        (p for p in candidates if p.exists()),
        None
    )

    if model_path is None:

        st.warning("GLB building model not found.")
        return

    st.caption(
        f"Loaded model: {model_path.name}"
    )

    if model_path.name != "ArchTwin_AI_V2.glb":

        st.warning(
            "V2 model missing; displaying legacy model."
        )

    encoded = encode_model(
        str(model_path),
        model_path.stat().st_mtime_ns
    )

    html = """
    <!DOCTYPE html>
    <html>

    <head>

    <script type="module"
    src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
    </script>

    <style>

    body {
        margin: 0;
        background: #080f1e;
        color: #e2e8f0;
        font-family: Arial, sans-serif;
    }

    model-viewer {
        width: 100%;
        height: 560px;
        background: radial-gradient(
            ellipse at center,
            #23374d,
            #080f1e
        );
        border: 1px solid #164e63;
        border-radius: 14px;
        box-sizing: border-box;
    }

    .controls {
        padding: 12px;
        text-align: center;
        font-size: 13px;
        color: #94a3b8;
    }

    button {
        background: #142034;
        color: #22d3ee;
        border: 1px solid #164e63;
        padding: 10px 16px;
        border-radius: 8px;
        cursor: pointer;
        margin: 4px;
    }

    button:hover {
        background: #164e63;
    }

    #status {
        padding: 8px;
        text-align: center;
        color: #22d3ee;
    }

    </style>

    </head>

    <body>

    <div id="status">
        Loading 3D building...
    </div>

    <model-viewer

        id="building"

        src="data:model/gltf-binary;base64,MODEL_DATA"

        alt="ArchTwin AI Smart Office Building"

        camera-controls

        auto-rotate

        auto-rotate-delay="1500"

        rotation-per-second="12deg"

        shadow-intensity="1"

        exposure="1.1"

        environment-image="neutral"

        camera-orbit="45deg 65deg auto"

        interaction-prompt="none">

    </model-viewer>

    <div class="controls">

        <button onclick="toggleRotation()">
            Start / Stop Rotation
        </button>

        <button onclick="setFacade(false)">
            Exterior / Show Glass
        </button>

        <button onclick="setFacade(true)">
            Interior / Hide Glass
        </button>

        <button onclick="setAngle('45deg 65deg auto')">
            Isometric
        </button>

        <button onclick="setAngle('0deg 0deg auto')">
            Top
        </button>

        <button onclick="setAngle('0deg 90deg auto')">
            Front
        </button>

        <button onclick="setAngle('90deg 90deg auto')">
            Side
        </button>

        <button onclick="resetCamera()">
            Reset View
        </button>

        <br><br>

        <label>

            Brightness

            <input
                type="range"
                min="0.5"
                max="2"
                step="0.1"
                value="1.1"
                oninput="viewer.exposure=Number(this.value)"
            >

        </label>

        <p>
            Drag to rotate |
            Scroll to zoom |
            Right drag to pan
        </p>

    </div>

    <script>

    const viewer = document.getElementById("building");

    const status = document.getElementById("status");

    let facade = [];

    viewer.addEventListener("load", () => {

        status.textContent = "3D building ready";

        facade = viewer.model.materials.filter(m =>

            /^Architectural_Glass(?:\\.\\d+)?$/i.test(
                m.name || ""
            )

        ).map(m => ({

            material: m,

            color: [
                ...m.pbrMetallicRoughness.baseColorFactor
            ],

            mode: m.getAlphaMode()

        }));

    });

    viewer.addEventListener("error", () => {

        status.textContent = "Unable to load GLB model.";

    });

    function setFacade(hidden) {

        if (!facade.length) {

            status.textContent =
                "Facade material not found. Use Floor Explorer.";

            return;
        }

        for (const item of facade) {

            const m = item.material;

            m.setAlphaMode(
                hidden ? "BLEND" : item.mode
            );

            m.pbrMetallicRoughness.setBaseColorFactor(

                hidden

                ? [...item.color.slice(0, 3), 0]

                : item.color

            );

        }

        status.textContent = hidden

            ? "Interior view: facade hidden"

            : "Exported facade restored";

    }

    function setAngle(angle) {

        viewer.autoRotate = false;

        viewer.cameraOrbit = angle;

        viewer.jumpCameraToGoal();

    }

    function toggleRotation() {

        viewer.autoRotate = !viewer.autoRotate;

    }

    function resetCamera() {

        viewer.cameraOrbit = "45deg 65deg auto";

        viewer.cameraTarget = "auto auto auto";

        viewer.fieldOfView = "auto";

        viewer.jumpCameraToGoal();

    }

    setTimeout(() => {

        if (!customElements.get("model-viewer")) {

            status.textContent =
                "3D viewer unavailable. Check internet connection.";

        }

    }, 12000);

    </script>

    </body>

    </html>
    """

    html = html.replace(
        "MODEL_DATA",
        encoded
    )

    components.html(
        html,
        height=820,
        scrolling=False
    )


# ==========================================
# BUILDING RENDER
# ==========================================

def show_building_image():

    images = sorted(
        ROOT.glob("ArchTwin_AI_Occupancy*.png")
    )

    if images:

        st.image(
            str(images[0]),
            width="stretch"
        )

    elif (ROOT / "ArchTwin_Exterior_V1.png").exists():

        st.image(
            str(ROOT / "ArchTwin_Exterior_V1.png"),
            width="stretch"
        )

    else:

        st.warning("Building render not found.")


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("ARCHTWIN AI")

st.sidebar.caption(
    "Artificial Intelligence × Architecture"
)

from navigation_engine import professional_navigation
page = professional_navigation(
    available_pages=[
        "Building Overview",
        "System Performance",
        "3D Design Studio",
        "AI Design Alternatives",
        "3D Layout Comparison",
        "Architectural PDF Reports",
        "Intelligent Floor Plan Optimization",
        "AI Architectural Assistant",
        "24-Hour Building Simulation",
        "V3 Department Intelligence",
        "Floor Explorer",
        "3D Occupancy Heatmap",
        "Occupancy Monitoring",
        "Energy Optimization",
        "HVAC Monitoring",
        "Machine Learning",
        "Sensor Analytics"
    ],
    default_index=0
)

st.sidebar.divider()

st.sidebar.success("Simulation data loaded")

st.sidebar.write("Version: 3.6")
st.sidebar.write("Building: 5 Floors")
st.sidebar.write("Legacy simulation capacity: 120")
st.sidebar.write("Forecast: 15 Minutes")

st.sidebar.divider()

st.sidebar.caption(
    "Architectural Digital Twin"
)

st.title("ARCHTWIN AI")

st.caption(
    "AI-Powered Architectural Digital Twin"
)

st.info(
    "Research prototype using synthetic building data."
)

# ==========================================
# PAGE 1 - BUILDING OVERVIEW
# ==========================================

if page == "Building Overview":

    st.header("Building Intelligence Overview")

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Floors",
        5
    )

    b.metric(
        "Average Occupancy",
        f"{building.get('average_occupancy_pct', 0):.1f}%"
    )

    c.metric(
        "Active HVAC Alerts",
        building.get("active_alerts", 0)
    )

    d.metric(
        "Potential Energy Savings",
        f"{energy['savings_pct']:.2f}%"
    )

    left, right = st.columns([3, 1])

    with left:

        st.subheader(
            "Architectural Digital Twin"
        )

        view = st.radio(

            "Visualization Mode",

            [
                "Interactive 3D",
                "Rendered Image"
            ],

            horizontal=True

        )

        if view == "Interactive 3D":

            show_3d_building()

            st.caption(
                "3D visualization represents the exported "
                "Blender snapshot."
            )

        else:

            show_building_image()

    with right:

        st.subheader("Building Information")

        st.write("**Type:** Smart Office")

        st.write("**Floors:** 5")

        st.write("**Legacy Simulation Capacity:** 120")

        st.write("**HVAC Units:** 4")

        st.write("**Floor Area:** 3,300 m²")

        st.write("**Data Source:** Synthetic")

        st.write("**Forecast:** 15 minutes")

        st.divider()

        st.subheader("Occupancy Legend")

        st.markdown(
            ":green[● LOW OCCUPANCY]"
        )

        st.caption("Below 30%")

        st.markdown(
            ":orange[● MEDIUM OCCUPANCY]"
        )

        st.caption("30% to below 70%")

        st.markdown(
            ":red[● HIGH OCCUPANCY]"
        )

        st.caption("70% and above")

        st.divider()

        if building.get("active_alerts", 0) > 0:

            st.error(
                "HVAC attention required"
            )

        else:

            st.success(
                "All HVAC units normal"
            )

    st.subheader("Building Departments")

    department_table = pd.DataFrame({

        "Floor": list(DEPARTMENTS.keys()),

        "Department": list(DEPARTMENTS.values())

    })

    st.dataframe(
        department_table,
        width="stretch",
        hide_index=True
    )

    st.subheader("Floor Intelligence")

    st.dataframe(
        floors,
        width="stretch",
        hide_index=True
    )


# ==========================================
# PAGE 2 - FLOOR EXPLORER
# ==========================================

elif page == "V3 Department Intelligence":

    from department_dashboard import department_dashboard

    department_dashboard()


elif page == "24-Hour Building Simulation":

    from building_simulator import building_simulator

    building_simulator()


elif page == "AI Architectural Assistant":

    from architectural_assistant import architectural_assistant

    architectural_assistant()




elif page == "Intelligent Floor Plan Optimization":

    from floor_optimizer import floor_optimizer

    floor_optimizer()



elif page == "Architectural PDF Reports":

    from report_generator import report_generator

    report_generator()


elif page == "3D Layout Comparison":
    from layout_comparison import layout_comparison
    layout_comparison()

elif page == "AI Design Alternatives":

    from design_alternatives import design_alternatives

    design_alternatives()

elif page == "3D Design Studio":

    from design_studio import design_studio

    design_studio()

elif page == "System Performance":

    from performance_engine import performance_dashboard

    performance_dashboard()

elif page == "Floor Explorer":

    from floor_inspection import floor_inspection

    from occupancy_replay_ui import occupancy_replay

    viewer, replay = st.tabs(["3D Floor Explorer", "V5 Occupancy Replay"])
    with viewer:
        floor_inspection()
    with replay:
        occupancy_replay()


# ==========================================
# PAGE 3 - OCCUPANCY MONITORING
# ==========================================

elif page == "3D Occupancy Heatmap":

    from heatmap_viewer import heatmap_viewer

    heatmap_viewer()


elif page == "Occupancy Monitoring":

    st.header("AI Occupancy Forecast")

    st.caption(
        "Predictions from the existing synthetic ML model."
    )

    floor_col = (

        "floor_id"

        if "floor_id" in floors.columns

        else "floor_number"

    )

    occ_col = next(

        (

            col for col in [

                "occupancy_pct",

                "predicted_occupancy_pct"

            ]

            if col in floors.columns

        ),

        None

    )

    if occ_col:

        for _, row in floors.iterrows():

            value = float(row[occ_col])

            if pd.isna(value):
                continue

            floor_id = str(row[floor_col])

            if floor_id.isdigit():

                floor_id = f"F{int(floor_id):02d}"

            department = DEPARTMENTS.get(
                floor_id,
                floor_id
            )

            if value < 30:

                status = "LOW"

                color = "green"

            elif value < 70:

                status = "MEDIUM"

                color = "orange"

            else:

                status = "HIGH"

                color = "red"

            st.markdown(

                f"**{floor_id} — {department}** — "

                f":{color}[{value:.1f}% — {status}]"

            )

            st.progress(
                max(0.0, min(value / 100, 1.0))
            )

        fig = px.bar(

            floors,

            x=floor_col,

            y=occ_col,

            color=occ_col,

            color_continuous_scale=[
                "#22c55e",
                "#eab308",
                "#ef4444"
            ],

            range_color=[0, 100],

            template="plotly_dark",

            title="Predicted Floor Occupancy"

        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:

        st.warning(
            "Occupancy predictions not available."
        )

    st.dataframe(
        floors,
        width="stretch",
        hide_index=True
    )


# ==========================================
# PAGE 4 - ENERGY OPTIMIZATION
# ==========================================

elif page == "Energy Optimization":

    st.header("Smart Energy Optimization")

    a, b, c = st.columns(3)

    a.metric(

        "Baseline Energy",

        f"{energy['baseline_energy_kwh']:,.0f} kWh"

    )

    b.metric(

        "Optimized Energy",

        f"{energy['optimized_energy_kwh']:,.0f} kWh"

    )

    c.metric(

        "Potential Savings",

        f"{energy['savings_pct']:.2f}%"

    )

    a, b, c = st.columns(3)

    a.metric(

        "Energy Saved",

        f"{energy['energy_saved_kwh']:,.0f} kWh"

    )

    b.metric(

        "Estimated Cost Saved",

        f"₹{energy['cost_saved_inr']:,.0f}"

    )

    c.metric(

        "Estimated CO₂ Avoided",

        f"{energy['carbon_saved_kg']:,.0f} kg"

    )

    fig = go.Figure()

    fig.add_trace(

        go.Bar(

            x=floor_energy["floor_id"],

            y=floor_energy["baseline_energy_kwh"],

            name="Baseline",

            marker_color="#64748b"

        )

    )

    fig.add_trace(

        go.Bar(

            x=floor_energy["floor_id"],

            y=floor_energy["optimized_energy_kwh"],

            name="Optimized",

            marker_color="#22c55e"

        )

    )

    fig.update_layout(

        template="plotly_dark",

        barmode="group",

        title="Floor-wise Energy Comparison",

        yaxis_title="Energy (kWh)"

    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader("Floor-wise Savings")

    st.dataframe(

        floor_energy,

        width="stretch",

        hide_index=True

    )

    st.caption(

        "Savings are simulation estimates, "

        "not measured real-world reductions."

    )


# ==========================================
# PAGE 5 - HVAC MONITORING
# ==========================================

elif page == "HVAC Monitoring":

    st.header("Predictive HVAC Maintenance")

    hvac_data = state.get(

        "hvac",

        state.get("hvac_units", [])

    )

    if isinstance(hvac_data, dict):

        hvac_data = hvac_data.get("units", [])

    hvac = pd.DataFrame(

        hvac_data

        if isinstance(hvac_data, list)

        else []

    )

    a, b = st.columns(2)

    a.metric(
        "HVAC Units",
        4
    )

    b.metric(

        "Active Alerts",

        building.get("active_alerts", 0)

    )

    if not hvac.empty:

        for _, unit in hvac.iterrows():

            status = str(

                unit.get("status", "UNKNOWN")

            )

            name = unit.get(
                "unit_id",
                "HVAC"
            )

            fault = unit.get(
                "predicted_fault",
                0
            )

            if str(fault) in ["1", "1.0", "True"] or status.upper() in [

                "FAULT",

                "ALERT",

                "ANOMALY"

            ]:

                st.error(
                    f"{name}: {status}"
                )

            elif status.upper() in ["NORMAL", "OK", "HEALTHY"]:

                st.success(
                    f"{name}: {status}"
                )

            else:

                st.warning(
                    f"{name}: {status}"
                )

        st.dataframe(

            hvac,

            width="stretch",

            hide_index=True

        )

        if {

            "unit_id",

            "temperature_c"

        }.issubset(hvac.columns):

            fig = px.bar(

                hvac,

                x="unit_id",

                y="temperature_c",

                color="temperature_c",

                template="plotly_dark",

                title="HVAC Temperature Monitoring"

            )

            st.plotly_chart(

                fig,

                width="stretch"

            )

    else:

        st.warning(
            "HVAC unit details not found."
        )

        with st.expander("Raw Building State"):

            st.json(state)


# ==========================================
# PAGE 6 - MACHINE LEARNING
# ==========================================

elif page == "Machine Learning":

    st.header("Model Performance")

    a, b = st.columns(2)

    a.metric(

        "Occupancy Model R²",

        f"{metrics['occupancy']['R2']:.4f}"

    )

    b.metric(

        "Energy Model R²",

        f"{metrics['energy']['R2']:.4f}"

    )

    results = []

    for name, values in metrics.items():

        if isinstance(values, dict) and "R2" in values:

            results.append({

                "Model": name,

                "R2": values["R2"],

                "MAE": values.get("MAE"),

                "RMSE": values.get("RMSE")

            })

    results = pd.DataFrame(results)

    st.dataframe(

        results,

        width="stretch",

        hide_index=True

    )

    if not results.empty:

        fig = px.bar(

            results,

            x="Model",

            y="R2",

            color="Model",

            template="plotly_dark",

            title="ML Model Performance"

        )

        st.plotly_chart(

            fig,

            width="stretch"

        )

    hvac_path = MODELS / "hvac_metrics_v2.json"

    if hvac_path.exists():

        st.subheader(
            "HVAC Fault Detection V2"
        )

        st.json(
            load_json(hvac_path)
        )

    st.warning(

        "Models were evaluated using synthetic data. "

        "Real-world performance is not yet validated."

    )


# ==========================================
# PAGE 7 - SENSOR ANALYTICS
# ==========================================

elif page == "Sensor Analytics":

    st.header("Building Sensor Analytics")

    selected_floor = st.selectbox(

        "Select Floor",

        sorted(sensor["floor_id"].unique())

    )

    st.caption(

        DEPARTMENTS.get(
            str(selected_floor),
            str(selected_floor)
        )

    )

    parameter = st.selectbox(

        "Select Sensor Parameter",

        [

            "occupancy_pct",

            "temperature_c",

            "outdoor_temperature_c",

            "humidity_pct",

            "co2_ppm",

            "hvac_load_pct",

            "power_kw",

            "energy_kwh"

        ]

    )

    selected = sensor[

        sensor["floor_id"] == selected_floor

    ].sort_values("timestamp")

    if parameter in selected.columns:

        fig = px.line(

            selected,

            x="timestamp",

            y=parameter,

            template="plotly_dark",

            title=f"{parameter} — {selected_floor}"

        )

        fig.update_traces(

            line_color="#22d3ee"

        )

        st.plotly_chart(

            fig,

            width="stretch"

        )

    else:

        st.warning(
            "Selected sensor parameter is unavailable."
        )

    st.dataframe(

        selected.tail(100),

        width="stretch",

        hide_index=True

    )

    st.download_button(

        "Download Floor Sensor Data",

        selected.to_csv(index=False),

        file_name=f"{selected_floor}_sensor_data.csv",

        mime="text/csv"

    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(

    "ArchTwin AI V2 | Artificial Intelligence × "

    "Architecture × Smart Building Technology"

)


# ARCHTWIN PROFESSIONAL FOOTER

apply_professional_ui()

professional_footer()

