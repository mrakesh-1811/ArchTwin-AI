
import streamlit as st
import pandas as pd
import json
import io

from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import HorizontalBarChart

ROOT = Path(__file__).resolve().parent

STATE = ROOT / "data/department_building_state_v3.json"

METRICS = ROOT / "models/department_metrics_v3.json"

OPTIMIZATION = ROOT / "optimization/F03_Optimization.json"

NAVY = colors.HexColor("#0F172A")
CYAN = colors.HexColor("#0891B2")
GRAY = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F1F5F9")


# ==========================================
# LOAD PROJECT DATA
# ==========================================

def load_json(path):

    if not path.exists():
        return None

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def number(value, decimals=1):

    try:
        return f"{float(value):,.{decimals}f}"
    except (ValueError, TypeError):
        return "Unavailable"


# ==========================================
# PROFESSIONAL PDF STYLING
# ==========================================

def page_design(canvas, doc):

    width, height = A4

    canvas.setFillColor(NAVY)

    canvas.rect(
        0, height - 65,
        width, 65,
        fill=1, stroke=0
    )

    canvas.setFillColor(colors.white)

    canvas.setFont("Helvetica-Bold", 20)

    canvas.drawString(
        40, height - 30,
        "ARCHTWIN AI"
    )

    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        40, height - 47,
        "ARCHITECTURE / MACHINE LEARNING / DIGITAL TWIN"
    )

    canvas.setStrokeColor(CYAN)

    canvas.line(
        40, 45,
        width - 40, 45
    )

    canvas.setFillColor(GRAY)

    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        40, 30,
        "ArchTwin AI | Synthetic Research Prototype"
    )

    canvas.drawRightString(
        width - 40, 30,
        f"Page {doc.page}"
    )


def styled_table(data, widths):

    table = Table(
        data,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), NAVY),

        ("TEXTCOLOR", (0, 0), (-1, 0),
         colors.white),

        ("FONTNAME", (0, 0), (-1, 0),
         "Helvetica-Bold"),

        ("FONTNAME", (0, 1), (-1, -1),
         "Helvetica"),

        ("FONTSIZE", (0, 0), (-1, -1), 9),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, LIGHT]),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

        ("TOPPADDING", (0, 0), (-1, -1), 9),

        ("LINEBELOW", (0, 0), (-1, 0), 1, CYAN),

    ]))

    return table


# ==========================================
# OCCUPANCY CHART
# ==========================================

def occupancy_chart(floors):

    drawing = Drawing(480, 190)

    chart = HorizontalBarChart()

    chart.x = 55
    chart.y = 30
    chart.width = 380
    chart.height = 145

    chart.data = [[
        float(row.get("predicted_occupancy_pct", 0))
        for row in floors
    ]]

    chart.categoryAxis.categoryNames = [
        str(row.get("floor_id", "Unknown"))
        for row in floors
    ]

    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 100
    chart.valueAxis.valueStep = 20

    chart.bars[0].fillColor = CYAN

    chart.barWidth = 12

    drawing.add(chart)

    return drawing


# ==========================================
# GENERATE COMPLETE PDF
# ==========================================

