from __future__ import annotations

import os
import re
import sys

class C:
    RED       = "\033[91m"
    GREEN     = "\033[92m"
    YELLOW    = "\033[93m"
    CYAN      = "\033[96m"
    WHITE     = "\033[97m"
    BOLD      = "\033[1m"
    RESET     = "\033[0m"
    MAGENTA   = "\033[95m"
    BLUE      = "\033[94m"
    DIM       = "\033[2m"
    ORANGE    = "\033[38;5;208m"
    TEAL      = "\033[38;5;43m"
    PINK      = "\033[38;5;213m"
    UNDERLINE = "\033[4m"

if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
    for _name in [n for n in vars(C) if n.isupper()]:
        setattr(C, _name, "")

def clr(text, *styles):
    return "".join(styles) + str(text) + C.RESET

def strip_ansi(text: str) -> str:
    return re.sub(r'\033\[[0-9;]*m', '', str(text))

def tw() -> int:
    try:
        return min(os.get_terminal_size().columns, 100)
    except Exception:
        return 80
