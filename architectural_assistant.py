
import streamlit as st
import pandas as pd
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data" / "department_building_state_v3.json"

METRICS = ROOT / "models" / "department_metrics_v3.json"


# ==========================================
# ARCHITECTURAL KNOWLEDGE BASE
# ==========================================

ARCHITECTURE = {

    "F01": {
        "name": "Reception & Administration",
        "suggestions": [
            "Separate visitor and employee circulation.",
            "Provide flexible waiting-area seating.",
            "Maintain accessible entrance routes.",
            "Review reception queue management."
        ]
    },

    "F02": {
        "name": "Cafeteria & Recreation",
        "suggestions": [
            "Use modular dining furniture.",
            "Separate food service and seating circulation.",
            "Review peak-hour seating demand.",
            "Maintain appropriate kitchen ventilation."
        ]
    },

    "F03": {
        "name": "Engineering Workspace",
        "suggestions": [
            "Introduce flexible workstation layouts.",
            "Provide dedicated collaboration spaces.",
            "Improve daylight utilization.",
            "Review acoustic privacy and circulation."
        ]
    },

    "F04": {
        "name": "AI & Robotics Laboratory",
        "suggestions": [
            "Separate robotics and research workstations.",
            "Review dedicated server cooling.",
            "Provide safe equipment clearance.",
            "Separate high-heat equipment zones."
        ]
    },

    "F05": {
        "name": "Executive Offices",
        "suggestions": [
            "Review meeting-room utilization.",
            "Introduce flexible conference spaces.",
            "Improve acoustic privacy.",
            "Review daylight and glare control."
        ]
    }
}


# ==========================================
# LOAD BUILDING INTELLIGENCE
# ==========================================

def load_state():

    if not STATE.exists():

        return None

    return json.loads(
        STATE.read_text(encoding="utf-8")
    )


def load_metrics():

    if not METRICS.exists():

        return None

    return json.loads(
        METRICS.read_text(encoding="utf-8")
    )


# ==========================================
# IDENTIFY DEPARTMENT
# ==========================================

def identify_floor(question, floors):

    aliases = {

        "F01": [
            "f01", "floor 1", "reception",
            "administration"
        ],

        "F02": [
            "f02", "floor 2", "cafeteria",
            "canteen", "recreation"
        ],

        "F03": [
            "f03", "floor 3", "engineering",
            "workspace"
        ],

        "F04": [
            "f04", "floor 4", "robotics",
            "laboratory", "lab", "server"
        ],

        "F05": [
            "f05", "floor 5", "executive",
            "conference", "boardroom"
        ]
    }

    for floor_id, words in aliases.items():

        for word in words:

            if re.search(
                r"\b" + re.escape(word) + r"\b",
                question
            ):

                selected = floors[
                    floors["floor_id"] == floor_id
                ]

                if not selected.empty:

                    return selected.iloc[0]

    return None


# ==========================================
# OCCUPANCY ANALYSIS
# ==========================================

def occupancy_analysis(floors):

    ranked = floors.sort_values(
        "predicted_occupancy_pct",
        ascending=False
    )

    highest = ranked.iloc[0]

    lowest = ranked.iloc[-1]

    response = "### Occupancy Intelligence\n\n"

    for _, row in ranked.iterrows():

        response += (
            f"- **{row['floor_id']} — "
            f"{row['department']}**: "
            f"{row['predicted_occupancy_pct']:.1f}% "
            f"({row['occupancy_status']})\n"
        )

    response += (
        f"\n**Highest predicted occupancy:** "
        f"{highest['department']} — "
        f"{highest['predicted_occupancy_pct']:.1f}%.\n\n"

        f"**Lowest predicted occupancy:** "
        f"{lowest['department']} — "
        f"{lowest['predicted_occupancy_pct']:.1f}%.\n\n"

        "### Recommendations\n\n"

        "- Review circulation in highly occupied areas.\n"
        "- Consider flexible use of underutilized spaces.\n"
        "- Review department scheduling.\n"
        "- Verify ventilation and safe occupancy limits.\n"
    )

    return response


# ==========================================
# ENERGY ANALYSIS
# ==========================================

def energy_analysis(floors):

    ranked = floors.sort_values(
        "predicted_energy_kwh",
        ascending=False
    )

    total = ranked[
        "predicted_energy_kwh"
    ].sum()

    response = (
        "### Energy Intelligence\n\n"

        f"**Total predicted 15-minute energy:** "
        f"{total:.2f} kWh\n\n"
    )

    for _, row in ranked.iterrows():

        energy = row["predicted_energy_kwh"]

        share = (
            energy / total * 100
            if total > 0 else 0
        )

        response += (
            f"- **{row['department']}**: "
            f"{energy:.2f} kWh "
            f"({share:.1f}% of total)\n"
        )

    response += (
        "\n### Energy Optimization Suggestions\n\n"

        "- Review lighting in unoccupied zones.\n"
        "- Use occupancy-based lighting schedules.\n"
        "- Review equipment standby consumption.\n"
        "- Optimize HVAC schedules without "
        "compromising ventilation.\n"
        "- Consider daylight-responsive lighting.\n\n"

        "Actual savings require engineering "
        "analysis and real sensor measurements."
    )

    return response


