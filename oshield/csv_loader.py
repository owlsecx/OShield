from __future__ import annotations

import csv
import io
import re
from typing import Dict, List, Tuple

REQUIRED_COLS = {"username", "timestamp", "ip", "country"}
OPTIONAL_COLS = {"user_agent", "device_id", "status", "city", "lat", "lon"}

def load_csv(path: str) -> List[Dict]:
    """Rows with lower-case column names; comma, semicolon or tab between them."""
    with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        text = f.read()
    first = text.split("\n", 1)[0]
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=first.count))
    reader.fieldnames = [(n or "").strip().lower().replace(" ", "_") for n in reader.fieldnames or []]
    rows = [row for row in reader if any(isinstance(v, str) and v.strip() for v in row.values())]
    # 01/13/2026 somewhere in the log proves that the month comes first
    if any(int(m[1]) > 12 for m in (re.match(r"\s*\d{1,2}/(\d{1,2})/\d{4}", str(r.get("timestamp") or "")) for r in rows) if m):
        for r in rows:
            r["_month_first"] = True
    return rows

def validate_csv_columns(rows: List[Dict]) -> Tuple[bool, str]:
    if not rows:
        return False, "CSV is empty."
    have = {k for k in rows[0] if k}
    missing = REQUIRED_COLS - have
    if missing:
        return False, f"Missing required columns: {', '.join(sorted(missing))}"
    return True, ""
