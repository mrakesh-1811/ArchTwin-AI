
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
