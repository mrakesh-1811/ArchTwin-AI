
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data" / "department_building_state_v3.json"

METRICS = ROOT / "models" / "department_metrics_v3.json"

ENGINE = ROOT / "department_ai_engine.py"


def department_dashboard():

    st.header("ArchTwin AI V3")

    st.caption(
        "Department-Specific Architectural Intelligence"
    )

    if st.button("Generate New AI Predictions"):

        with st.spinner("Running AI prediction engine..."):

            result = subprocess.run(
                [sys.executable, str(ENGINE)],
                cwd=str(ROOT),
                capture_output=True,
                text=True
            )

        if result.returncode == 0:

            st.success("AI predictions updated.")

        else:

            st.error("Prediction engine failed.")

            st.code(result.stderr)

    if not STATE.exists():

        st.error("V3 prediction state not found.")

        return

    with open(STATE, encoding="utf-8") as file:

        state = json.load(file)

    building = state["building"]

    floors = pd.DataFrame(state["floors"])

    st.caption(
        f"Simulation timestamp: "
        f"{state['simulation_timestamp']}"
    )

    st.info(
        "Research prototype using synthetic sensor data."
    )

    # ======================================
    # BUILDING METRICS
    # ======================================

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Departments",
        building["total_floors"]
    )

    b.metric(
        "Simulated Capacity",
        building["total_capacity"]
    )

    c.metric(
        "Predicted Occupants",
        building["predicted_total_occupants"]
    )

    d.metric(
        "Predicted Occupancy",
        f"{building['average_occupancy_pct']:.1f}%"
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "15-Minute Energy Forecast",
        f"{building['predicted_total_energy_kwh']:.2f} kWh"
    )

    b.metric(
        "Low Occupancy",
        building["low_occupancy_floors"]
    )

    c.metric(
        "Medium Occupancy",
        building["medium_occupancy_floors"]
    )

    d.metric(
        "High Occupancy",
        building["high_occupancy_floors"]
    )

    st.divider()

    # ======================================
    # DEPARTMENT INTELLIGENCE
    # ======================================

    st.subheader("Department Occupancy Intelligence")

    for _, floor in floors.iterrows():

        occupancy = floor["predicted_occupancy_pct"]

        color = floor["heatmap_color"]

        st.markdown(
            f"""
            <div style="
                background:#142034;
                border-left:5px solid {color};
                border-radius:12px;
                padding:18px;
                margin-bottom:10px;
            ">

                <div style="
                    color:#22d3ee;
                    font-size:18px;
                    font-weight:bold;
                ">
                    {floor['floor_id']} —
                    {floor['department']}
                </div>

                <div style="
                    color:{color};
                    font-size:30px;
                    font-weight:bold;
                    margin-top:8px;
                ">
                    {occupancy:.1f}%
                </div>

                <div style="color:#cbd5e1;">
                    {floor['occupancy_status']} OCCUPANCY
                    |
                    {floor['predicted_occupants']}
                    / {floor['capacity']} occupants
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.progress(
            max(0.0, min(occupancy / 100, 1.0))
        )

    st.divider()

    # ======================================
    # OCCUPANCY AND ENERGY CHARTS
    # ======================================

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            floors,
            x="floor_id",
            y="predicted_occupancy_pct",
            color="occupancy_status",
            color_discrete_map={
                "LOW": "#22c55e",
                "MEDIUM": "#eab308",
                "HIGH": "#ef4444"
            },
            hover_data=["department"],
            title="Department Occupancy Forecast",
            template="plotly_dark"
        )

        fig.update_yaxes(
            range=[0, 100],
            title="Occupancy (%)"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        fig = px.bar(
            floors,
            x="floor_id",
            y="predicted_energy_kwh",
            color="floor_id",
            hover_data=["department"],
            title="15-Minute Energy Forecast",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    # ======================================
    # ENVIRONMENTAL INTELLIGENCE
    # ======================================

    st.subheader("Environmental Intelligence")

    a, b, c = st.columns(3)

    parameters = [
        ("temperature_c", "Temperature (°C)"),
        ("co2_ppm", "CO₂ (ppm)"),
        ("hvac_load_pct", "HVAC Load (%)")
    ]

    for column, parameter in zip(
        [a, b, c],
        parameters
    ):

        field, title = parameter

        with column:

            fig = px.bar(
                floors,
                x="floor_id",
                y=field,
                color="floor_id",
                title=title,
                template="plotly_dark"
            )

            fig.update_layout(
                showlegend=False
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

    st.divider()

    # ======================================
    # ARCHITECTURAL RECOMMENDATIONS
    # ======================================

    st.subheader(
        "Intelligent Architectural Recommendations"
    )

    selected = st.selectbox(
        "Select Department",
        floors["department"].tolist()
    )

    floor = floors[
        floors["department"] == selected
    ].iloc[0]

    a, b, c = st.columns(3)

    a.metric(
        "Predicted Occupancy",
        f"{floor['predicted_occupancy_pct']:.1f}%"
    )

    b.metric(
        "Temperature",
        f"{floor['temperature_c']:.1f} °C"
    )

    c.metric(
        "CO₂",
        f"{floor['co2_ppm']:.0f} ppm"
    )

    for advice in floor["recommendations"]:

        st.info(advice)

    st.caption(
        "Recommendations are rule-based and require "
        "professional review before real-world implementation."
    )

    # ======================================
    # MODEL PERFORMANCE
    # ======================================

    st.divider()

    st.subheader("V3 Machine Learning Performance")

    if METRICS.exists():

        with open(
            METRICS,
            encoding="utf-8"
        ) as file:

            metrics = json.load(file)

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

        for name in ["occupancy", "energy"]:

            model = metrics[name]

            results.append({

                "Model": name.title(),

                "R2": model["R2"],

                "MAE": model["MAE"],

                "RMSE": model["RMSE"],

                "Baseline MAE": model["baseline"]["MAE"]

            })

        st.dataframe(
            pd.DataFrame(results),
            width="stretch",
            hide_index=True
        )

        performance = []

        for name in ["occupancy", "energy"]:

            for floor_id, values in metrics[name][
                "department_metrics"
            ].items():

                performance.append({

                    "Floor": floor_id,

                    "Model": name.title(),

                    "R2": values["R2"]

                })

        fig = px.bar(
            pd.DataFrame(performance),
            x="Floor",
            y="R2",
            color="Model",
            barmode="group",
            template="plotly_dark",
            title="Department-Level Model Performance"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:

        st.warning(
            "V3 model metrics not found."
        )

    # ======================================
    # DOWNLOAD REPORT
    # ======================================

    st.divider()

    st.subheader("Department Prediction Report")

    st.dataframe(
        floors.drop(
            columns=["recommendations"],
            errors="ignore"
        ),
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download AI Prediction Report",
        floors.to_csv(index=False),
        file_name="ArchTwin_V3_Predictions.csv",
        mime="text/csv"
    )

    st.caption(
        "ArchTwin AI V3 | AI × Architecture"
    )
