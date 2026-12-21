from __future__ import annotations

import math
from typing import Dict, List, Tuple

def _gaussian(u: float) -> float:
    return math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)

class SimpleKDE2D:
    """Weighted 2D KDE with circular distance on hour axis."""

    def __init__(self, bw_hour: float = 1.5, bw_weekday: float = 1.0):
        self.samples: List[Tuple[float, float, float]] = []
        self.bw_hour    = bw_hour
        self.bw_weekday = bw_weekday

    def add(self, hour: float, weekday: float, weight: float = 1.0):
        self.samples.append((float(hour), float(weekday), float(weight)))

    def density(self, hour: float, weekday: float) -> float:
        if not self.samples:
            return 0.0
        total = 0.0
        for sh, sw, wt in self.samples:
            dh = min(abs(hour - sh), 24.0 - abs(hour - sh)) / self.bw_hour
            dw = abs(weekday - sw) / self.bw_weekday
            total += wt * _gaussian(dh) * _gaussian(dw)
        return total / max(1.0, len(self.samples))

    def to_dict(self) -> Dict:
        return {"bw_hour": self.bw_hour, "bw_weekday": self.bw_weekday,
                "samples": self.samples}

    @classmethod
    def from_dict(cls, d: Dict) -> "SimpleKDE2D":
        k = cls(bw_hour=d.get("bw_hour", 1.5), bw_weekday=d.get("bw_weekday", 1.0))
        for s in d.get("samples", []):
            k.samples.append((float(s[0]), float(s[1]), float(s[2])))
        return k
