from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

_DT_FMTS = [
    None,  # fromisoformat
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%d/%m/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M:%S",
]

def parse_dt(ts: str) -> Optional[datetime]:
    if not ts:
        return None
    ts = ts.strip()
    for fmt in _DT_FMTS:
        try:
            if fmt is None:
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            else:
                dt = datetime.strptime(ts, fmt).replace(tzinfo=timezone.utc)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except Exception:
            pass
    return None

def iso(dt: Optional[datetime]) -> str:
    if not dt:
        return ""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()

def is_service_account(username: str, prefixes: List[str]) -> bool:
    u = (username or "").lower()
    return any(u.startswith(p.lower()) for p in prefixes)
