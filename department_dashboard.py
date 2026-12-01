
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
