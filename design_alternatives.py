
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import math

from pathlib import Path

from floor_optimizer import (
    optimize_space,
    draw_floor_plan,
    recommendations,
    DEPARTMENTS
)

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data/department_building_state_v3.json"

DATA = ROOT / "data/department_sensor_data_v3.csv"

STRATEGIES = {
    "A": {
        "name": "Capacity First",
        "circulation": 20,
        "growth": 20,
        "color": "#22D3EE"
    },
    "B": {
        "name": "Energy Conscious",
        "circulation": 25,
        "growth": 5,
        "color": "#22C55E"
    },
    "C": {
        "name": "Balanced Architecture",
        "circulation": 30,
        "growth": 10,
        "color": "#A855F7"
    }
}


@st.cache_data
def load_history(path, modified):

    return pd.read_csv(path)


def historical_demand(fid, capacity, current):

    if not DATA.exists():
        return current, current, False

    df = load_history(
        str(DATA),
        DATA.stat().st_mtime_ns
    )

    if "floor_id" not in df.columns:
        return current, current, False

    rows = df[
        df["floor_id"].astype(str) == fid
    ]

    if rows.empty:
        return current, current, False

    for column in [
        "occupancy_pct",
        "occupancy_percentage",
        "occupancy_percent",
        "actual_occupancy_pct"
    ]:

        if column in rows.columns:

            values = pd.to_numeric(
                rows[column],
                errors="coerce"
            ).dropna().clip(0, 100)

            if not values.empty:

                return (
                    float(values.median()),
                    float(values.quantile(0.95)),
                    True
                )

    for column in [
        "occupants",
        "occupant_count",
        "actual_occupants"
    ]:

        if column in rows.columns and capacity > 0:

            values = pd.to_numeric(
                rows[column],
                errors="coerce"
            ).dropna()

            values = (
                values / capacity * 100
            ).clip(0, 100)

            if not values.empty:

                return (
                    float(values.median()),
                    float(values.quantile(0.95)),
                    True
                )

    return current, current, False


def evaluate_design(
    fid,
    occupancy,
    capacity,
    strategy,
    common_demand
):

    result = optimize_space(
        fid,
        occupancy,
        capacity,
        strategy["circulation"],
        strategy["growth"]
    )

    planned_seats = min(
        result["future_demand"],
        result["planning_capacity"]
    )

    capacity_score = min(
        100,
        planned_seats
        / max(common_demand, 1)
        * 100
    )

    circulation_score = min(
        100,
        strategy["circulation"] / 30 * 100
    )

    compactness_score = max(
        0,
        100 * (
            1 - result["allocated_area"] / 660
        )
    )

    flexibility_score = min(
        100,
        result["flexible_area"] / 198 * 100
    )

    scores = {
        "Capacity": capacity_score,
        "Circulation": circulation_score,
        "Compactness": compactness_score,
        "Flexibility": flexibility_score
    }

    return result, scores, planned_seats


