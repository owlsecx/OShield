from __future__ import annotations

from .colours import C, clr, strip_ansi, tw

def show_help():
    w = min(tw(), 84)
    inner = w - 4

    def _top():   print(clr("╔══" + "═" * inner + "══╗", C.CYAN))
    def _mid():   print(clr("╠══" + "═" * inner + "══╣", C.CYAN))
    def _bot():   print(clr("╚══" + "═" * inner + "══╝", C.CYAN))
    def _sep():   print(clr("║  " + "─" * inner + "  ║", C.DIM))
    def _blank(): print(clr("║  " + " " * inner + "  ║", C.CYAN))

    def _title(text):
        raw = strip_ansi(text)
        pad = inner - len(raw)
        print(clr("║  ", C.CYAN) + clr(text, C.YELLOW + C.BOLD) + " " * max(pad, 0) + clr("  ║", C.CYAN))

    def _line(text, color=C.WHITE):
        raw = strip_ansi(text)
        pad = inner - len(raw)
        print(clr("║  ", C.CYAN) + clr(text, color) + " " * max(pad, 0) + clr("  ║", C.CYAN))

    print()
    _top()
    _line(f"{'OShield  —  Help & Usage Guide':^{inner}}", C.CYAN + C.BOLD)
    _mid()
    _blank()

    # DESCRIPTION
    _title("  ◈  DESCRIPTION")
    _sep()
    _line("  OShield is a UEBA (User and Entity Behavior Analytics)")
    _line("  engine that detects anomalous login behavior using:")
    _line("    • 2D Kernel Density Estimation (hour × weekday)")
    _line("    • Geographic country frequency analysis")
    _line("    • Night/off-hours detection")
    _line("    • Login velocity / burst detection")
    _line("    • Impossible travel detection (geo velocity)")
    _line("    • Per-user adaptive baselines with decay weighting")
    _blank()

    # MODES
    _title("  ◈  MENU MODULES")
    _sep()
    modes = [
        ("[1] Analyze CSV",      "Process login log, detect anomalies, build profiles"),
        ("[2] View Alerts",      "Show last alert report with scores and reasons"),
        ("[3] View Profiles",    "Inspect per-user behavioral baselines"),
        ("[4] Export Report",    "Save alerts to TXT / JSON / CSV / HTML"),
        ("[5] Simulate Event",   "Test a single login event against a user profile"),
        ("[6] Reset Profiles",   "Wipe all learned baselines"),
        ("[7] Settings",         "Thresholds, scoring weights, file paths"),
        ("[H] Help",             "This help page"),
        ("[0] Exit",             "Quit OShield"),
    ]
    for mod, desc in modes:
        _line(f"  {mod:<22} ─  {desc}")
    _blank()

    # CSV FORMAT
    _title("  ◈  INPUT CSV FORMAT")
    _sep()
    _line("  Required columns:")
    _line("    username   │  timestamp         │  ip        │  country")
    _line("  Optional columns:")
    _line("    user_agent │  device_id         │  status    │  city, lat, lon")
    _line("")
    _line("  Timestamp formats accepted:")
    _line("    ISO 8601  :  2024-06-15T22:31:00Z")
    _line("    Standard  :  2024-06-15 22:31:00")
    _blank()

    # SCORING
    _title("  ◈  SCORING ENGINE")
    _sep()
    scores = [
        ("Temporal KDE anomaly",   "density < 0.002",   "+40  pts", C.CYAN),
        ("Rare country",           "< 5% of history",   "+30  pts", C.YELLOW),
        ("Night login",            "00:00 – 06:00",     "+15  pts", C.ORANGE),
        ("Login velocity burst",   "> 5 logins/10 min", "+25  pts", C.MAGENTA),
        ("Impossible travel",      "geo velocity check","+50  pts", C.RED),
        ("New device / UA",        "first seen flag",   "+20  pts", C.BLUE),
        ("Failed login streak",    "3+ consecutive",    "+20  pts", C.RED),
    ]
    for name, cond, score, col in scores:
        _line(f"  {clr(name, col):<30}  {cond:<26}  {clr(score, C.WHITE)}")
    _blank()
    _line(f"  Alert triggered when total score  ≥  {clr('60 (default)', C.RED + C.BOLD)}")
    _blank()

    # OUTPUT
    _title("  ◈  OUTPUT FILES")
    _sep()
    _line("  oshield_alerts.json    — structured alert report")
    _line("  oshield_profiles.json  — per-user behavior profiles")
    _line("  oshield_state.json     — last processed timestamp")
    _line("")
    _line("  Export formats:  TXT  │  JSON  │  CSV  │  HTML  │  All")
    _line("  Output path:     chosen by you at save time")
    _blank()

    # COMMAND LINE
    _title("  ◈  COMMAND LINE")
    _sep()
    _line("  --self-test   offline check of the engine")
    _line("  --version     show the version")
    _line("  --help        this page")
    _blank()

    # REQUIREMENTS
    _title("  ◈  REQUIREMENTS")
    _sep()
    _line("  Python 3.8+  (no external packages required)")
    _blank()

    # TIPS
    _title("  ◈  TIPS")
    _sep()
    _line("  • Profiles improve with more historical data")
    _line("  • Decay half-life = 336h (14 days) by default")
    _line("  • Service accounts are auto-skipped (svc_, system_…)")
    _line("  • Use [5] Simulate Event to tune thresholds safely")
    _line("  • Rows may be in any order; every login is learned once")
    _line("  • Failed logins (status) are judged but never learned")
    _line("  • Times without a zone count as UTC")
    _blank()

    # DISCLAIMER
    _title("  ◈  LEGAL DISCLAIMER")
    _sep()
    _line("  Use OShield ONLY on systems you own or have explicit")
    _line("  written authorization to monitor. Unauthorized")
    _line("  monitoring of user activity may be illegal.")
    _line("  The author holds NO liability for misuse.")
    _blank()
    _bot()
    print()
