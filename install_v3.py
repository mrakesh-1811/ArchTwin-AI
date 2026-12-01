
from pathlib import Path
import ast
import shutil

ROOT = Path(__file__).resolve().parent

APP = ROOT / "app.py"

if not APP.exists():
    raise FileNotFoundError("app.py not found")

required = [
    "data/department_building_state_v3.json",
    "data/department_sensor_data_v3.csv",
    "models/department_occupancy_v3.pkl",
    "models/department_energy_v3.pkl",
    "models/department_features_v3.json"
]

for name in required:
    if not (ROOT / name).exists():
        raise FileNotFoundError(name)

# ==========================================
# CREATE DEPARTMENT DASHBOARD
# ==========================================

dashboard = '''
import streamlit as st
import pandas as pd
import plotly.express as px
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def department_dashboard():

    st.header("V3 Department Intelligence")

    if st.button("Refresh AI Predictions"):

        with st.spinner("Generating predictions..."):

            result = subprocess.run(
                [sys.executable,
                 str(ROOT / "department_ai_engine.py")],
                cwd=str(ROOT),
                capture_output=True,
                text=True
            )

        if result.returncode == 0:
            st.success("Predictions updated")
        else:
            st.error(result.stderr)

    state = json.loads(
        (ROOT / "data/department_building_state_v3.json")
        .read_text(encoding="utf-8")
    )

    building = state["building"]
    floors = pd.DataFrame(state["floors"])

    st.caption(
        "Synthetic simulation: "
        + state["simulation_timestamp"]
    )

    a, b, c, d = st.columns(4)

    a.metric("Departments", building["total_floors"])

    b.metric("Capacity", building["total_capacity"])

    c.metric(
        "Occupancy",
        f"{building['average_occupancy_pct']:.1f}%"
    )

    d.metric(
        "15-Min Energy",
        f"{building['predicted_total_energy_kwh']:.2f} kWh"
    )

    st.subheader("Department Intelligence")

    for _, row in floors.iterrows():

        st.markdown(
            f"**{row['floor_id']} - {row['department']}**"
        )

        st.progress(
            float(row["predicted_occupancy_pct"]) / 100
        )

        st.write(
            f"{row['predicted_occupancy_pct']:.1f}%"
            f" | {row['occupancy_status']}"
            f" | {row['predicted_occupants']} occupants"
        )

    colors = {
        "LOW": "#22c55e",
        "MEDIUM": "#eab308",
        "HIGH": "#ef4444"
    }

    fig = px.bar(
        floors,
        x="department",
        y="predicted_occupancy_pct",
        color="occupancy_status",
        color_discrete_map=colors,
        template="plotly_dark",
        title="Department Occupancy Forecast"
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(fig, width="stretch")

    fig = px.bar(
        floors,
        x="department",
        y="predicted_energy_kwh",
        color="floor_id",
        template="plotly_dark",
        title="Department Energy Forecast"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Architectural Recommendations")

    selected = st.selectbox(
        "Department",
        floors["department"].tolist()
    )

    row = floors[
        floors["department"] == selected
    ].iloc[0]

    for advice in row["recommendations"]:
        st.info(advice)

    metrics_path = (
        ROOT / "models/department_metrics_v3.json"
    )

    if metrics_path.exists():

        metrics = json.loads(
            metrics_path.read_text(encoding="utf-8")
        )

        st.subheader("ML Model Performance")

        a, b = st.columns(2)

        a.metric(
            "Occupancy R2",
            f"{metrics['occupancy']['R2']:.4f}"
        )

        b.metric(
            "Energy R2",
            f"{metrics['energy']['R2']:.4f}"
        )

        with st.expander("Detailed Model Metrics"):
            st.json(metrics)

    st.dataframe(floors, width="stretch")

    st.download_button(
        "Download Prediction Report",
        floors.to_csv(index=False),
        "ArchTwin_V3_Report.csv",
        "text/csv"
    )

    st.caption(
        "Synthetic research prototype. "
        "Recommendations require professional review."
    )
'''

# ==========================================
# CREATE BUILDING SIMULATOR
# ==========================================