def design_alternatives():

    st.header(
        "Intelligent Architectural Design Alternatives"
    )

    st.caption(
        "ARCHTWIN AI V3.8 | "
        "Multi-Criteria Architectural Decision Support"
    )

    if not STATE.exists():

        st.error("Department prediction state missing.")
        return

    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    fid = st.selectbox(
        "Select Department",
        list(DEPARTMENTS),
        format_func=lambda x:
            f"{x} — {DEPARTMENTS[x]['name']}"
    )

    row = next(
        (
            item for item in state["floors"]
            if item["floor_id"] == fid
        ),
        None
    )

    if row is None:

        st.error("Department data unavailable.")
        return

    capacity = int(row["capacity"])

    current = float(
        row["predicted_occupancy_pct"]
    )

    typical, peak, historical = historical_demand(
        fid,
        capacity,
        current
    )

    if not historical:

        st.warning(
            "Historical occupancy column unavailable. "
            "Using current prediction as a fallback. "
            "This is not a historical peak estimate."
        )

    a, b, c = st.columns(3)

    a.metric(
        "Current ML Occupancy",
        f"{current:.1f}%"
    )

    b.metric(
        "Typical Occupancy" if historical else "Fallback",
        f"{typical:.1f}%"
    )

    c.metric(
        "95th Percentile" if historical else "Fallback",
        f"{peak:.1f}%"
    )

    st.subheader("Planning Scenario")

    basis = st.radio(
        "Occupancy basis",
        [
            "95th-percentile demand",
            "Typical demand",
            "Current prediction",
            "Custom scenario"
        ]
    )

    if basis == "95th-percentile demand":

        occupancy = peak

    elif basis == "Typical demand":

        occupancy = typical

    elif basis == "Current prediction":

        occupancy = current

    else:

        occupancy = st.slider(
            "Custom occupancy (%)",
            0, 100, 80
        )

    common_demand = math.ceil(
        math.ceil(capacity * occupancy / 100)
        * 1.10
    )

    st.caption(
        f"Common comparison target: "
        f"{common_demand} occupants "
        f"with 10% future growth."
    )

    st.subheader("Design Priorities")

    a, b = st.columns(2)

    with a:

        capacity_weight = st.slider(
            "Capacity importance",
            0, 100, 40
        )

        circulation_weight = st.slider(
            "Circulation importance",
            0, 100, 25
        )

    with b:

        compactness_weight = st.slider(
            "Compactness importance",
            0, 100, 20
        )

        flexibility_weight = st.slider(
            "Flexibility importance",
            0, 100, 15
        )

    weights = {
        "Capacity": capacity_weight,
        "Circulation": circulation_weight,
        "Compactness": compactness_weight,
        "Flexibility": flexibility_weight
    }

    total_weight = sum(weights.values())

    if total_weight == 0:

        st.warning(
            "Select at least one nonzero priority."
        )

        return

    designs = {}

    for key, strategy in STRATEGIES.items():

        result, scores, seats = evaluate_design(
            fid,
            occupancy,
            capacity,
            strategy,
            common_demand
        )

        final_score = sum(
            scores[name] * weights[name]
            for name in weights
        ) / total_weight

        designs[key] = {
            "strategy": strategy,
            "result": result,
            "scores": scores,
            "planned_seats": seats,
            "final_score": final_score
        }

    feasible = {
        key: value
        for key, value in designs.items()
        if value["planned_seats"] >= common_demand
    }

    pool = feasible if feasible else designs

    best = max(
        pool,
        key=lambda key:
            pool[key]["final_score"]
    )

    st.divider()

    st.subheader("Recommended Strategy")

    winner = designs[best]

    if feasible:

        st.success(
            winner["strategy"]["name"]
            + " — meets the common planning target."
        )

    else:

        st.warning(
            "No strategy meets the common demand target. "
            "Highest-scoring compromise: "
            + winner["strategy"]["name"]
        )

    st.metric(
        "Weighted Planning Score",
        f"{winner['final_score']:.1f}/100"
    )

    st.subheader("Design Alternatives")

    columns = st.columns(3)

    for column, (key, design) in zip(
        columns,
        designs.items()
    ):

        result = design["result"]

        with column:

            st.markdown(
                f"### Design {key}"
            )

            st.write(
                design["strategy"]["name"]
            )

            st.metric(
                "Planning Score",
                f"{design['final_score']:.1f}"
            )

            st.metric(
                "Planned Seats",
                design["planned_seats"]
            )

            st.metric(
                "Flexible Area",
                f"{result['flexible_area']:.1f} m²"
            )

            st.plotly_chart(
                draw_floor_plan(
                    fid,
                    result,
                    optimized=True
                ),
                width="stretch",
                key=f"alternative_{key}"
            )

    st.subheader("Multi-Criteria Comparison")

    fig = go.Figure()

    for key, design in designs.items():

        labels = list(design["scores"])
        values = list(design["scores"].values())

        fig.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=labels + [labels[0]],
                fill="toself",
                name=design["strategy"]["name"],
                opacity=0.65,
                line=dict(
                    color=design["strategy"]["color"]
                )
            )
        )

    fig.update_layout(
        template="plotly_dark",
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        height=480
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    table = []

    for key, design in designs.items():

        result = design["result"]

        table.append({
            "Design": key,
            "Strategy": design["strategy"]["name"],
            "Score": round(design["final_score"], 2),
            "Planned seats": design["planned_seats"],
            "Circulation m²": result["circulation_area"],
            "Activity m²": result["allocated_area"],
            "Flexible m²": result["flexible_area"],
            "Demand gap": max(
                0,
                common_demand - design["planned_seats"]
            )
        })

    st.dataframe(
        pd.DataFrame(table),
        width="stretch",
        hide_index=True
    )

    st.subheader("Architectural Recommendations")

    for advice in recommendations(
        fid,
        occupancy,
        winner["result"]
    ):

        st.info(advice)

    st.subheader("Export Design Alternative")

    selected = st.selectbox(
        "Choose strategy for Blender generation",
        list(designs),
        index=list(designs).index(best),
        format_func=lambda key:
            designs[key]["strategy"]["name"]
    )

    chosen = designs[selected]

    report = {
        "floor_id": fid,
        "department": DEPARTMENTS[fid]["name"],
        "gross_area_m2": 660,
        "occupancy_pct": occupancy,
        "space_per_person_assumption":
            DEPARTMENTS[fid]["space_per_person"],
        "circulation_pct":
            chosen["strategy"]["circulation"],
        "growth_pct":
            chosen["strategy"]["growth"],
        "optimization": chosen["result"],
        "recommendations": recommendations(
            fid,
            occupancy,
            chosen["result"]
        ),
        "strategy": chosen["strategy"]["name"],
        "planning_score": chosen["final_score"],
        "data_source": "synthetic",
        "occupancy_basis": basis,
        "historical_data_available": historical,
        "design_status": "conceptual"
    }

    st.download_button(
        "Download Selected Design Report",
        json.dumps(report, indent=4),
        file_name=f"{fid}_Optimization.json",
        mime="application/json"
    )

    st.caption(
        "Scores are heuristic planning indicators. "
        "Compactness is not measured energy efficiency. "
        "Planned seats are not verified Blender seating. "
        "Professional architectural review is required."
    )

