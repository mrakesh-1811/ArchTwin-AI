
import streamlit as st


# ==========================================
# ARCHTWIN AI V4.0
# PROFESSIONAL NAVIGATION ENGINE
# ==========================================

NAVIGATION_GROUPS = {

    "Building Digital Twin": [

        "Building Overview",
        "Floor Explorer",
        "3D Occupancy Heatmap"

    ],

    "AI & Machine Learning": [

        "V3 Department Intelligence",
        "Occupancy Monitoring",
        "Energy Optimization",
        "HVAC Monitoring",
        "24-Hour Building Simulation"

    ],

    "Architectural Design": [

        "AI Architectural Assistant",
        "Intelligent Floor Plan Optimization",
        "3D Layout Comparison",
        "AI Design Alternatives",
        "3D Design Studio"

    ],

    "Engineering & Reports": [

        "Architectural PDF Reports",
        "System Performance"

    ]

}


GROUP_ICONS = {

    "Building Digital Twin": "🏢",

    "AI & Machine Learning": "🧠",

    "Architectural Design": "📐",

    "Engineering & Reports": "⚙️",

    "Other Modules": "📁"

}


def professional_navigation(
    available_pages=None,
    default_index=0
):

    if available_pages is None:

        available_pages = [

            page

            for pages in NAVIGATION_GROUPS.values()

            for page in pages

        ]

    available_pages = list(available_pages)

    if not available_pages:

        raise ValueError(
            "No navigation pages available."
        )

    groups = {}

    assigned = set()

    for group, pages in NAVIGATION_GROUPS.items():

        matched = [

            page for page in pages

            if page in available_pages

        ]

        if matched:

            groups[group] = matched

            assigned.update(matched)

    remaining = [

        page for page in available_pages

        if page not in assigned

    ]

    if remaining:

        groups["Other Modules"] = remaining

    default_index = max(
        0,
        min(default_index, len(available_pages) - 1)
    )

    default_page = available_pages[default_index]

    default_group = next(

        group

        for group, pages in groups.items()

        if default_page in pages

    )

    group_names = list(groups)

    st.sidebar.markdown("---")

    st.sidebar.markdown(
        "### Workspace"
    )

    selected_group = st.sidebar.selectbox(

        "Select workspace",

        group_names,

        index=group_names.index(default_group),

        format_func=lambda name: (
            f"{GROUP_ICONS.get(name, '📁')} {name}"
        ),

        key="archtwin_workspace_v4"

    )

    st.sidebar.markdown("---")

    st.sidebar.markdown(
        "### Navigation"
    )

    pages = groups[selected_group]

    page_index = (

        pages.index(default_page)

        if default_page in pages

        else 0

    )

    page = st.sidebar.radio(

        "Select module",

        pages,

        index=page_index,

        key=f"archtwin_module_{selected_group}",

        label_visibility="collapsed"

    )

    st.sidebar.markdown("---")

    st.sidebar.caption(
        "ARCHTWIN AI V4.0"
    )

    st.sidebar.caption(
        "AI × Architecture × Sustainable Infrastructure"
    )

    st.sidebar.caption(
        "Research Prototype"
    )

    return page