simulator = '''
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import joblib
import json
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent

@st.cache_data
def load_data():

    df = pd.read_csv(
        ROOT / "data/department_sensor_data_v3.csv"
    )

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    df["hour_sin"] = np.sin(
        2 * np.pi * df["hour"] / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * df["hour"] / 24
    )

    df["day_sin"] = np.sin(
        2 * np.pi * df["day_of_week"] / 7
    )

    df["day_cos"] = np.cos(
        2 * np.pi * df["day_of_week"] / 7
    )

    return df


@st.cache_resource
def load_models():

    occupancy = joblib.load(
        ROOT / "models/department_occupancy_v3.pkl"
    )

    energy = joblib.load(
        ROOT / "models/department_energy_v3.pkl"
    )

    features = json.loads(
        (ROOT / "models/department_features_v3.json")
        .read_text(encoding="utf-8")
    )["features"]

    return occupancy, energy, features


def predict(df):

    occupancy, energy, features = load_models()

    result = df.copy()

    result["predicted_occupancy_pct"] = np.clip(
        occupancy.predict(result[features]),
        0, 100
    )

    result["predicted_energy_kwh"] = np.maximum(
        energy.predict(result[features]), 0
    )

    result["predicted_occupants"] = (
        result["predicted_occupancy_pct"]
        * result["capacity"] / 100
    ).round().astype(int)

    result["status"] = np.select(
        [
            result["predicted_occupancy_pct"] < 30,
            result["predicted_occupancy_pct"] < 70
        ],
        ["LOW", "MEDIUM"],
        default="HIGH"
    )

    result["forecast_time"] = (
        result["timestamp"]
        + pd.Timedelta(minutes=15)
    )

    return result


@st.cache_data
def encode_glb(path, modified):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode()


def show_model(result):

    model = ROOT / "ArchTwin_Heatmap.glb"

    if not model.exists():
        st.warning("Heatmap GLB missing")
        return

    encoded = encode_glb(
        str(model), model.stat().st_mtime_ns
    )

    values = dict(zip(
        result["floor_id"],
        result["predicted_occupancy_pct"]
    ))

    html = """
    <script type="module"
    src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
    </script>

    <style>
    body {
        background:#080f1e;
        color:#22d3ee;
        font-family:Arial;
        text-align:center;
    }
    model-viewer {
        width:100%;
        height:520px;
        background:#142034;
        border-radius:14px;
    }
    button {
        padding:10px;
        margin:5px;
        color:#22d3ee;
        background:#142034;
        border:1px solid #164e63;
        border-radius:8px;
        cursor:pointer;
    }
    </style>

    <p id="status">Loading building...</p>

    <model-viewer
        id="building"
        src="data:model/gltf-binary;base64,MODEL_DATA"
        camera-controls
        camera-orbit="45deg 65deg auto"
        exposure="1.1"
        shadow-intensity="0.7">
    </model-viewer>

    <button onclick="v.autoRotate=!v.autoRotate">
        Rotate
    </button>

    <button onclick="view('45deg 65deg auto')">
        Isometric
    </button>

    <button onclick="view('0deg 90deg auto')">
        Front
    </button>

    <button onclick="view('90deg 90deg auto')">
        Side
    </button>

    <button onclick="view('0deg 0deg auto')">
        Top
    </button>

    <script>

    const v = document.getElementById("building");

    const values = OCCUPANCY_DATA;

    function view(angle) {
        v.autoRotate = false;
        v.cameraOrbit = angle;
        v.jumpCameraToGoal();
    }

    v.addEventListener("load", () => {

        const updated = new Set();

        try {

            for (const m of v.model.materials) {

                const match = (m.name || "").match(
                    /^Heatmap_(F0[1-5])(?:[.][0-9]+)?$/
                );

                if (!match) continue;

                const floor = match[1];
                const value = values[floor];

                let color = value == null
                    ? [0.4,0.4,0.4]
                    : value < 30
                    ? [0.02,0.8,0.15]
                    : value < 70
                    ? [1,0.65,0.02]
                    : [1,0.03,0.03];

                m.setAlphaMode("BLEND");

                m.pbrMetallicRoughness
                    .setBaseColorFactor([...color,0.65]);

                if (typeof m.setEmissiveFactor
                    === "function") {

                    m.setEmissiveFactor(
                        color.map(x => x * 0.2)
                    );
                }

                updated.add(floor);
            }

            document.getElementById("status")
                .textContent =
                "Simulation ready: "
                + updated.size + "/5 floors updated";

        } catch(error) {

            document.getElementById("status")
                .textContent = error.message;

        }

    });

    v.addEventListener("error", () => {
        document.getElementById("status")
            .textContent = "3D model loading failed";
    });

    </script>
    """

    html = html.replace(
        "MODEL_DATA", encoded
    ).replace(
        "OCCUPANCY_DATA", json.dumps(values)
    )

    components.html(html, height=650)


def building_simulator():

    st.header("24-Hour Building Simulation")

    st.info(
        "Historical synthetic sensor replay "
        "with 15-minute ML forecasts."
    )

    df = load_data()

    dates = sorted(
        df["timestamp"].dt.date.unique()
    )

    date = st.date_input(
        "Simulation Date",
        value=dates[int(len(dates) * 0.9)],
        min_value=dates[0],
        max_value=dates[-1]
    )

    daily = df[
        df["timestamp"].dt.date == date
    ].copy()

    if daily.empty:
        st.warning("No data available")
        return

    times = sorted(
        daily["timestamp"].unique()
    )

    selected = st.select_slider(
        "Simulation Time",
        options=times,
        value=times[min(52, len(times)-1)],
        format_func=lambda x:
            pd.Timestamp(x).strftime("%I:%M %p")
    )

    result = predict(
        daily[daily["timestamp"] == selected]
    )

    capacity = result["capacity"].sum()

    occupants = result["predicted_occupants"].sum()

    occupancy = (
        result["predicted_occupancy_pct"]
        * result["capacity"]
    ).sum() / capacity

    energy = result["predicted_energy_kwh"].sum()

    a, b, c, d = st.columns(4)

    a.metric("Occupants", f"{occupants}/{capacity}")

    b.metric("Occupancy", f"{occupancy:.1f}%")

    c.metric("15-Min Energy", f"{energy:.2f} kWh")

    d.metric(
        "High Occupancy Floors",
        int((result["status"] == "HIGH").sum())
    )

    st.caption(
        "Forecast time: "
        + str(pd.Timestamp(selected)
        + pd.Timedelta(minutes=15))
    )

    left, right = st.columns([3, 1])

    with left:

        show_model(result)

        st.markdown(
            ":green[LOW] | "
            ":orange[MEDIUM] | "
            ":red[HIGH]"
        )

    with right:

        for _, row in result.iterrows():

            st.markdown(
                f"**{row['floor_id']}**"
            )

            st.caption(row["department"])

            st.metric(
                row["status"],
                f"{row['predicted_occupancy_pct']:.1f}%"
            )

    full_day = predict(daily)

    fig = px.line(
        full_day.sort_values("forecast_time"),
        x="forecast_time",
        y="predicted_occupancy_pct",
        color="department",
        template="plotly_dark",
        title="Daily Occupancy Forecast"
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(fig, width="stretch")

    energy_data = full_day.groupby(
        "forecast_time", as_index=False
    )["predicted_energy_kwh"].sum()

    fig = px.area(
        energy_data,
        x="forecast_time",
        y="predicted_energy_kwh",
        template="plotly_dark",
        title="Building Energy Demand"
    )

    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        result[[
            "floor_id",
            "department",
            "predicted_occupancy_pct",
            "predicted_occupants",
            "predicted_energy_kwh",
            "status"
        ]],
        width="stretch"
    )

    st.download_button(
        "Download Simulation",
        result.to_csv(index=False),
        "ArchTwin_Simulation.csv",
        "text/csv"
    )
'''

