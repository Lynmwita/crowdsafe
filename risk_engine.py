import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from config import zones_config, UNSAFE_THRESHOLD, WARNING_THRESHOLD

# Initialize entry_logs as empty list if data_store module doesn't exist
try:
    from .data_store import entry_logs
except (ImportError, ModuleNotFoundError):
    entry_logs = []


# -------------------------------------------------
# ENTRY RATE CALCULATION
# -------------------------------------------------
def calculate_entry_rate():

    if not entry_logs:
        return 0

    df = pd.DataFrame(entry_logs)

    now = datetime.utcnow()
    last_minute = now - timedelta(seconds=60)

    recent = df[df["timestamp"] >= last_minute]

    return recent["count"].sum()


# -------------------------------------------------
# ALLOCATE ENTRANTS TO ZONES
# -------------------------------------------------
def allocate_to_zones(count):

    for zone in zones_config.values():
        inflow = count * zone["split"]
        zone["current"] += inflow


# -------------------------------------------------
# RISK PREDICTION
# -------------------------------------------------
def calculate_zone_risk():

    entry_rate = calculate_entry_rate()
    zones_status = []

    for name, zone in zones_config.items():

        capacity = zone["capacity"]
        current = zone["current"]

        occupancy_pct = current / capacity
        unsafe_limit = capacity * UNSAFE_THRESHOLD

        inflow_per_min = entry_rate * zone["split"]

        if inflow_per_min == 0:
            minutes_to_unsafe = np.inf
        else:
            minutes_to_unsafe = (unsafe_limit - current) / inflow_per_min

        # Risk classification
        if occupancy_pct > 0.9 or minutes_to_unsafe < 5:
            risk = "CRITICAL"
        elif occupancy_pct > 0.7 or minutes_to_unsafe < 15:
            risk = "WARNING"
        else:
            risk = "SAFE"

        zones_status.append({
            "name": name,
            "current": round(current),
            "capacity": capacity,
            "occupancy_pct": round(occupancy_pct * 100, 2),
            "minutes_to_unsafe": round(minutes_to_unsafe, 2),
            "risk": risk
        })

    return entry_rate, zones_status


# -------------------------------------------------
# RECOMMENDATIONS
# -------------------------------------------------
def generate_recommendations(zones_status):

    actions = []

    for zone in zones_status:

        if zone["risk"] == "CRITICAL":

            if zone["name"] == "Stage":
                actions.append("Pause entry for 5 minutes")
                actions.append("Redirect entrants to Food Court")
                actions.append("Open additional gate")

    return actions