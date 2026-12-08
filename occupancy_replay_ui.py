"""Streamlit panel for historical room occupancy replay."""
import pandas as pd
import streamlit as st

from occupancy_replay import demo_readings, evaluate_room, import_rooms


@st.cache_data
def historical_predictions(readings):
    return evaluate_room(readings)


def occupancy_replay():
    st.subheader("Room occupancy replay")
    st.write("Compare one-hour forecasts with actual occupancy and the latest-count baseline.")
    mode = st.radio("Data source", ["Simulated demo", "Upload IFC and counts"], horizontal=True)
    if mode == "Simulated demo":
        readings = demo_readings()
        rooms = {"demo-room": "Demo workspace"}
        st.caption("Simulated occupancy. The existing floor model provides visual context.")
    else:
        ifc = st.file_uploader("One-floor IFC with room spaces", type="ifc")
        csv = st.file_uploader("Occupancy CSV with timestamp, room_id, occupancy", type="csv")
        if ifc is None or csv is None:
            return
        try:
            rooms = import_rooms(ifc.getvalue())
            readings = pd.read_csv(csv, dtype={"room_id": str})
            if not {"timestamp", "room_id", "occupancy"} <= set(readings.columns):
                raise ValueError("CSV columns must include timestamp, room_id and occupancy.")
        except ImportError:
            st.error("Install IfcOpenShell to import IFC models.")
            return
        except (ValueError, RuntimeError, UnicodeError) as error:
            st.error(str(error))
            return

    room_id = st.selectbox("Room", list(rooms), format_func=lambda key: f"{rooms[key]} ({key})")
    try:
        replay = historical_predictions(readings.loc[readings["room_id"].eq(room_id)])
    except ValueError as error:
        st.warning(str(error))
        return

    forecast, baseline = st.columns(2)
    forecast.metric("Forecast MAE", f"{(replay.forecast - replay.actual).abs().mean():.2f} people")
    baseline.metric("Baseline MAE", f"{(replay.baseline - replay.actual).abs().mean():.2f} people")
    st.caption(f"Held-out replay covers {len(replay)} available one-hour targets. Times shown in UTC.")
    step = st.slider("Replay position", 1, len(replay), 1)
    row = replay.iloc[step - 1]
    st.write(f"**{row.target_time:%d %b %Y %H:%M} UTC** · Actual {row.actual:g} · Forecast {row.forecast:.1f} · Baseline {row.baseline:g}")
    st.line_chart(replay.iloc[max(0, step - 96):step].set_index("target_time")[["actual", "forecast", "baseline"]])
