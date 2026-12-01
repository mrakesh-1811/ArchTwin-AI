
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data/department_building_state_v3.json"

# ==========================================
# ARCHITECTURAL PARAMETERS
# ==========================================

FLOOR_WIDTH = 30
FLOOR_DEPTH = 22
FLOOR_AREA = FLOOR_WIDTH * FLOOR_DEPTH

DEPARTMENTS = {
    "F01": {
        "name": "Reception & Administration",
        "space_per_person": 10,
        "furniture": "Reception desks",
        "color": "#22d3ee"
    },
    "F02": {
        "name": "Cafeteria & Recreation",
        "space_per_person": 4,
        "furniture": "Dining tables",
        "color": "#f59e0b"
    },
    "F03": {
        "name": "Engineering Workspace",
        "space_per_person": 8,
        "furniture": "Workstations",
        "color": "#3b82f6"
    },
    "F04": {
        "name": "AI & Robotics Laboratory",
        "space_per_person": 14,
        "furniture": "Research stations",
        "color": "#a855f7"
    },
    "F05": {
        "name": "Executive Offices",
        "space_per_person": 12,
        "furniture": "Executive desks",
        "color": "#ec4899"
    }
}

# ==========================================
# LOAD PREDICTION DATA
# ==========================================

def load_state():

    if not STATE.exists():
        return None

    return json.loads(
        STATE.read_text(encoding="utf-8")
    )


# ==========================================
# CONCEPTUAL SPACE OPTIMIZATION
# ==========================================

def optimize_space(
    floor_id,
    occupancy,
    capacity,
    circulation_pct,
    growth_pct
):

    config = DEPARTMENTS[floor_id]

    occupants = int(
        np.ceil(capacity * occupancy / 100)
    )

    future_demand = int(
        np.ceil(
            occupants * (1 + growth_pct / 100)
        )
    )

    circulation = (
        FLOOR_AREA * circulation_pct / 100
    )

    service_area = FLOOR_AREA * 0.15

    available_area = (
        FLOOR_AREA
        - circulation
        - service_area
    )

    required_area = (
        future_demand
        * config["space_per_person"]
    )

    allocated_area = min(
        required_area,
        available_area
    )

    flexible_area = max(
        available_area - allocated_area,
        0
    )

    shortfall = max(
        required_area - available_area,
        0
    )

    planning_capacity = int(
        available_area
        / config["space_per_person"]
    )

    return {
        "occupants": occupants,
        "future_demand": future_demand,
        "circulation_area": circulation,
        "service_area": service_area,
        "available_area": available_area,
        "required_area": required_area,
        "allocated_area": allocated_area,
        "flexible_area": flexible_area,
        "shortfall": shortfall,
        "planning_capacity": planning_capacity
    }


# ==========================================
# FLOOR PLAN DRAWING
# ==========================================

