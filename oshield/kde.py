from __future__ import annotations

import math
from typing import Dict, Tuple

def _gaussian(u: float) -> float:
    return math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)

class SimpleKDE2D:
    """Weighted 2D KDE over hour × weekday; both run in a circle (23 → 0,
    Sunday → Monday). The density is a share of all weights, so it does not
    depend on how old the whole log is."""

    def __init__(self, bw_hour: float = 1.5, bw_weekday: float = 1.0):
        self.cells: Dict[Tuple[int, int], float] = {}
        self.bw_hour    = bw_hour
        self.bw_weekday = bw_weekday

    def add(self, hour: int, weekday: int, weight: float = 1.0):
        self.cells[hour, weekday] = self.cells.get((hour, weekday), 0.0) + weight

    def density(self, hour: float, weekday: float) -> float:
        whole = sum(self.cells.values())
        if whole <= 0:
            return 0.0
        total = 0.0
        for (sh, sw), wt in self.cells.items():
            dh = min(abs(hour - sh), 24.0 - abs(hour - sh)) / self.bw_hour
            dw = min(abs(weekday - sw), 7.0 - abs(weekday - sw)) / self.bw_weekday
            total += wt * _gaussian(dh) * _gaussian(dw)
        return total / whole
