
<div align="center">

# ARCHTWIN AI

### Intelligent Architectural Digital Twin

**Artificial Intelligence × Architecture × Sustainable Infrastructure**

![Version](https://img.shields.io/badge/Version-4.0-0891B2?style=for-the-badge)
![Validation](https://img.shields.io/badge/Validation-180%2F180-22C55E?style=for-the-badge)
![Pass Rate](https://img.shields.io/badge/Pass_Rate-100%25-16A34A?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Research_Prototype-6366F1?style=for-the-badge)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Blender](https://img.shields.io/badge/Blender-F5792A?style=flat-square&logo=blender&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)

---

**5 Departments · 3,300 m² Conceptual Floor Area**

**15 Architectural Alternatives · 3 Design Strategies**

**180 Automated Validation Checks Passed**

---

</div>

## Overview

ArchTwin AI is an AI-powered architectural digital
twin research prototype that integrates machine
learning, building analytics, architectural space
planning and interactive 3D visualization.

The platform explores how artificial intelligence
can support the design and operation of intelligent,
efficient and adaptable buildings.

It combines predictive machine learning with
Blender-generated architectural models and an
interactive Streamlit dashboard.

## Project Objectives

- Predict building occupancy and energy consumption.
- Explore HVAC anomaly detection.
- Analyze departmental space utilization.
- Generate conceptual architectural layouts.
- Compare alternative design strategies.
- Support data-driven architectural decisions.
- Explore sustainable building operation.

## Architectural Building

The conceptual building consists of five
departmental floors.

| Floor | Department | Gross Area |
|---|---|---:|
| F01 | Reception & Administration | 660 m² |
| F02 | Cafeteria & Recreation | 660 m² |
| F03 | Engineering Workspace | 660 m² |
| F04 | AI & Robotics Laboratory | 660 m² |
| F05 | Executive Offices | 660 m² |
| Total | Five Departments | 3,300 m² |

## Core Features

### Building Digital Twin

- Interactive 3D building visualization
- Departmental floor exploration
- Occupancy heatmaps
- Architectural interiors
- GLB model visualization

### Machine Learning Intelligence

- Occupancy forecasting
- Energy consumption prediction
- HVAC anomaly detection
- Department-level analytics
- Historical demand analysis
- Building simulation

### Architectural Intelligence

- Rule-based architectural assistant
- Space utilization analysis
- Occupancy-based space planning
- Conceptual furniture allocation
- Circulation area calculations
- Flexible space allocation
- Architectural recommendations

### Interactive 3D Design Studio

- Five departmental floor models
- Fifteen architectural alternatives
- Original versus optimized layouts
- Alternative design comparison
- Planning score analysis
- Seating capacity comparison
- Downloadable GLB models and reports

### Engineering and Validation

- Automated project validation
- Model and report integrity checks
- SHA-256 file verification
- GLB header validation
- Architectural area consistency checks
- Performance monitoring
- Model loading benchmarks

## System Architecture

```mermaid
flowchart TD

    A[Synthetic Building Sensor Data]
    B[Data Processing and Feature Engineering]

    C[Occupancy Prediction]
    D[Energy Prediction]
    E[HVAC Anomaly Detection]

    F[Department Intelligence]
    G[Architectural Optimization]
    H[Design Alternative Engine]

    I[Blender 3D Generation]
    J[GLB Models]
    K[JSON Reports]

    L[Streamlit Digital Twin Dashboard]
    M[Interactive 3D Design Studio]
    N[Automated Validation]

    A --> B

    B --> C
    B --> D
    B --> E

    C --> F
    D --> F
    E --> F

    F --> G
    G --> H

    H --> I
    H --> K

    I --> J

    F --> L
    J --> M
    K --> M

    M --> L

    J --> N
    K --> N

    classDef data fill:#164E63,color:#fff,stroke:#22D3EE
    classDef ml fill:#1E3A8A,color:#fff,stroke:#60A5FA
    classDef arch fill:#581C87,color:#fff,stroke:#C084FC
    classDef ui fill:#14532D,color:#fff,stroke:#4ADE80

    class A,B data
    class C,D,E,F ml
    class G,H,I,J,K arch
    class L,M,N ui
```

## Design Optimization Strategies

| Strategy | Primary Objective | Circulation | Growth Allowance |
|---|---|---:|---:|
| A — Capacity First | Occupant accommodation | 20% | 20% |
| B — Energy Conscious | Compact activity allocation | 25% | 5% |
| C — Balanced Architecture | Balanced space planning | 30% | 10% |

Each department contains three conceptual
architectural alternatives.

The resulting design portfolio consists of
15 exported GLB models.

Designs are evaluated using heuristic planning
criteria including:

- Demand accommodation
- Circulation allowance
- Space compactness
- Flexible area allocation

The Energy Conscious strategy uses space
compactness as a planning proxy rather than
a measured energy-performance result.

## Architectural Alternatives

| Department | Capacity First | Energy Conscious | Balanced |
|---|---|---|---|
| Reception | F01-A | F01-B | F01-C |
| Cafeteria | F02-A | F02-B | F02-C |
| Engineering | F03-A | F03-B | F03-C |
| AI Laboratory | F04-A | F04-B | F04-C |
| Executive | F05-A | F05-B | F05-C |

## Machine Learning

The platform uses machine learning to explore
relationships between building conditions,
occupancy and energy consumption.

### Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- Random Forest
- Joblib

### Prediction Workflow

```mermaid
flowchart LR

    A[Synthetic Dataset]
    B[Feature Engineering]
    C[Chronological Data Split]
    D[Model Training]
    E[Model Evaluation]
    F[Saved ML Models]
    G[Building Simulation]

    A --> B --> C --> D --> E --> F --> G
```

The dataset is synthetic and intended for
educational experimentation.

Model performance on synthetic data should
not be interpreted as demonstrated accuracy
on real-world buildings.

## Automated Validation

| Validation Metric | Result |
|---|---:|
| Total automated checks | 180 |
| Passed | 180 |
| Failed | 0 |
| Validation pass rate | 100% |
| Original floor models | 5 |
| Alternative models | 15 |
| Alternative metadata files | 15 |

Validation covers:

- Required project files
- Python syntax
- GLB file headers
- Report identity
- Metadata identity
- SHA-256 file integrity
- Nonnegative architectural areas
- Total floor area consistency
- Valid seating counts
- Valid planning scores

Validation report:

[Project Validation Report](reports/project_validation.json)

The validation pass rate refers to automated
software and asset checks, not ML accuracy.

Design demand shortfalls are reported as
advisories and may exist in otherwise valid
architectural alternatives.

## Technology Stack

| Layer | Technology |
|---|---|
| Programming | Python |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Architectural Modeling | Blender |
| 3D Assets | GLB / glTF |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Model Serialization | Joblib |
| Performance Monitoring | Psutil |
| Reporting | ReportLab |
| Validation | Python, SHA-256 |

## Repository Structure

```text
ArchTwin-AI/
│
├── .streamlit/
├── assets/
│   ├── screenshots/
│   └── diagrams/
├── docs/
├── data/
├── models/
├── floor_models/
├── optimization/
├── alternatives/
│   ├── models/
│   └── reports/
├── reports/
│
├── app.py
├── professional_ui.py
├── department_dashboard.py
├── department_ai_engine.py
├── building_simulator.py
├── architectural_assistant.py
├── floor_optimizer.py
├── design_alternatives.py
├── design_studio.py
├── layout_comparison.py
├── performance_engine.py
├── generate_alternative_models.py
├── generate_alternative_reports.py
├── test_archtwin.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository after publication:

```bash
git clone https://github.com/mrakesh-1811/ArchTwin-AI.git
cd ArchTwin-AI
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

Blender is required for regenerating architectural
models, but is not intended to be required for
viewing existing exported GLB assets.

## Running Automated Validation

```bash
python test_archtwin.py
```

The validation results are saved to:

```text
reports/project_validation.json
```

## Project Limitations

- Building sensor data is synthetic.
- Architectural layouts are conceptual.
- Planning scores are heuristic.
- Real-world building performance is not validated.
- Some alternatives may not meet target demand.
- Live building sensor integration is not established.
- Construction and regulatory compliance have
  not been certified.

## Research Vision

ArchTwin AI explores the intersection of:

- Artificial Intelligence
- Machine Learning
- Architectural Design
- Digital Twin Technology
- Smart Buildings
- Sustainable Infrastructure
- Intelligent Space Optimization

The long-term vision is to explore intelligent
architectural systems that adapt to occupant
needs and environmental conditions.

## Developer

**M Rakesh**

B.Tech Computer Science and Engineering  
Artificial Intelligence & Machine Learning  
SRM Institute of Science and Technology

AI × Architecture × Sustainable Infrastructure

[![GitHub](https://img.shields.io/badge/GitHub-mrakesh--1811-181717?style=for-the-badge&logo=github)](https://github.com/mrakesh-1811)

---

<div align="center">

### ARCHTWIN AI

**Intelligence Beyond Architecture**

Educational Research Prototype

Designed to explore the future of
AI-powered architectural digital twins.

</div>

<!-- ARCHTWIN_GALLERY_START -->

## Project Gallery

ArchTwin AI V4.0 — Intelligent Architectural Digital Twin

Explore the architectural models, machine learning dashboards, building simulations and design tools.

**Total project screenshots: 25**

<details>
<summary><b>Project Views 01–06</b></summary>

<table width="100%">
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20103053.png" width="100%" alt="ArchTwin AI — View 01">
<br>
<b>ArchTwin AI — View 01</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20103738.png" width="100%" alt="ArchTwin AI — View 02">
<br>
<b>ArchTwin AI — View 02</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104028.png" width="100%" alt="ArchTwin AI — View 03">
<br>
<b>ArchTwin AI — View 03</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104241.png" width="100%" alt="ArchTwin AI — View 04">
<br>
<b>ArchTwin AI — View 04</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104307.png" width="100%" alt="ArchTwin AI — View 05">
<br>
<b>ArchTwin AI — View 05</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104420.png" width="100%" alt="ArchTwin AI — View 06">
<br>
<b>ArchTwin AI — View 06</b>
</td>
</tr>
</table>

</details>

<details>
<summary><b>Project Views 07–12</b></summary>

<table width="100%">
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104428.png" width="100%" alt="ArchTwin AI — View 07">
<br>
<b>ArchTwin AI — View 07</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104436.png" width="100%" alt="ArchTwin AI — View 08">
<br>
<b>ArchTwin AI — View 08</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104443.png" width="100%" alt="ArchTwin AI — View 09">
<br>
<b>ArchTwin AI — View 09</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104513.png" width="100%" alt="ArchTwin AI — View 10">
<br>
<b>ArchTwin AI — View 10</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104519.png" width="100%" alt="ArchTwin AI — View 11">
<br>
<b>ArchTwin AI — View 11</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104525.png" width="100%" alt="ArchTwin AI — View 12">
<br>
<b>ArchTwin AI — View 12</b>
</td>
</tr>
</table>

</details>

<details>
<summary><b>Project Views 13–18</b></summary>

<table width="100%">
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104534.png" width="100%" alt="ArchTwin AI — View 13">
<br>
<b>ArchTwin AI — View 13</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104610.png" width="100%" alt="ArchTwin AI — View 14">
<br>
<b>ArchTwin AI — View 14</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104623.png" width="100%" alt="ArchTwin AI — View 15">
<br>
<b>ArchTwin AI — View 15</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104644.png" width="100%" alt="ArchTwin AI — View 16">
<br>
<b>ArchTwin AI — View 16</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104654.png" width="100%" alt="ArchTwin AI — View 17">
<br>
<b>ArchTwin AI — View 17</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104701.png" width="100%" alt="ArchTwin AI — View 18">
<br>
<b>ArchTwin AI — View 18</b>
</td>
</tr>
</table>

</details>

<details>
<summary><b>Project Views 19–24</b></summary>

<table width="100%">
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104710.png" width="100%" alt="ArchTwin AI — View 19">
<br>
<b>ArchTwin AI — View 19</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104744.png" width="100%" alt="ArchTwin AI — View 20">
<br>
<b>ArchTwin AI — View 20</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104749.png" width="100%" alt="ArchTwin AI — View 21">
<br>
<b>ArchTwin AI — View 21</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104758.png" width="100%" alt="ArchTwin AI — View 22">
<br>
<b>ArchTwin AI — View 22</b>
</td>
</tr>
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104806.png" width="100%" alt="ArchTwin AI — View 23">
<br>
<b>ArchTwin AI — View 23</b>
</td>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104826.png" width="100%" alt="ArchTwin AI — View 24">
<br>
<b>ArchTwin AI — View 24</b>
</td>
</tr>
</table>

</details>

<details>
<summary><b>Project Views 25–25</b></summary>

<table width="100%">
<tr>
<td width="50%" align="center">
<img src="assets/screenshots/Screenshot%202026-12-01%20104835.png" width="100%" alt="ArchTwin AI — View 25">
<br>
<b>ArchTwin AI — View 25</b>
</td>
<td></td>
</tr>
</table>

</details>


> Educational research prototype using synthetic building data and conceptual architectural designs.

<!-- ARCHTWIN_GALLERY_END -->

<div align="center">

[![Live Demo](https://img.shields.io/badge/LIVE-DEMO-00C853?style=for-the-badge&logo=streamlit&logoColor=white)](YOUR_STREAMLIT_URL)

[![GitHub](https://img.shields.io/badge/SOURCE-CODE-181717?style=for-the-badge&logo=github)](https://github.com/mrakesh-1811/ArchTwin-AI)

![Version](https://img.shields.io/badge/VERSION-4.0-22D3EE?style=for-the-badge)
![Validation](https://img.shields.io/badge/VALIDATION-180%2F180-success?style=for-the-badge)
![Domain](https://img.shields.io/badge/DOMAIN-AI%20%C3%97%20ARCHITECTURE-8B5CF6?style=for-the-badge)

</div>
