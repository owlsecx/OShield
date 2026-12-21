from __future__ import annotations

import csv
from typing import Dict, List, Tuple

REQUIRED_COLS = {"username", "timestamp", "ip", "country"}
OPTIONAL_COLS = {"user_agent", "device_id", "status", "city", "lat", "lon"}

def load_csv(path: str) -> List[Dict]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        return [row for row in reader]

def validate_csv_columns(rows: List[Dict]) -> Tuple[bool, str]:
    if not rows:
        return False, "CSV is empty."
    have = set(rows[0].keys())
    missing = REQUIRED_COLS - have
    if missing:
        return False, f"Missing required columns: {', '.join(sorted(missing))}"
    return True, ""