# ==========================================
# UPGRADE EXISTING APP
# ==========================================

code = APP.read_text(encoding="utf-8")

ast.parse(code)

pages = [
    (
        "V3 Department Intelligence",
        "department_dashboard",
        "department_dashboard"
    ),
    (
        "24-Hour Building Simulation",
        "building_simulator",
        "building_simulator"
    )
]

for title, module, function in pages:

    if f'"{title}",' not in code:

        marker = '"Building Overview",'

        if marker not in code:
            raise RuntimeError("Navigation not found")

        code = code.replace(
            marker,
            marker + f'\\n        "{title}",'.replace(
                "\\n", "\n"
            ),
            1
        )

    if f'elif page == "{title}":' not in code:

        marker = 'elif page == "Floor Explorer":'

        if marker not in code:
            raise RuntimeError("Floor Explorer not found")

        section = (
            f'elif page == "{title}":\n\n'
            f'    from {module} import {function}\n\n'
            f'    {function}()\n\n\n'
        )

        code = code.replace(
            marker,
            section + marker,
            1
        )

for version in ["2.0", "2.1", "3.0"]:

    code = code.replace(
        f'Version: {version}',
        'Version: 3.1'
    )

# Validate everything before saving

ast.parse(dashboard)
ast.parse(simulator)
ast.parse(code)

# Backup existing app

backup = ROOT / "app_backup_before_install_v3.py"

if not backup.exists():
    shutil.copy2(APP, backup)

# Create both missing modules

modules = {
    "department_dashboard.py": dashboard,
    "building_simulator.py": simulator
}

for name, source in modules.items():

    path = ROOT / name

    if path.exists():

        backup_module = path.with_suffix(".py.bak")

        if not backup_module.exists():
            shutil.copy2(path, backup_module)

    path.write_text(source, encoding="utf-8")

    print("[CREATED]", name)

# Save upgraded dashboard

APP.write_text(code, encoding="utf-8")

# Connect existing heatmap to V3 data

heatmap = ROOT / "heatmap_viewer.py"

if heatmap.exists():

    text = heatmap.read_text(encoding="utf-8")

    updated = text.replace(
        'STATE = ROOT / "data" / "building_state.json"',
        'STATE = ROOT / "data" / "department_building_state_v3.json"'
    )

    ast.parse(updated)

    backup_heatmap = ROOT / "heatmap_before_v3.py"

    if not backup_heatmap.exists():
        shutil.copy2(heatmap, backup_heatmap)

    heatmap.write_text(updated, encoding="utf-8")

    print("[OK] Heatmap source checked")

print("=" * 55)
print("ARCHTWIN AI V3.1 INSTALLATION SUCCESSFUL")
print("=" * 55)
print("[OK] Department Intelligence")
print("[OK] 24-Hour Building Simulation")
print("[OK] Existing app backed up")
print("[OK] Python syntax validated")
print("[OK] Existing ML models preserved")
