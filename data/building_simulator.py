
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
DATA = ROOT / "data"
MODELS = ROOT / "models"

DATASET = DATA / "department_sensor_data_v3.csv"

HEATMAP = ROOT / "ArchTwin_Heatmap.glb"

COLORS = {
    "LOW": "#22c55e",
    "MEDIUM": "#eab308",
    "HIGH": "#ef4444"
}


# ==========================================
# LOAD DATA AND TRAINED MODELS
# ==========================================

@st.cache_data
def load_dataset():

    df = pd.read_csv(DATASET)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"]
    )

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
        MODELS / "department_occupancy_v3.pkl"
    )

    energy = joblib.load(
        MODELS / "department_energy_v3.pkl"
    )

    with open(
        MODELS / "department_features_v3.json",
        encoding="utf-8"
    ) as file:

        features = json.load(file)["features"]

    return occupancy, energy, features


@st.cache_data
def encode_model(path, modified_time):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


# ==========================================
# GENERATE AI PREDICTIONS
# ==========================================

def predict(df):

    occupancy_model, energy_model, features = (
        load_models()
    )

    result = df.copy()

    result["predicted_occupancy_pct"] = np.clip(
        occupancy_model.predict(result[features]),
        0,
        100
    )

    result["predicted_energy_kwh"] = np.maximum(
        energy_model.predict(result[features]),
        0
    )

    result["predicted_occupants"] = (
        result["predicted_occupancy_pct"]
        / 100
        * result["capacity"]
    ).round().astype(int)

    result["occupancy_status"] = np.select(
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


# ==========================================
# DYNAMIC 3D HEATMAP
# ==========================================

def show_simulation_model(result):

    if not HEATMAP.exists():

        st.warning("Heatmap GLB file not found.")
        return

    encoded = encode_model(
        str(HEATMAP),
        HEATMAP.stat().st_mtime_ns
    )

    values = {
        str(row["floor_id"]):
        float(row["predicted_occupancy_pct"])
        for _, row in result.iterrows()
    }

    html = r"""
    <!DOCTYPE html>
    <html>

    <head>

    <script type="module"
    src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
    </script>

    <style>

    body {
        margin:0;
        background:#080f1e;
        color:#e2e8f0;
        font-family:Arial,sans-serif;
    }

    model-viewer {
        width:100%;
        height:550px;
        background:radial-gradient(
            ellipse at center,
            #23374d,
            #080f1e
        );
        border:1px solid #164e63;
        border-radius:14px;
        box-sizing:border-box;
    }

    button {
        background:#142034;
        color:#22d3ee;
        border:1px solid #164e63;
        padding:10px 16px;
        margin:5px;
        border-radius:8px;
        cursor:pointer;
    }

    .controls {
        text-align:center;
        padding:10px;
    }

    #status {
        text-align:center;
        color:#22d3ee;
        padding:12px;
    }

    </style>

    </head>

    <body>

    <div id="status">
        Loading building simulation...
    </div>

    <model-viewer
        id="building"
        src="data:model/gltf-binary;base64,MODEL_DATA"
        camera-controls
        camera-orbit="45deg 65deg auto"
        environment-image="neutral"
        exposure="1.1"
        shadow-intensity="0.7"
        interaction-prompt="none">
    </model-viewer>

    <div class="controls">

        <button onclick="rotateBuilding()">
            Start / Stop Rotation
        </button>

        <button onclick="setView('45deg 65deg auto')">
            Isometric
        </button>

        <button onclick="setView('0deg 0deg auto')">
            Top
        </button>

        <button onclick="setView('0deg 90deg auto')">
            Front
        </button>

        <button onclick="setView('90deg 90deg auto')">
            Side
        </button>

        <button onclick="toggleHeatmap()">
            Show / Hide Heatmap
        </button>

    </div>

    <script>

    const viewer = document.getElementById("building");

    const status = document.getElementById("status");

    const occupancy = OCCUPANCY_DATA;

    let visible = true;

    function getColor(value) {

        if (value == null)
            return [0.4, 0.4, 0.4];

        if (value < 30)
            return [0.02, 0.8, 0.15];

        if (value < 70)
            return [1.0, 0.65, 0.02];

        return [1.0, 0.03, 0.03];

    }

    function updateColors() {

        if (!viewer.model) return;

        const updated = new Set();

        for (const material of viewer.model.materials) {

            const match = (material.name || "").match(
                /^Heatmap_(F0[1-5])(?:[.]\d+)?$/
            );

            if (!match) continue;

            const floor = match[1];

            const color = getColor(occupancy[floor]);

            material.setAlphaMode("BLEND");

            material.pbrMetallicRoughness
                .setBaseColorFactor([
                    ...color,
                    visible ? 0.65 : 0
                ]);

            if (typeof material.setEmissiveFactor
                === "function") {

                material.setEmissiveFactor(
                    visible
                    ? color.map(v => v * 0.2)
                    : [0, 0, 0]
                );

            }

            updated.add(floor);

        }

        status.textContent =
            "Simulation ready — "
            + updated.size
            + "/5 floor materials updated";

    }

    viewer.addEventListener("load", () => {

        try {

            updateColors();

        } catch (error) {

            status.textContent =
                "Heatmap error: " + error.message;

        }

    });

    viewer.addEventListener("error", () => {

        status.textContent =
            "Unable to load the 3D model.";

    });

    function rotateBuilding() {

        viewer.autoRotate = !viewer.autoRotate;

    }

    function setView(angle) {

        viewer.autoRotate = false;

        viewer.cameraOrbit = angle;

        viewer.jumpCameraToGoal();

    }

    function toggleHeatmap() {

        visible = !visible;

        updateColors();

    }

    setTimeout(() => {

        if (!customElements.get("model-viewer")) {

            status.textContent =
                "Viewer unavailable. Check internet.";

        }

    }, 12000);

    </script>

    </body>
    </html>
    """

    html = html.replace(
        "MODEL_DATA",
        encoded
    ).replace(
        "OCCUPANCY_DATA",
        json.dumps(values)
    )

    components.html(
        html,
        height=720,
        scrolling=False
    )


# ==========================================
# BUILDING SIMULATOR DASHBOARD
# ==========================================

def building_simulator():

    st.header("24-Hour Building Simulation")

    st.caption(
        "AI-powered architectural digital twin"
    )

    required = [
        DATASET,
        MODELS / "department_occupancy_v3.pkl",
        MODELS / "department_energy_v3.pkl",
        MODELS / "department_features_v3.json"
    ]

    for path in required:

        if not path.exists():

            st.error(f"Missing file: {path.name}")
            return

    df = load_dataset()

    st.info(
        "Historical synthetic sensor replay with "
        "15-minute machine learning forecasts."
    )

    # ======================================
    # SIMULATION CONTROLS
    # ======================================

    available_dates = sorted(
        df["timestamp"].dt.date.unique()
    )

    # Default to a weekday in the test period

    default_date = available_dates[
        int(len(available_dates) * 0.9)
    ]

    selected_date = st.date_input(
        "Simulation Date",
        value=default_date,
        min_value=available_dates[0],
        max_value=available_dates[-1]
    )

    daily = df[
        df["timestamp"].dt.date == selected_date
    ].copy()

    if daily.empty:

        st.warning("No sensor data for this date.")
        return

    times = sorted(
        daily["timestamp"].unique()
    )

    selected_time = st.select_slider(

        "Simulation Time",

        options=times,

        value=times[min(52, len(times) - 1)],

        format_func=lambda t:
        pd.Timestamp(t).strftime("%I:%M %p")

    )

    current = daily[
        daily["timestamp"] == selected_time
    ].sort_values("floor_id")

    result = predict(current)

    capacity = int(result["capacity"].sum())

    occupants = int(
        result["predicted_occupants"].sum()
    )

    energy = result[
        "predicted_energy_kwh"
    ].sum()

    weighted_occupancy = (
        (
            result["predicted_occupancy_pct"]
            * result["capacity"]
        ).sum()
        / capacity
    )

    forecast_time = pd.Timestamp(
        selected_time
    ) + pd.Timedelta(minutes=15)

    st.caption(
        f"Forecast for: "
        f"{forecast_time:%d %B %Y, %I:%M %p}"
    )

    # ======================================
    # BUILDING METRICS
    # ======================================

    a, b, c, d = st.columns(4)

    a.metric(
        "Predicted Occupants",
        f"{occupants}/{capacity}"
    )

    b.metric(
        "Building Occupancy",
        f"{weighted_occupancy:.1f}%"
    )

    c.metric(
        "15-Min Energy",
        f"{energy:.2f} kWh"
    )

    d.metric(
        "High Occupancy Floors",
        int(
            (
                result["occupancy_status"] == "HIGH"
            ).sum()
        )
    )

    st.divider()

    # ======================================
    # 3D BUILDING AND FLOOR ANALYTICS
    # ======================================

    left, right = st.columns([3, 1])

    with left:

        st.subheader("Dynamic 3D Heatmap")

        show_simulation_model(result)

        st.markdown(
            ":green[● Low]  |  "
            ":orange[● Medium]  |  "
            ":red[● High]"
        )

    with right:

        st.subheader("Floor Intelligence")

        for _, row in result.sort_values(
            "floor_id",
            ascending=False
        ).iterrows():

            value = row["predicted_occupancy_pct"]

            color = COLORS[row["occupancy_status"]]

            st.markdown(
                f"""
                <div style="
                    background:#142034;
                    border-left:5px solid {color};
                    border-radius:10px;
                    padding:14px;
                    margin-bottom:12px;
                ">

                    <b style="color:#22d3ee;">
                        {row['floor_id']}
                    </b>

                    <div style="color:#e2e8f0;">
                        {row['department']}
                    </div>

                    <div style="
                        color:{color};
                        font-size:26px;
                        font-weight:bold;
                    ">
                        {value:.1f}%
                    </div>

                    <div style="color:{color};">
                        {row['occupancy_status']}
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )

    # ======================================
    # FULL-DAY AI FORECAST
    # ======================================

    st.divider()

    st.subheader("24-Hour Department Forecast")

    full_day = predict(daily)

    fig = px.line(

        full_day.sort_values("forecast_time"),

        x="forecast_time",

        y="predicted_occupancy_pct",

        color="department",

        template="plotly_dark",

        title="Department Occupancy Throughout the Day"

    )

    fig.add_vline(

        x=forecast_time.timestamp() * 1000,

        line_dash="dash",

        line_color="#22d3ee"

    )

    fig.update_yaxes(
        range=[0, 100],
        title="Occupancy (%)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ======================================
    # ENERGY SIMULATION
    # ======================================

    st.subheader("Energy Consumption Simulation")

    hourly_energy = full_day.groupby(
        "forecast_time",
        as_index=False
    )["predicted_energy_kwh"].sum()

    fig = px.area(

        hourly_energy,

        x="forecast_time",

        y="predicted_energy_kwh",

        template="plotly_dark",

        title="Building Energy Demand"

    )

    fig.update_traces(
        line_color="#22d3ee"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.metric(

        "Total Energy Across Available Intervals",

        f"{hourly_energy['predicted_energy_kwh'].sum():.2f} kWh"

    )

    # ======================================
    # ARCHITECTURAL INTELLIGENCE
    # ======================================

    st.divider()

    st.subheader("Intelligent Space Management")

    for _, row in result.iterrows():

        floor = row["floor_id"]

        status = row["occupancy_status"]

        name = row["department"]

        if status == "HIGH":

            st.warning(
                f"{floor} — {name}: "
                "Review space availability, "
                "circulation and ventilation."
            )

        elif status == "LOW":

            st.info(
                f"{floor} — {name}: "
                "Review opportunities to reduce "
                "unnecessary lighting and energy use."
            )

        else:

            st.success(
                f"{floor} — {name}: "
                "Maintain normal operating conditions."
            )

    # ======================================
    # SIMULATION REPORT
    # ======================================

    st.subheader("Simulation Report")

    report = result[[
        "floor_id",
        "department",
        "capacity",
        "predicted_occupants",
        "predicted_occupancy_pct",
        "predicted_energy_kwh",
        "occupancy_status",
        "forecast_time"
    ]]

    st.dataframe(
        report,
        width="stretch",
        hide_index=True
    )

    st.download_button(

        "Download Simulation Report",

        report.to_csv(index=False),

        file_name="ArchTwin_Simulation.csv",

        mime="text/csv"

    )

    st.caption(
        "Synthetic research prototype. "
        "No physical building systems are controlled."
    )
