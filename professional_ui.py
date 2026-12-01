
import streamlit as st
import json
from pathlib import Path

VERSION = "4.0"


# ==========================================
# PROFESSIONAL UI DESIGN
# ==========================================

def apply_professional_ui():

    st.markdown("""
<style>

:root {
    --background: #080F1E;
    --surface: #111F32;
    --primary: #22D3EE;
    --border: #23364D;
    --text: #E2E8F0;
    --muted: #94A3B8;
}

.stApp {
    background: var(--background);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: #080F1E;
}

.block-container {
    max-width: 1600px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #0B1525;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: var(--primary) !important;
}

[data-testid="stSidebar"] label {
    font-size: 14px;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 5px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 8px;
    border-radius: 7px;
    transition: background 0.2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #14283D;
}

/* HEADINGS */

h1 {
    color: #E2E8F0 !important;
    font-size: 2.3rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.8px;
}

h2 {
    color: var(--primary) !important;
    font-weight: 600 !important;
}

h3 {
    color: #CBD5E1 !important;
    font-weight: 600 !important;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--primary);
    border-radius: 12px;
    padding: 20px;
    min-height: 125px;
    transition:
        transform 0.2s ease,
        border-color 0.2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: var(--primary);
}

[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: #14283D;
    color: #E2E8F0;
    border: 1px solid #28536A;
    border-radius: 8px;
    min-height: 42px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #164E63;
    border-color: #22D3EE;
    color: white;
}

button[kind="primary"] {
    background: #0891B2 !important;
    color: white !important;
    border: none !important;
}

/* INPUT FIELDS */

[data-baseweb="select"] > div {
    background: #111F32;
    border-color: #23364D;
    border-radius: 8px;
}

[data-testid="stTextInput"] input {
    background: #111F32;
    color: #E2E8F0;
}

/* DATA TABLES */

[data-testid="stDataFrame"] {
    border: 1px solid #23364D;
    border-radius: 10px;
    overflow: hidden;
}

/* CHARTS */

[data-testid="stPlotlyChart"] {
    background: #111F32;
    border: 1px solid #23364D;
    border-radius: 12px;
    padding: 10px;
}

/* 3D MODEL VIEWERS */

iframe {
    border-radius: 12px;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: #111F32;
    border-radius: 8px;
    padding: 10px 18px;
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: #111F32;
    border: 1px solid #23364D;
    border-radius: 10px;
}

/* CHAT INTERFACE */

[data-testid="stChatMessage"] {
    background: #111F32;
    border: 1px solid #23364D;
    border-radius: 12px;
    padding: 14px;
}

/* PROGRESS BAR */

.stProgress > div > div > div > div {
    background-color: #22D3EE;
}

/* DIVIDERS */

hr {
    border-color: #23364D !important;
}

/* PROFESSIONAL BRAND HEADER */

.archtwin-header {
    background: linear-gradient(
        110deg,
        #111F32,
        #0C2538
    );

    border: 1px solid #28536A;
    border-left: 4px solid #22D3EE;
    border-radius: 14px;
    padding: 24px;
    margin-bottom: 24px;
}

.archtwin-brand {
    color: #22D3EE;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 3px;
}

.archtwin-title {
    color: #F8FAFC;
    font-size: 30px;
    font-weight: 700;
    margin-top: 8px;
}

.archtwin-subtitle {
    color: #94A3B8;
    font-size: 14px;
    margin-top: 6px;
    line-height: 1.6;
}

.archtwin-status {
    color: #67E8F9;
    font-size: 12px;
    margin-top: 16px;
    letter-spacing: 1px;
}

/* HEADER STATISTICS */

.archtwin-stats {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-top: 22px;
}

.archtwin-stat {
    background: rgba(8, 15, 30, 0.65);
    border: 1px solid #23364D;
    border-radius: 10px;
    padding: 16px;
}

.archtwin-stat-value {
    color: #67E8F9;
    font-size: 26px;
    font-weight: 700;
    overflow-wrap: anywhere;
}

.archtwin-stat-label {
    color: #94A3B8;
    font-size: 12px;
    margin-top: 5px;
}

/* VALIDATION STATUS */

.archtwin-validation {
    margin-top: 18px;
    padding: 12px 16px;
    background: #0B1525;
    border: 1px solid #23364D;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
}

/* PROFESSIONAL FOOTER */

.archtwin-footer {
    background: #0B1525;
    border: 1px solid #23364D;
    border-radius: 12px;
    padding: 22px;
    margin-top: 20px;
    text-align: center;
}

.archtwin-footer-title {
    color: #22D3EE;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 2px;
}

.archtwin-footer-text {
    color: #94A3B8;
    font-size: 12px;
    line-height: 1.8;
    margin-top: 8px;
}

.archtwin-tech-stack {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
    margin-top: 15px;
}

.archtwin-tech {
    background: #111F32;
    border: 1px solid #28536A;
    color: #CBD5E1;
    border-radius: 6px;
    padding: 5px 12px;
    font-size: 11px;
}

/* MOBILE RESPONSIVENESS */

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .archtwin-header {
        padding: 18px;
    }

    .archtwin-title {
        font-size: 23px;
    }

    .archtwin-stats {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .archtwin-stat {
        padding: 12px;
    }

    .archtwin-stat-value {
        font-size: 22px;
    }

    [data-testid="stMetricValue"] {
        font-size: 23px !important;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }
}

@media (prefers-reduced-motion: reduce) {

    [data-testid="stMetric"],
    .stButton > button,
    .stDownloadButton > button {
        transition: none;
    }

    [data-testid="stMetric"]:hover {
        transform: none;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD AUTOMATED VALIDATION RESULTS
# ==========================================

def load_validation_results():

    result = {
        "checks": "Unavailable",
        "rate": "Unavailable",
        "status": "Validation report unavailable",
        "color": "#94A3B8"
    }

    try:

        path = (
            Path(__file__).resolve().parent
            / "reports"
            / "project_validation.json"
        )

        report = json.loads(
            path.read_text(encoding="utf-8")
        )

        total = int(report["total_tests"])
        passed = int(report["passed"])
        failed = int(report["failed"])

        if (
            total > 0
            and passed >= 0
            and failed >= 0
            and passed + failed == total
        ):

            result["checks"] = f"{passed}/{total}"

            result["rate"] = (
                f"{100 * passed / total:.2f}%"
            )

            if failed == 0:

                result["status"] = (
                    "ALL AUTOMATED CHECKS PASSED "
                    "| SAVED VALIDATION REPORT"
                )

                result["color"] = "#22C55E"

            else:

                result["status"] = (
                    f"VALIDATION: {failed} FAILED CHECKS"
                )

                result["color"] = "#F59E0B"

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        OverflowError
    ):

        pass

    return result


# ==========================================
# PROFESSIONAL HEADER
# CORRECTED HTML RENDERING
# ==========================================

def professional_header():

    validation = load_validation_results()

    checks = validation["checks"]
    rate = validation["rate"]
    status = validation["status"]
    color = validation["color"]

    stats = [
        (
            "05",
            "Departments",
            "#67E8F9"
        ),
        (
            "3,300 m²",
            "Gross Floor Area",
            "#67E8F9"
        ),
        (
            "15",
            "Design Alternatives",
            "#67E8F9"
        ),
        (
            "03",
            "Design Strategies",
            "#67E8F9"
        ),
        (
            checks,
            "Validation Checks Passed",
            color
        ),
        (
            rate,
            "Validation Pass Rate",
            color
        )
    ]

    cards = "".join(

        f'<div class="archtwin-stat">'

        f'<div class="archtwin-stat-value" '
        f'style="color:{card_color};">'
        f'{value}'
        f'</div>'

        f'<div class="archtwin-stat-label">'
        f'{label}'
        f'</div>'

        f'</div>'

        for value, label, card_color in stats

    )

    html = (

        '<div class="archtwin-header">'

        '<div class="archtwin-brand">'
        f'ARCHTWIN AI / V{VERSION}'
        '</div>'

        '<div class="archtwin-title">'
        'Intelligent Architectural Digital Twin'
        '</div>'

        '<div class="archtwin-subtitle">'
        'Artificial Intelligence · Machine Learning · '
        'Architecture · Sustainable Infrastructure'
        '</div>'

        '<div class="archtwin-stats">'
        f'{cards}'
        '</div>'

        '<div class="archtwin-validation" '
        f'style="color:{color};">'
        f'{status}'
        '</div>'

        '<div class="archtwin-status">'
        'RESEARCH PROTOTYPE | SYNTHETIC SIMULATION'
        '</div>'

        '</div>'

    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


# ==========================================
# PROFESSIONAL FOOTER
# CORRECTED HTML RENDERING
# ==========================================

def professional_footer():

    st.divider()

    technologies = [

        "Python",
        "Machine Learning",
        "Scikit-learn",
        "Blender",
        "Streamlit",
        "Plotly",
        "GLTF / GLB"

    ]

    tech_html = "".join(

        f'<span class="archtwin-tech">'
        f'{tech}'
        f'</span>'

        for tech in technologies

    )

    html = (

        '<div class="archtwin-footer">'

        '<div class="archtwin-footer-title">'
        f'ARCHTWIN AI V{VERSION}'
        '</div>'

        '<div class="archtwin-footer-text">'
        'AI-Powered Architectural Digital Twin'
        '</div>'

        '<div class="archtwin-footer-text">'
        'Artificial Intelligence × Architecture × '
        'Sustainable Infrastructure'
        '</div>'

        '<div class="archtwin-tech-stack">'
        f'{tech_html}'
        '</div>'

        '<div class="archtwin-footer-text">'
        'Developed by M Rakesh'
        '</div>'

        '<div class="archtwin-footer-text">'
        'Intelligence Beyond Architecture'
        '</div>'

        '<div class="archtwin-footer-text">'
        'Educational Research Prototype · '
        'Conceptual Architectural Planning · '
        'Synthetic Data Simulation'
        '</div>'

        '<div class="archtwin-footer-text">'
        'Not intended for construction or '
        'regulatory approval.'
        '</div>'

        '</div>'

    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )
