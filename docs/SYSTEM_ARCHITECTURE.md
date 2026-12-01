
# ArchTwin AI V4.0
## System Architecture and Technical Documentation

## 1. Introduction

ArchTwin AI is an educational architectural
digital twin research prototype integrating
machine learning, building simulation,
architectural optimization and interactive
three-dimensional visualization.

## 2. System Specifications

| Parameter | Specification |
|---|---|
| Building floors | 5 |
| Conceptual floor area | 660 m² per floor |
| Total gross area | 3,300 m² |
| Design strategies | 3 |
| Architectural alternatives | 15 |
| Data source | Synthetic |
| ML framework | Scikit-learn |
| 3D modeling | Blender |
| Application framework | Streamlit |

## 3. Data Layer

The data layer contains synthetic building
sensor information used for educational
machine learning experiments.

The system explores:

- Occupancy patterns
- Energy consumption
- Environmental conditions
- HVAC operating conditions
- Department-level demand
- Temporal building behavior

## 4. Machine Learning Layer

The machine learning layer supports occupancy
and energy prediction using Random Forest models.

Department models:

- department_occupancy_v3.pkl
- department_energy_v3.pkl

The project also includes HVAC anomaly
detection experiments.

Models are serialized using Joblib.

Synthetic-data performance does not establish
real-world prediction accuracy.

## 5. Building Intelligence Layer

The building intelligence layer converts
machine learning outputs into departmental
analytics and building simulation information.

Its responsibilities include:

- Occupancy forecasting
- Energy prediction
- Departmental demand analysis
- Occupancy classification
- Building operation recommendations

## 6. Architectural Optimization Layer

The architectural optimization engine
allocates conceptual floor space according
to occupant demand and planning assumptions.

The floor area is divided into:

- Activity area
- Circulation area
- Service area
- Flexible area

The area consistency requirement is:

Gross Area = Activity Area + Circulation Area
             + Service Area + Flexible Area

The engine calculates planned seating capacity,
future demand and space allocation.

## 7. Design Strategies

### Strategy A: Capacity First

- Circulation allowance: 20%
- Growth allowance: 20%
- Objective: Occupant accommodation

### Strategy B: Energy Conscious

- Circulation allowance: 25%
- Growth allowance: 5%
- Objective: Compact activity allocation

Compactness is a planning proxy, not a
measured energy efficiency result.

### Strategy C: Balanced Architecture

- Circulation allowance: 30%
- Growth allowance: 10%
- Objective: Balanced space allocation

## 8. Blender Generation Engine

The Blender generation engine converts
conceptual optimization reports into
three-dimensional architectural models.

Generation workflow:

1. Load architectural optimization report.
2. Calculate activity and circulation zones.
3. Allocate conceptual furniture.
4. Generate architectural geometry.
5. Export GLB assets.
6. Generate model metadata.
7. Record SHA-256 integrity hashes.

The system contains five original floor models
and fifteen architectural alternatives.

## 9. Application Layer

The Streamlit application provides an
interactive interface for:

- Building visualization
- Floor exploration
- Department analytics
- Building simulation
- Architectural recommendations
- Floor optimization
- Alternative design comparison
- Interactive 3D Design Studio
- System performance monitoring

## 10. System Architecture

```mermaid
flowchart TD

    A[Synthetic Sensor Data]
    B[Feature Engineering]
    C[Machine Learning Models]
    D[Building Intelligence]
    E[Architectural Optimization]
    F[Design Strategies]
    G[Blender Generation]
    H[GLB Assets]
    I[JSON Reports]
    J[Streamlit Application]
    K[Automated Validation]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> I
    G --> H
    H --> J
    I --> J
    D --> J
    H --> K
    I --> K
```

## 11. Engineering Validation

The recorded local validation run completed
180 automated checks with zero failures.

Validation categories include:

- Python syntax
- Required file availability
- GLB file structure
- JSON report identity
- Model metadata identity
- SHA-256 integrity verification
- Architectural area consistency
- Seating count validity
- Planning score validity

Validation report:

[Project Validation](../reports/project_validation.json)

Design demand shortfalls are reported as
advisories and do not automatically constitute
software validation failures.

## 12. Performance Engineering

The application includes model caching,
file hashing, storage analysis and system
resource monitoring.

Model compression is evaluated separately
using Joblib serialization and sample
prediction comparisons.

## 13. Limitations

- Synthetic building data
- Conceptual architectural layouts
- Heuristic planning scores
- No certified construction documentation
- No established live building integration
- No verified real-world energy savings
- No certified regulatory compliance

## 14. Developer

M Rakesh

B.Tech Computer Science and Engineering
Artificial Intelligence and Machine Learning

SRM Institute of Science and Technology

AI × Architecture × Sustainable Infrastructure
