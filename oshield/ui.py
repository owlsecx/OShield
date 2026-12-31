from __future__ import annotations

import os
import sys
from datetime import datetime

from .colours import C, clr, tw

def clear():
    if sys.stdout.isatty():
        print("\033[H\033[2J\033[3J", end="", flush=True)

def pause():
    input(clr("\n  [↩] Press Enter to continue…", C.YELLOW))

def print_header(title: str, icon: str = "◈"):
    w = tw()
    print()
    print(clr("╔" + "═" * (w - 2) + "╗", C.CYAN))
    label = f"  {icon}  {title}"
    pad = w - 2 - len(label)
    print(clr("║", C.CYAN) + clr(label, C.BOLD + C.CYAN) + " " * max(pad, 0) + clr("║", C.CYAN))
    print(clr("╚" + "═" * (w - 2) + "╝", C.CYAN))
    print()

def print_section(label: str):
    w = tw()
    line = f"  ┌─ {label} "
    pad = w - len(line) - 1
    print(clr(line + "─" * max(pad, 0), C.YELLOW))

def print_kv(key: str, val, key_w: int = 26, vc=None):
    if val is None or str(val).strip() == "":
        return
    vc = vc or C.WHITE
    print(clr(f"  │  {key:<{key_w}}", C.CYAN) + clr(plain(val), vc))

def ok(msg: str):
    print(clr(f"  [✔] {msg}", C.GREEN))

def err(msg: str):
    print(clr(f"  [✘] {msg}", C.RED))

def warn(msg: str):
    print(clr(f"  [!] {msg}", C.YELLOW))

def nfo(msg: str):
    print(clr(f"  [»] {msg}", C.CYAN))

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def plain(text) -> str:
    """A log can hold control characters that would change the terminal."""
    return "".join(ch if ch.isprintable() else "·" for ch in str(text))

def _prompt_path(label: str, default: str = "") -> str:
    """A path as typed, dragged into the window (quotes) or with ~."""
    return os.path.expanduser(_prompt(label, default).strip("'\""))

def _prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    val = input(clr(f"  [»] {label}{hint}: ", C.YELLOW)).strip()
    return val if val else default

def _prompt_int(label: str, default: int) -> int:
    raw = _prompt(label, str(default))
    try:
        return max(0, int(raw))
    except Exception:
        return default

def _prompt_float(label: str, default: float) -> float:
    raw = _prompt(label, str(default))
    try:
        return float(raw)
    except Exception:
        return default

def _prompt_bool(label: str, default: bool = False) -> bool:
    d = "Y/n" if default else "y/N"
    raw = input(clr(f"  [»] {label} [{d}]: ", C.YELLOW)).strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes", "1", "true")
