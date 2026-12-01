
import streamlit as st
import streamlit.components.v1 as components
import json
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MODEL = ROOT / "ArchTwin_Heatmap.glb"
STATE = ROOT / "data" / "department_building_state_v3.json"

DEPARTMENTS = {
    1: "Reception & Administration",
    2: "Cafeteria & Recreation",
    3: "Engineering Workspace",
    4: "AI & Robotics Laboratory",
    5: "Executive Offices"
}


@st.cache_data(show_spinner=False)
def encode_heatmap(path, modified_time):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


def load_occupancy():

    with open(STATE, encoding="utf-8") as file:
        state = json.load(file)

    values = {}

    for floor in range(1, 6):

        values[f"F{floor:02d}"] = None

        for record in state.get("floors", []):

            if (
                str(record.get("floor_number")) == str(floor)
                or str(record.get("floor_id")) == f"F{floor:02d}"
            ):

                value = record.get(
                    "occupancy_pct",
                    record.get("predicted_occupancy_pct")
                )

                try:

                    value = float(value)

                    if math.isfinite(value) and 0 <= value <= 100:

                        values[f"F{floor:02d}"] = value

                except (ValueError, TypeError):
                    pass

    return values


def classify(value):

    if value is None:
        return "UNKNOWN", "#94a3b8"

    if value < 30:
        return "LOW", "#22c55e"

    if value < 70:
        return "MEDIUM", "#eab308"

    return "HIGH", "#ef4444"


def heatmap_viewer():

    st.header("AI Occupancy Heatmap")

    st.caption(
        "Interactive architectural occupancy visualization"
    )

    if not MODEL.exists():

        st.error("ArchTwin_Heatmap.glb not found.")
        return

    if not STATE.exists():

        st.error("building_state.json not found.")
        return

    st.button(
        "Refresh AI Predictions",
        key="refresh_heatmap"
    )

    occupancy = load_occupancy()

    mode = st.radio(
        "Occupancy Data Source",
        [
            "AI Building Predictions",
            "Manual Simulation"
        ],
        horizontal=True
    )

    if mode == "Manual Simulation":

        st.info(
            "Simulation mode does not modify trained ML models."
        )

        columns = st.columns(5)

        for floor in range(1, 6):

            key = f"F{floor:02d}"

            with columns[floor - 1]:

                occupancy[key] = st.slider(
                    key,
                    0,
                    100,
                    int(occupancy[key] or 0),
                    key=f"simulation_{key}"
                )

    left, right = st.columns([3, 1])

    with right:

        st.subheader("Floor Intelligence")

        for floor in range(5, 0, -1):

            key = f"F{floor:02d}"

            value = occupancy[key]

            status, color = classify(value)

            display = (
                f"{value:.1f}%"
                if value is not None
                else "N/A"
            )

            st.markdown(
                f"""
                <div style="
                    background:#142034;
                    border-left:5px solid {color};
                    border-radius:10px;
                    padding:14px;
                    margin-bottom:12px;
                ">
                    <div style="
                        color:#94a3b8;
                        font-size:12px;
                    ">
                        FLOOR {floor:02d}
                    </div>

                    <div style="
                        color:#e2e8f0;
                        font-size:14px;
                    ">
                        {DEPARTMENTS[floor]}
                    </div>

                    <div style="
                        color:{color};
                        font-size:25px;
                        font-weight:bold;
                    ">
                        {display}
                    </div>

                    <div style="color:{color};">
                        {status} OCCUPANCY
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )

    with left:

        encoded = encode_heatmap(
            str(MODEL),
            MODEL.stat().st_mtime_ns
        )

        occupancy_json = json.dumps(occupancy)

        html = """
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
            height:580px;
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
            border-radius:8px;
            margin:4px;
            cursor:pointer;
        }

        button:hover {
            background:#164e63;
        }

        .controls {
            text-align:center;
            padding:12px;
        }

        #status {
            text-align:center;
            color:#22d3ee;
            padding:10px;
        }

        .legend {
            display:flex;
            justify-content:center;
            flex-wrap:wrap;
            gap:20px;
            padding:12px;
            font-size:13px;
        }

        </style>

        </head>

        <body>

        <div id="status">
            Loading occupancy heatmap...
        </div>

        <model-viewer

            id="heatmap"

            src="data:model/gltf-binary;base64,MODEL_DATA"

            camera-controls

            auto-rotate

            rotation-per-second="10deg"

            camera-orbit="45deg 65deg auto"

            exposure="1.1"

            shadow-intensity="0.7"

            environment-image="neutral"

            interaction-prompt="none">

        </model-viewer>

        <div class="legend">

            <span style="color:#22c55e">
                ● LOW
            </span>

            <span style="color:#eab308">
                ● MEDIUM
            </span>

            <span style="color:#ef4444">
                ● HIGH
            </span>

            <span style="color:#94a3b8">
                ● UNKNOWN
            </span>

        </div>

        <div class="controls">

            <button onclick="toggleRotation()">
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

        const viewer = document.getElementById("heatmap");

        const status = document.getElementById("status");

        const occupancy = OCCUPANCY_DATA;

        let heatmapVisible = true;

        function getColor(value) {

            if (value === null) {

                return [0.4, 0.4, 0.4];

            }

            if (value < 30) {

                return [0.02, 0.8, 0.15];

            }

            if (value < 70) {

                return [1.0, 0.65, 0.02];

            }

            return [1.0, 0.03, 0.03];

        }

        function updateHeatmap() {

            if (!viewer.model) return;

            let updated = 0;

            for (const material of viewer.model.materials) {

                const match = (material.name || "").match(
                    /^Heatmap_(F0[1-5])(?:[.]\\d+)?$/
                );

                if (!match) continue;

                const floor = match[1];

                const value = occupancy[floor];

                const color = getColor(value ?? null);

                material.setAlphaMode("BLEND");

                material.pbrMetallicRoughness.setBaseColorFactor([

                    color[0],

                    color[1],

                    color[2],

                    heatmapVisible ? 0.65 : 0.0

                ]);

                material.setEmissiveFactor(

                    heatmapVisible

                    ? color.map(v => v * 0.2)

                    : [0, 0, 0]

                );

                updated++;

            }

            status.textContent =

                updated === 5

                ? "AI occupancy heatmap updated — 5 floors"

                : `Updated ${updated}/5 heatmap materials`;

        }

        viewer.addEventListener("load", () => {

            updateHeatmap();

        });

        viewer.addEventListener("error", () => {

            status.textContent = "Unable to load heatmap model.";

        });

        function toggleRotation() {

            viewer.autoRotate = !viewer.autoRotate;

        }

        function setView(angle) {

            viewer.autoRotate = false;

            viewer.cameraOrbit = angle;

            viewer.jumpCameraToGoal();

        }

        function toggleHeatmap() {

            heatmapVisible = !heatmapVisible;

            updateHeatmap();

        }

        setTimeout(() => {

            if (!customElements.get("model-viewer")) {

                status.textContent =
                    "Viewer unavailable. Check internet connection.";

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

        html = html.replace(
            "OCCUPANCY_DATA",
            occupancy_json
        )

        components.html(
            html,
            height=800,
            scrolling=False
        )

    st.divider()

    st.caption(
        "Occupancy colors represent floor-level synthetic "
        "predictions, not individual occupant locations."
    )