def generate_pdf():

    state = load_json(STATE)

    if not state:
        raise FileNotFoundError(
            "V3 prediction state is missing."
        )

    metrics = load_json(METRICS)

    optimization = load_json(OPTIMIZATION)

    floors = state.get("floors", [])

    if not floors:
        raise ValueError("No department data available.")

    building = state.get("building", {})

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=40,
        leftMargin=40,
        topMargin=90,
        bottomMargin=65,

        title="ArchTwin AI Architectural Intelligence Report",

        author="ArchTwin AI"

    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = NAVY

    styles["Heading1"].textColor = NAVY

    styles["Heading2"].textColor = CYAN

    styles["Normal"].leading = 15

    story = []

    def heading(text):

        story.append(
            Paragraph(
                escape(str(text)),
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 8))

    def paragraph(text):

        story.append(
            Paragraph(
                escape(str(text)),
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 8))

    # ======================================
    # PAGE 1 - EXECUTIVE SUMMARY
    # ======================================

    story.append(
        Paragraph(
            "Architectural Intelligence Report",
            styles["Title"]
        )
    )

    paragraph(
        "AI-powered smart building digital twin"
    )

    paragraph(
        "Report generated: "
        + datetime.now().strftime(
            "%d %B %Y, %I:%M %p"
        )
    )

    paragraph(
        "Simulation timestamp: "
        + str(state.get(
            "simulation_timestamp",
            "Unavailable"
        ))
    )

    heading("01 / Executive Building Summary")

    capacity = sum(
        int(row.get("capacity", 0))
        for row in floors
    )

    occupants = sum(
        int(row.get("predicted_occupants", 0))
        for row in floors
    )

    energy = sum(
        float(row.get("predicted_energy_kwh", 0))
        for row in floors
    )

    occupancy = (
        occupants / capacity * 100
        if capacity else 0
    )

    summary = [

        ["Building Parameter", "Result"],

        ["Departments", str(len(floors))],

        ["Conceptual gross floor area", "3,300 m2"],

        ["Simulation capacity", str(capacity)],

        ["Predicted occupants", str(occupants)],

        ["Estimated building occupancy",
         f"{occupancy:.1f}%"],

        ["Predicted 15-minute energy",
         f"{energy:.2f} kWh"],

        ["Forecast horizon", "15 minutes"],

        ["Data source", "Synthetic sensor data"]

    ]

    story.append(
        styled_table(summary, [280, 230])
    )

    story.append(Spacer(1, 20))

    heading("02 / Department Occupancy")

    story.append(
        occupancy_chart(floors)
    )

    paragraph(
        "The chart represents predicted occupancy "
        "percentages for the saved simulation state."
    )

    # ======================================
    # PAGE 2 - DEPARTMENT INTELLIGENCE
    # ======================================

    story.append(PageBreak())

    heading("03 / Department Intelligence")

    rows = [[
        "Floor",
        "Department",
        "Occupancy",
        "People",
        "Energy"
    ]]

    for row in floors:

        rows.append([

            str(row.get("floor_id", "-")),

            Paragraph(
                escape(str(row.get(
                    "department", "-"
                ))),
                styles["Normal"]
            ),

            number(row.get(
                "predicted_occupancy_pct"
            )) + "%",

            str(row.get(
                "predicted_occupants", "-"
            )),

            number(row.get(
                "predicted_energy_kwh"
            ), 2) + " kWh"

        ])

    story.append(
        styled_table(
            rows,
            [45, 205, 85, 65, 110]
        )
    )

    story.append(Spacer(1, 20))

    heading("04 / Operational Recommendations")

    for row in floors:

        paragraph(
            str(row.get("floor_id", ""))
            + " - "
            + str(row.get("department", ""))
        )

        advice = row.get(
            "recommendations", []
        )

        if isinstance(advice, str):
            advice = [advice]

        if not advice:
            advice = [
                "No saved recommendations available."
            ]

        for item in advice:

            paragraph("- " + str(item))

    # ======================================
    # PAGE 3 - ARCHITECTURAL OPTIMIZATION
    # ======================================

    story.append(PageBreak())

    heading("05 / Architectural Space Optimization")

    if optimization:

        result = optimization.get(
            "optimization", {}
        )

        paragraph(
            "Department: "
            + str(optimization.get(
                "department", "Unavailable"
            ))
        )

        paragraph(
            "Scenario occupancy: "
            + number(optimization.get(
                "occupancy_pct"
            ))
            + "%"
        )

        allocation = [

            ["Space Planning Parameter", "Result"],

            ["Gross floor area",
             number(optimization.get(
                 "gross_area_m2"
             )) + " m2"],

            ["Activity area",
             number(result.get(
                 "allocated_area"
             )) + " m2"],

            ["Circulation area",
             number(result.get(
                 "circulation_area"
             )) + " m2"],

            ["Service area",
             number(result.get(
                 "service_area"
             )) + " m2"],

            ["Flexible area",
             number(result.get(
                 "flexible_area"
             )) + " m2"],

            ["Future occupant demand",
             str(result.get(
                 "future_demand", "-"
             ))],

            ["Planning capacity",
             str(result.get(
                 "planning_capacity", "-"
             ))],

            ["Estimated area shortfall",
             number(result.get(
                 "shortfall"
             )) + " m2"]

        ]

        story.append(
            styled_table(
                allocation,
                [280, 230]
            )
        )

        story.append(Spacer(1, 20))

        heading("Architectural Recommendations")

        for advice in optimization.get(
            "recommendations", []
        ):

            paragraph("- " + str(advice))

        paragraph(
            "The proposed zoning is conceptual. "
            "Furniture placed in flexible areas "
            "may reduce the actual usable flexible space."
        )

    else:

        paragraph(
            "No saved architectural optimization "
            "report was found."
        )

    # ======================================
    # PAGE 4 - MACHINE LEARNING
    # ======================================

    story.append(PageBreak())

    heading("06 / Machine Learning Performance")

    if metrics:

        rows = [[
            "Model",
            "R2",
            "MAE",
            "RMSE"
        ]]

        for name in ["occupancy", "energy"]:

            model = metrics.get(name, {})

            if not isinstance(model, dict):
                model = {}

            test = model.get(
                "test_metrics",
                model.get("test", model)
            )

            if not isinstance(test, dict):
                test = model

            rows.append([

                name.title(),

                number(test.get(
                    "R2", test.get("r2")
                ), 4),

                number(test.get(
                    "MAE", test.get("mae")
                ), 4),

                number(test.get(
                    "RMSE", test.get("rmse")
                ), 4)

            ])

        story.append(
            styled_table(
                rows,
                [180, 110, 110, 110]
            )
        )

    else:

        paragraph(
            "Machine learning metrics file unavailable."
        )

    story.append(Spacer(1, 20))

    heading("07 / Energy Optimization Strategy")

    for item in [

        "Review occupancy-based lighting schedules.",

        "Review equipment standby consumption.",

        "Evaluate daylight-responsive lighting.",

        "Review HVAC scheduling and ventilation needs.",

        "Assess dedicated cooling requirements "
        "for research and server equipment."

    ]:

        paragraph("- " + item)

    heading("08 / Research Limitations")

    paragraph(
        "ArchTwin AI is a research and educational "
        "prototype using synthetic sensor data."
    )

    paragraph(
        "Model performance does not establish "
        "real-world prediction accuracy."
    )

    paragraph(
        "Architectural recommendations require "
        "professional review of structural safety, "
        "accessibility, ventilation, fire safety "
        "and applicable building regulations."
    )

    paragraph(
        "The application does not control "
        "physical building systems."
    )

    doc.build(

        story,

        onFirstPage=page_design,

        onLaterPages=page_design

    )

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# STREAMLIT REPORT INTERFACE
# ==========================================

