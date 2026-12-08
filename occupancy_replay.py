"""One-hour forecasts and chronological evaluation for ArchTwin rooms."""
from datetime import datetime, timedelta, timezone
import math
import random

import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def demo_readings():
    rng = random.Random(35)
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    rows = []
    for step in range(14 * 96):
        timestamp = start + timedelta(minutes=15 * step)
        hour = timestamp.hour + timestamp.minute / 60
        activity = 13 * math.exp(-((hour - 13) / 3.7) ** 2)
        if timestamp.weekday() >= 5:
            activity *= 0.2
        rows.append((timestamp, "demo-room", max(0, round(activity + rng.gauss(0, 0.9)))))
    return pd.DataFrame(rows, columns=["timestamp", "room_id", "occupancy"])


def evaluate_room(readings):
    frame = readings[["timestamp", "occupancy"]].copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, errors="coerce")
    frame["occupancy"] = pd.to_numeric(frame["occupancy"], errors="coerce")
    counts = frame["occupancy"]
    if frame.isna().any().any() or not counts.map(math.isfinite).all() or (counts < 0).any():
        raise ValueError("Use valid UTC timestamps and finite, nonnegative counts.")
    if frame["timestamp"].duplicated().any():
        raise ValueError("Each room must have at most one reading per timestamp.")
    frame = frame.sort_values("timestamp").set_index("timestamp")
    future = frame.index + pd.Timedelta(hours=1)
    frame["actual"] = frame["occupancy"].reindex(future).to_numpy()
    frame["target_time"] = future
    frame["hour"] = future.hour + future.minute / 60
    frame["weekday"] = future.dayofweek
    frame = frame.dropna()
    if len(frame) < 100:
        raise ValueError("Provide at least 100 pairs exactly one hour apart.")
    cutoff = frame.index[int(len(frame) * 0.75)]
    train = frame[frame["target_time"] < cutoff]
    test = frame.loc[cutoff:].copy()
    if len(train) < 20:
        raise ValueError("Provide more historical readings before the test period.")
    features = ["occupancy", "hour", "weekday"]
    model = RandomForestRegressor(n_estimators=80, min_samples_leaf=4, random_state=35)
    model.fit(train[features], train["actual"])
    test["forecast"] = model.predict(test[features])
    return test.rename(columns={"occupancy": "baseline"})


def import_rooms(payload):
    import ifcopenshell

    model = ifcopenshell.file.from_string(payload.decode("utf-8-sig"))
    rooms = {room.GlobalId: room.LongName or room.Name or room.GlobalId
             for room in model.by_type("IfcSpace")}
    if not rooms:
        raise ValueError("No IfcSpace rooms found. Export your one-floor model with spaces.")
    return rooms