def draw_floor_plan(
    floor_id,
    result,
    optimized=True
):

    config = DEPARTMENTS[floor_id]

    fig = go.Figure()

    def rectangle(
        x0, y0, x1, y1,
        color, label=None
    ):

        fig.add_shape(
            type="rect",
            x0=x0,
            y0=y0,
            x1=x1,
            y1=y1,
            fillcolor=color,
            line=dict(
                color="#94a3b8",
                width=1
            )
        )

        if label:

            fig.add_annotation(
                x=(x0 + x1) / 2,
                y=(y0 + y1) / 2,
                text=label,
                showarrow=False,
                font=dict(
                    color="white",
                    size=11
                )
            )

    rectangle(
        0, 0, 30, 22,
        "#111c30"
    )

    service_depth = (
        result["service_area"] / 30
    )

    rectangle(
        0, 0, 30, service_depth,
        "#475569",
        "SERVICE / SUPPORT"
    )

    if optimized:

        circulation_width = (
            result["circulation_area"]
            / (22 - service_depth)
        )

        left = (
            30 - circulation_width
        ) / 2

        right = left + circulation_width

        rectangle(
            left,
            service_depth,
            right,
            22,
            "#166534",
            "CIRCULATION"
        )

        available_width = (
            30 - circulation_width
        )

        usable_depth = 22 - service_depth

        activity_depth = min(
            usable_depth,
            result["allocated_area"]
            / available_width
        )

        top = 22

        bottom = top - activity_depth

        if activity_depth > 0:

            rectangle(
                0, bottom,
                left, top,
                config["color"]
            )

            rectangle(
                right, bottom,
                30, top,
                config["color"]
            )

        if bottom > service_depth:

            rectangle(
                0, service_depth,
                left, bottom,
                "#854d0e",
                "FLEX"
            )

            rectangle(
                right, service_depth,
                30, bottom,
                "#854d0e",
                "FLEX"
            )

        # Symbolic furniture placement

        if floor_id == "F02":

            item_width = 1.8
            item_depth = 1.8

        elif floor_id == "F04":

            item_width = 2.2
            item_depth = 1.5

        else:

            item_width = 1.5
            item_depth = 0.8

        remaining = result["future_demand"]

        for start, end in [
            (0, left),
            (right, 30)
        ]:

            for y in np.arange(
                bottom + 0.8,
                top - item_depth,
                item_depth + 1.5
            ):

                for x in np.arange(
                    start + 0.8,
                    end - item_width,
                    item_width + 1.2
                ):

                    if remaining <= 0:
                        break

                    rectangle(
                        x,
                        y,
                        x + item_width,
                        y + item_depth,
                        "#1e293b"
                    )

                    remaining -= (
                        4 if floor_id == "F02"
                        else 1
                    )

    else:

        rectangle(
            0, service_depth,
            30, 22,
            "#334155"
        )

        count = 0

        for y in np.arange(
            service_depth + 1,
            20,
            3
        ):

            for x in np.arange(
                1, 28, 3
            ):

                if count >= 40:
                    break

                rectangle(
                    x, y,
                    x + 1.8,
                    y + 1.1,
                    config["color"]
                )

                count += 1

    fig.update_layout(
        template="plotly_dark",
        height=500,
        margin=dict(
            l=25, r=25,
            t=50, b=25
        ),
        title=(
            "Proposed Zoning"
            if optimized
            else "Illustrative Reference Layout"
        ),
        plot_bgcolor="#080f1e",
        paper_bgcolor="#080f1e",
        showlegend=False
    )

    fig.update_xaxes(
        range=[-1, 31],
        title="Width (m)",
        showgrid=False,
        constrain="domain"
    )

    fig.update_yaxes(
        range=[-1, 23],
        title="Depth (m)",
        showgrid=False,
        scaleanchor="x",
        scaleratio=1
    )

    return fig


# ==========================================
# RECOMMENDATION ENGINE
# ==========================================

def recommendations(
    floor_id,
    occupancy,
    result
):

    advice = []

    if occupancy >= 70:

        advice.append(
            "Review peak-hour circulation "
            "and available seating."
        )

    elif occupancy < 30:

        advice.append(
            "Consider flexible reuse of "
            "underutilized activity areas."
        )

    else:

        advice.append(
            "Maintain flexible space allocation."
        )

    if result["shortfall"] > 0:

        advice.append(
            "Projected space demand exceeds "
            "the selected planning allowance. "
            "Review scheduling or expansion."
        )

    specific = {
        "F01": [
            "Separate visitor and staff movement.",
            "Provide accessible waiting areas."
        ],
        "F02": [
            "Use modular dining furniture.",
            "Separate food queues from seating."
        ],
        "F03": [
            "Use flexible workstation clusters.",
            "Provide collaboration and quiet zones."
        ],
        "F04": [
            "Separate robotics equipment zones.",
            "Verify equipment safety clearances.",
            "Review dedicated server cooling."
        ],
        "F05": [
            "Provide flexible meeting spaces.",
            "Review acoustic privacy."
        ]
    }

    advice.extend(specific[floor_id])

    return advice


# ==========================================
# STREAMLIT DASHBOARD
# ==========================================