def report_generator():

    st.header(
        "Architectural Intelligence Reports"
    )

    st.caption(
        "Professional PDF reporting system"
    )

    state = load_json(STATE)

    if not state:

        st.error(
            "V3 building prediction state not found."
        )

        return

    floors = pd.DataFrame(
        state.get("floors", [])
    )

    a, b, c = st.columns(3)

    a.metric(
        "Departments",
        len(floors)
    )

    b.metric(
        "Gross Building Area",
        "3,300 m2"
    )

    c.metric(
        "Report Format",
        "PDF"
    )

    st.divider()

    st.subheader("Report Contents")

    sections = [

        "Executive building summary",

        "Department occupancy chart",

        "Department energy predictions",

        "Operational recommendations",

        "Architectural space optimization",

        "Machine learning performance",

        "Energy optimization strategy",

        "Research limitations"

    ]

    for section in sections:

        st.write("✓ " + section)

    st.subheader("Data Availability")

    for path in [STATE, METRICS, OPTIMIZATION]:

        if path.exists():

            st.success(
                path.name + " available"
            )

        else:

            st.warning(
                path.name + " unavailable"
            )

    st.divider()

    if st.button(
        "Generate Architectural PDF Report",
        type="primary",
        width="stretch"
    ):

        try:

            with st.spinner(
                "Generating professional report..."
            ):

                st.session_state.archtwin_pdf = (
                    generate_pdf()
                )

            st.success(
                "PDF report generated successfully."
            )

        except Exception as error:

            st.error(str(error))

    if "archtwin_pdf" in st.session_state:

        st.download_button(

            "Download Architectural PDF Report",

            data=st.session_state.archtwin_pdf,

            file_name=(
                "ArchTwin_Architectural_Report_"
                + datetime.now().strftime("%Y%m%d")
                + ".pdf"
            ),

            mime="application/pdf",

            width="stretch"

        )

    st.caption(
        "Reports use the latest saved prediction "
        "state and saved optimization scenario."
    )
