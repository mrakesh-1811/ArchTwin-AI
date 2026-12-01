
import streamlit as st
import pandas as pd
import plotly.express as px

import psutil
import hashlib
import base64
import json
import os
import time

from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ==========================================
# ARCHTWIN AI V3.9.2
# PERFORMANCE ENGINE
# ==========================================

@st.cache_data(max_entries=6, show_spinner=False)
def cached_model(path, modified):

    return base64.b64encode(
        Path(path).read_bytes()
    ).decode("utf-8")


@st.cache_data(max_entries=64, show_spinner=False)
def cached_json(path, modified):

    return json.loads(
        Path(path).read_text(encoding="utf-8")
    )


@st.cache_data(max_entries=64, show_spinner=False)
def cached_hash(path, modified):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


def load_model(path):

    path = Path(path)

    return cached_model(
        str(path),
        path.stat().st_mtime_ns
    )


def load_json(path):

    path = Path(path)

    return cached_json(
        str(path),
        path.stat().st_mtime_ns
    )


def file_hash(path):

    path = Path(path)

    return cached_hash(
        str(path),
        path.stat().st_mtime_ns
    )


# ==========================================
# SYSTEM MONITORING
# ==========================================

def system_metrics():

    memory = psutil.virtual_memory()

    process = psutil.Process(os.getpid())

    return {

        "cpu": psutil.cpu_percent(interval=0.2),

        "ram_percent": memory.percent,

        "ram_total": memory.total / 1024**3,

        "ram_available": memory.available / 1024**3,

        "app_memory":
            process.memory_info().rss / 1024**2

    }


# ==========================================
# PROJECT ASSET ANALYSIS
# ==========================================

def scan_assets():

    rows = []

    folders = {

        "Original Floor Models":
            ROOT / "floor_models",

        "Architectural Alternatives":
            ROOT / "alternatives" / "models",

        "Machine Learning Models":
            ROOT / "models",

        "Datasets":
            ROOT / "data",

        "Alternative Reports":
            ROOT / "alternatives" / "reports"

    }

    for category, folder in folders.items():

        if not folder.exists():
            continue

        for path in folder.rglob("*"):

            if path.is_file():

                rows.append({

                    "Category": category,

                    "File": path.name,

                    "Size MB":
                        path.stat().st_size / 1024**2

                })

    return pd.DataFrame(
        rows,
        columns=["Category", "File", "Size MB"]
    )


# ==========================================
# MODEL LOADING BENCHMARK
# ==========================================

def benchmark_models():

    rows = []

    folder = ROOT / "alternatives" / "models"

    for path in sorted(folder.glob("*.glb")):

        start = time.perf_counter()

        data = path.read_bytes()

        read_time = (
            time.perf_counter() - start
        ) * 1000

        start = time.perf_counter()

        encoded = base64.b64encode(data)

        encode_time = (
            time.perf_counter() - start
        ) * 1000

        rows.append({

            "Model": path.name,

            "Size MB":
                round(len(data) / 1024**2, 3),

            "Read ms":
                round(read_time, 2),

            "Encode ms":
                round(encode_time, 2),

            "Total ms":
                round(read_time + encode_time, 2)

        })

        del data
        del encoded

    return pd.DataFrame(rows)


# ==========================================
# PERFORMANCE DASHBOARD
# ==========================================

def performance_dashboard():

    st.header("System Performance & Diagnostics")

    st.caption(
        "ARCHTWIN AI V3.9.2 | "
        "Resource Monitoring and Asset Optimization"
    )

    metrics = system_metrics()

    a, b, c, d = st.columns(4)

    a.metric(
        "System CPU",
        f"{metrics['cpu']:.1f}%"
    )

    b.metric(
        "System RAM",
        f"{metrics['ram_percent']:.1f}%"
    )

    c.metric(
        "Available RAM",
        f"{metrics['ram_available']:.2f} GB"
    )

    d.metric(
        "App Memory",
        f"{metrics['app_memory']:.1f} MB"
    )

    st.caption(
        "Resource readings are snapshots "
        "of the server running Streamlit."
    )

    if st.button("Refresh System Metrics"):
        st.rerun()

    st.divider()

    # ======================================
    # PROJECT STORAGE
    # ======================================

    st.subheader("Project Asset Storage")

    df = scan_assets()

    if not df.empty:

        a, b = st.columns(2)

        a.metric(
            "Tracked Assets",
            len(df)
        )

        b.metric(
            "Tracked Storage",
            f"{df['Size MB'].sum():.2f} MB"
        )

        summary = df.groupby(
            "Category",
            as_index=False
        )["Size MB"].sum()

        fig = px.pie(

            summary,

            names="Category",

            values="Size MB",

            hole=0.5,

            template="plotly_dark"

        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.dataframe(

            df.sort_values(
                "Size MB",
                ascending=False
            ),

            width="stretch",

            hide_index=True

        )

    else:

        st.warning("No tracked assets found.")

    # ======================================
    # BENCHMARK
    # ======================================

    st.subheader("3D Model Loading Benchmark")

    if st.button("Run Model Benchmark"):

        with st.spinner(
            "Testing architectural model loading..."
        ):

            st.session_state[
                "archtwin_benchmark"
            ] = benchmark_models()

    benchmark = st.session_state.get(
        "archtwin_benchmark"
    )

    if benchmark is not None:

        if not benchmark.empty:

            a, b, c = st.columns(3)

            a.metric(
                "Models Tested",
                len(benchmark)
            )

            b.metric(
                "Average Processing",
                f"{benchmark['Total ms'].mean():.2f} ms"
            )

            c.metric(
                "Slowest Processing",
                f"{benchmark['Total ms'].max():.2f} ms"
            )

            fig = px.bar(

                benchmark,

                x="Model",

                y=["Read ms", "Encode ms"],

                template="plotly_dark",

                barmode="stack"

            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.dataframe(
                benchmark,
                width="stretch",
                hide_index=True
            )

            st.download_button(

                "Download Performance Report",

                benchmark.to_csv(index=False),

                file_name="ArchTwin_Performance.csv",

                mime="text/csv"

            )

        else:

            st.warning("No GLB models found.")

    st.caption(
        "Benchmark measures server-side file reading "
        "and Base64 encoding, not browser rendering "
        "or network transfer time."
    )

    # ======================================
    # VALIDATION RESULTS
    # ======================================

    st.subheader("Project Validation")

    validation = (
        ROOT / "reports"
        / "project_validation.json"
    )

    if validation.exists():

        result = load_json(validation)

        a, b, c = st.columns(3)

        a.metric(
            "Passed",
            result["passed"]
        )

        b.metric(
            "Failed",
            result["failed"]
        )

        c.metric(
            "Pass Rate",
            f"{result['pass_rate']}%"
        )

        st.caption(
            "Last tested: "
            + result["tested_at"]
        )

    else:

        st.warning(
            "Run test_archtwin.py to generate "
            "the validation report."
        )

    # ======================================
    # CACHE MANAGEMENT
    # ======================================

    st.subheader("Cache Management")

    st.info(
        "Model cache: maximum 6 entries. "
        "JSON and hash caches: maximum 64 entries each."
    )

    if st.button("Clear Performance Cache"):

        cached_model.clear()

        cached_json.clear()

        cached_hash.clear()

        st.success(
            "Performance caches cleared."
        )