# ==========================================
# HVAC ANALYSIS
# ==========================================

def hvac_analysis(floors):

    response = "### HVAC & Environmental Intelligence\n\n"

    for _, row in floors.iterrows():

        response += (
            f"**{row['floor_id']} — "
            f"{row['department']}**\n\n"

            f"- Temperature: "
            f"{row['temperature_c']:.1f} C\n"

            f"- CO2: "
            f"{row['co2_ppm']:.0f} ppm\n"

            f"- HVAC load: "
            f"{row['hvac_load_pct']:.1f}%\n\n"
        )

        if row["co2_ppm"] > 1000:

            response += (
                "Elevated simulated CO2: "
                "review ventilation conditions.\n\n"
            )

        if row["hvac_load_pct"] > 85:

            response += (
                "High simulated HVAC load: "
                "review cooling demand.\n\n"
            )

    response += (
        "These are screening observations, "
        "not confirmed equipment faults."
    )

    return response


# ==========================================
# DEPARTMENT ANALYSIS
# ==========================================

def department_analysis(row):

    floor_id = row["floor_id"]

    response = (
        f"### {row['department']}\n\n"

        f"- Floor: {floor_id}\n"

        f"- Simulated capacity: "
        f"{row['capacity']}\n"

        f"- Predicted occupants: "
        f"{row['predicted_occupants']}\n"

        f"- Predicted occupancy: "
        f"{row['predicted_occupancy_pct']:.1f}%\n"

        f"- Occupancy status: "
        f"{row['occupancy_status']}\n"

        f"- Energy forecast: "
        f"{row['predicted_energy_kwh']:.2f} kWh\n"

        f"- Temperature: "
        f"{row['temperature_c']:.1f} C\n"

        f"- CO2: "
        f"{row['co2_ppm']:.0f} ppm\n\n"

        "### Architectural Recommendations\n\n"
    )

    knowledge = ARCHITECTURE.get(
        floor_id, {}
    )

    suggestions = knowledge.get(
        "suggestions", []
    )

    for suggestion in suggestions:

        response += f"- {suggestion}\n"

    response += "\n### Operational Recommendations\n\n"

    for advice in row.get(
        "recommendations", []
    ):

        response += f"- {advice}\n"

    return response


# ==========================================
# ARCHITECTURAL ANALYSIS
# ==========================================

def architecture_analysis(floors):

    response = (
        "### Architectural Improvement Plan\n\n"
    )

    for _, row in floors.iterrows():

        floor_id = row["floor_id"]

        knowledge = ARCHITECTURE.get(
            floor_id, {}
        )

        response += (
            f"**{floor_id} — "
            f"{row['department']}**\n\n"
        )

        for suggestion in knowledge.get(
            "suggestions", []
        ):

            response += f"- {suggestion}\n"

        response += "\n"

    response += (
        "All proposals require verification of "
        "dimensions, accessibility, fire safety "
        "and applicable building regulations."
    )

    return response


# ==========================================
# MODEL PERFORMANCE
# ==========================================

def model_analysis():

    metrics = load_metrics()

    if metrics is None:

        return "Model performance file not found."

    response = (
        "### Machine Learning Performance\n\n"
    )

    for name in ["occupancy", "energy"]:

        model = metrics[name]

        response += (
            f"**{name.title()} Prediction Model**\n\n"

            f"- R2: {model['R2']:.4f}\n"

            f"- MAE: {model['MAE']:.4f}\n"

            f"- RMSE: {model['RMSE']:.4f}\n"

            f"- Baseline MAE: "
            f"{model['baseline']['MAE']:.4f}\n\n"
        )

        if model["MAE"] < model["baseline"]["MAE"]:

            response += (
                "The model outperforms the "
                "persistence baseline on test MAE.\n\n"
            )

        else:

            response += (
                "The model does not outperform "
                "the persistence baseline on test MAE.\n\n"
            )

    response += (
        "These results are based on synthetic data "
        "and do not establish real-world accuracy."
    )

    return response


# ==========================================
# BUILDING SUMMARY
# ==========================================

def building_summary(state):

    b = state["building"]

    return (
        "### Building Intelligence Summary\n\n"

        f"- Total floors: {b['total_floors']}\n"

        f"- Simulated capacity: "
        f"{b['total_capacity']}\n"

        f"- Predicted occupants: "
        f"{b['predicted_total_occupants']}\n"

        f"- Building occupancy: "
        f"{b['average_occupancy_pct']:.1f}%\n"

        f"- Predicted 15-minute energy: "
        f"{b['predicted_total_energy_kwh']:.2f} kWh\n"

        f"- Low occupancy floors: "
        f"{b['low_occupancy_floors']}\n"

        f"- Medium occupancy floors: "
        f"{b['medium_occupancy_floors']}\n"

        f"- High occupancy floors: "
        f"{b['high_occupancy_floors']}\n\n"

        "Data source: synthetic building simulation."
    )