def floor_optimizer():

    st.header(
        "Intelligent Floor Plan Optimization"
    )

    st.caption(
        "Machine Learning x Architectural Space Planning"
    )

    state = load_state()

    if state is None:

        st.error(
            "V3 prediction state not found."
        )

        return

    floors = pd.DataFrame(
        state["floors"]
    )

    selected = st.selectbox(
        "Select Department",
        list(DEPARTMENTS.keys()),
        format_func=lambda x:
            x + " - " + DEPARTMENTS[x]["name"]
    )

    matched = floors[
        floors["floor_id"] == selected
    ]

    if matched.empty:

        st.error("Department data missing.")

        return

    row = matched.iloc[0]

    config = DEPARTMENTS[selected]

    predicted = float(
        row["predicted_occupancy_pct"]
    )

    capacity = int(row["capacity"])

    st.info(
        "Conceptual space-planning prototype. "
        "Not a building-code compliance assessment."
    )

    a, b, c = st.columns(3)

    a.metric(
        "Gross Floor Area",
        "660 m2"
    )

    b.metric(
        "ML Occupancy",
        f"{predicted:.1f}%"
    )

    c.metric(
        "Simulation Capacity",
        capacity
    )

    st.subheader(
        "Optimization Parameters"
    )

    use_ml = st.checkbox(
        "Use ML predicted occupancy",
        value=True
    )

    if use_ml:

        occupancy = predicted

    else:

        occupancy = st.slider(
            "Custom Occupancy (%)",
            0, 100,
            int(round(predicted))
        )

    circulation = st.slider(
        "Circulation Allocation (%)",
        15, 40, 25
    )

    growth = st.slider(
        "Future Occupancy Growth (%)",
        0, 50, 10
    )

    result = optimize_space(
        selected,
        occupancy,
        capacity,
        circulation,
        growth
    )

    st.divider()

    st.subheader(
        "Space Allocation Results"
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Expected Occupants",
        result["occupants"]
    )

    b.metric(
        "Future Demand",
        result["future_demand"]
    )

    c.metric(
        "Planning Capacity",
        result["planning_capacity"]
    )

    d.metric(
        "Flexible Area",
        f"{result['flexible_area']:.1f} m2"
    )

    if result["shortfall"] > 0:

        st.warning(
            f"Estimated space shortfall: "
            f"{result['shortfall']:.1f} m2"
        )

    else:

        st.success(
            "Demand fits within the selected "
            "conceptual space allowances."
        )

    # ======================================
    # FLOOR PLAN COMPARISON
    # ======================================

    st.subheader(
        "Architectural Layout Comparison"
    )

    left, right = st.columns(2)

    with left:

        st.plotly_chart(
            draw_floor_plan(
                selected,
                result,
                optimized=False
            ),
            width="stretch"
        )

    with right:

        st.plotly_chart(
            draw_floor_plan(
                selected,
                result,
                optimized=True
            ),
            width="stretch"
        )

    st.caption(
        "Furniture symbols are illustrative. "
        "Reference layout is not extracted from Blender."
    )

    # ======================================
    # SPACE DISTRIBUTION
    # ======================================

    st.subheader(
        "Optimized Space Distribution"
    )

    labels = [
        "Activity Area",
        "Circulation",
        "Service Area",
        "Flexible Area"
    ]

    values = [
        result["allocated_area"],
        result["circulation_area"],
        result["service_area"],
        result["flexible_area"]
    ]

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker=dict(
                colors=[
                    config["color"],
                    "#22c55e",
                    "#64748b",
                    "#eab308"
                ]
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=400
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ======================================
    # RECOMMENDATIONS
    # ======================================

    st.subheader(
        "Intelligent Design Recommendations"
    )

    advice = recommendations(
        selected,
        occupancy,
        result
    )

    for item in advice:

        st.info(item)

    # ======================================
    # EXPORT OPTIMIZATION REPORT
    # ======================================

    report = {
        "floor_id": selected,
        "department": config["name"],
        "gross_area_m2": FLOOR_AREA,
        "occupancy_pct": occupancy,
        "space_per_person_assumption":
            config["space_per_person"],
        "circulation_pct": circulation,
        "growth_pct": growth,
        "optimization": result,
        "recommendations": advice,
        "data_source": "synthetic",
        "design_status": "conceptual"
    }

    st.download_button(
        "Download Optimization Report",
        json.dumps(report, indent=4),
        file_name=(
            selected + "_Optimization.json"
        ),
        mime="application/json"
    )

    st.caption(
        "Planning allowances are illustrative "
        "assumptions, not statutory requirements. "
        "Professional architectural review is required."
    )

