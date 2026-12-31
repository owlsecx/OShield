from __future__ import annotations

import math

APP_NAME   = "OShield"
VERSION    = "2.0.0"
SCHEMA_VER = 4

DEFAULT_STATE_FILE    = "oshield_state.json"
DEFAULT_PROFILES_FILE = "oshield_profiles.json"
DEFAULT_ALERTS_FILE   = "oshield_alerts.json"
DEFAULT_SVC_PREFIXES  = ["svc_", "service_", "system_", "daemon_", "bot_", "monitor_"]

# GeoIP distance approximation — haversine
def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    rl = math.radians
    dlat = rl(lat2 - lat1)
    dlon = rl(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(rl(lat1)) * math.cos(rl(lat2)) * math.sin(dlon / 2) ** 2
    return 2 * R * math.asin(math.sqrt(min(1.0, a)))