# ==========================================
# QUESTION ANSWERING ENGINE
# ==========================================

def answer_question(question, state):

    q = question.lower().strip()

    floors = pd.DataFrame(state["floors"])

    selected = identify_floor(q, floors)

    if selected is not None:

        return department_analysis(selected)

    if any(word in q for word in [

        "model", "accuracy", "machine learning",
        "r2", "mae", "rmse", "performance"

    ]):

        return model_analysis()

    if any(word in q for word in [

        "energy", "electricity", "power",
        "consumption", "saving"

    ]):

        return energy_analysis(floors)

    if any(word in q for word in [

        "hvac", "temperature", "ventilation",
        "co2", "cooling", "humidity"

    ]):

        return hvac_analysis(floors)

    if any(word in q for word in [

        "architecture", "architectural",
        "design", "furniture", "layout",
        "improvement", "space management"

    ]):

        return architecture_analysis(floors)

    if any(word in q for word in [

        "occupancy", "crowded", "overcrowded",
        "busy", "people", "utilization"

    ]):

        return occupancy_analysis(floors)

    if any(word in q for word in [

        "summary", "overview", "building",
        "capacity", "status"

    ]):

        return building_summary(state)

    return (
        "I can analyze your ArchTwin building data.\n\n"

        "Try asking about:\n\n"

        "- Occupancy predictions\n"
        "- Energy consumption\n"
        "- HVAC conditions\n"
        "- Architectural improvements\n"
        "- Individual departments\n"
        "- Machine learning performance\n"
        "- Building summary\n\n"

        "I am a local rule-based assistant, "
        "not a general-purpose language model."
    )


# ==========================================
# STREAMLIT ASSISTANT INTERFACE
# ==========================================

def architectural_assistant():

    st.header("ArchTwin AI Architectural Assistant")

    st.caption(
        "Architecture x Machine Learning "
        "| Local Building Intelligence"
    )

    state = load_state()

    if state is None:

        st.error(
            "V3 prediction state not found. "
            "Run department_ai_engine.py first."
        )

        return

    st.info(
        "Local rule-based assistant powered by "
        "your trained ML prediction outputs."
    )

    st.caption(
        "Sensor simulation timestamp: "
        + state["simulation_timestamp"]
    )

    building = state["building"]

    a, b, c = st.columns(3)

    a.metric(
        "Predicted Occupancy",
        f"{building['average_occupancy_pct']:.1f}%"
    )

    b.metric(
        "15-Min Energy",
        f"{building['predicted_total_energy_kwh']:.2f} kWh"
    )

    c.metric(
        "Departments",
        building["total_floors"]
    )

    if "architecture_chat" not in st.session_state:

        st.session_state.architecture_chat = [

            {
                "role": "assistant",

                "content": (
                    "Hello! I am your ArchTwin "
                    "Architectural Assistant. "
                    "Ask me about your building's "
                    "occupancy, energy, HVAC or "
                    "architectural improvements."
                )
            }
        ]

    st.divider()

    st.subheader("Suggested Questions")

    questions = [

        "Which floor is overcrowded?",

        "How can I reduce energy consumption?",

        "Suggest architectural improvements",

        "Analyze HVAC conditions",

        "Analyze the AI and Robotics Laboratory",

        "Give me a building summary",

        "Show machine learning performance"
    ]

    selected = st.selectbox(
        "Choose a question",
        questions
    )

    left, right = st.columns(2)

    ask = left.button(
        "Ask ArchTwin",
        width="stretch"
    )

    if right.button(
        "Clear Conversation",
        width="stretch"
    ):

        st.session_state.architecture_chat = []

        st.rerun()

    prompt = st.chat_input(
        "Ask about your building..."
    )

    question = prompt or (
        selected if ask else None
    )

    if question:

        st.session_state.architecture_chat.append({

            "role": "user",

            "content": question
        })

        response = answer_question(
            question, state
        )

        st.session_state.architecture_chat.append({

            "role": "assistant",

            "content": response
        })

    for message in st.session_state.architecture_chat:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    conversation = "\n\n".join(

        message["role"].upper()
        + ":\n"
        + message["content"]

        for message in
        st.session_state.architecture_chat
    )

    st.download_button(

        "Download Conversation",

        conversation,

        file_name="ArchTwin_AI_Conversation.md",

        mime="text/markdown"
    )

    st.caption(
        "Synthetic research prototype. "
        "Architectural recommendations require "
        "professional review."
    )
