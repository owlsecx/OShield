from __future__ import annotations

import sys
import time

from .banner import banner
from .colours import C, clr, tw
from .help_text import show_help
from .mod_alerts import module_view_alerts
from .mod_analyze import module_analyze
from .mod_export import module_export_report
from .mod_profiles import module_view_profiles
from .mod_reset import module_reset_profiles
from .mod_settings import module_settings
from .mod_simulate import module_simulate
from .ui import clear, err, now_str, pause

MENU = [
    ("1", "Analyze CSV",       "Process login log — detect anomalies",      C.GREEN),
    ("2", "View Alerts",       "Show last alert report",                     C.RED),
    ("3", "View Profiles",     "Inspect per-user behavioral baselines",      C.CYAN),
    ("4", "Export Report",     "Save alerts to TXT / JSON / CSV",            C.TEAL),
    ("5", "Simulate Event",    "Test a login against a user profile",        C.BLUE),
    ("6", "Reset Profiles",    "Wipe all learned baselines",                 C.ORANGE),
    ("7", "Settings",          "Thresholds, scoring weights, file paths",    C.YELLOW),
    ("H", "Help",              "Usage guide, CSV format, scoring rules",     C.MAGENTA),
    ("0", "Exit",              "Quit OShield",                               C.RED),
]
def main_menu():
    while True:
        clear()
        banner()
        w = tw()

        print(clr(f"  {now_str()}", C.DIM))
        print()
        print(clr("  ┌─ MODULES " + "─" * (w - 13) + "┐", C.CYAN))
        for key, label, desc, col in MENU:
            entry_label = clr(f"[{key}]", col)
            entry_desc  = clr(f"  {label:<22}", C.WHITE + C.BOLD) + clr(f"─  {desc}", C.DIM)
            print(clr("  │  ", C.CYAN) + entry_label + entry_desc)
        print(clr("  └" + "─" * (w - 4) + "┘", C.CYAN))
        print()

        try:
            choice = input(clr("  [»] Select option: ", C.YELLOW)).strip().upper()
        except EOFError:
            print(clr("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN + C.BOLD))
            sys.exit(0)

        if   choice == "0":
            print(clr("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN + C.BOLD))
            sys.exit(0)
        elif choice == "H": clear(); banner(); show_help(); pause()
        elif choice == "1": module_analyze();       pause()
        elif choice == "2": module_view_alerts();   pause()
        elif choice == "3": module_view_profiles(); pause()
        elif choice == "4": module_export_report(); pause()
        elif choice == "5": module_simulate();      pause()
        elif choice == "6": module_reset_profiles();pause()
        elif choice == "7": module_settings();      pause()
        else:
            err("Invalid option. Type H for help.")
            time.sleep(1)
