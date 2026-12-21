from __future__ import annotations

import os

from .banner import banner
from .config import _CFG
from .output import ask_save_output
from .storage import load_json
from .ui import clear, err, nfo, print_header, warn

def module_export_report():
    clear(); banner()
    print_header("Export Report", "◈")

    path = _CFG.alerts_file
    if not os.path.isfile(path):
        warn(f"No alert file found: {path}")
        nfo("Run analysis first.")
        return

    try:
        report = load_json(path, {})
    except Exception as e:
        err(f"Cannot read {path}: {e}")
        return

    nfo(f"Report loaded from {path}")
    nfo(f"  {report.get('stats', {}).get('alerted', 0)} alerts  │  "
        f"{len(report.get('users', {}))} users")
    ask_save_output(report, "alerts_export", "manual")
