from __future__ import annotations

from .colours import C, clr

def _badge(score: int, trigger: int) -> str:
    if score >= trigger:
        return clr("  ● ALERT  ", C.RED + C.BOLD)
    if score >= trigger * 0.7:
        return clr("  ◐ WARN   ", C.ORANGE)
    return clr("  ○ OK     ", C.GREEN)

def _risk_bar(score: int, trigger: int, width: int = 20) -> str:
    ratio = min(score / max(trigger, 1), 1.0)
    filled = int(ratio * width)
    col = C.RED if ratio >= 1.0 else (C.YELLOW if ratio >= 0.7 else C.GREEN)
    return clr("█" * filled, col) + clr("░" * (width - filled), C.DIM)
