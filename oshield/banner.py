from __future__ import annotations

from .constants import VERSION
from .colours import C, clr, strip_ansi, tw

def banner():
    w = tw()
    print()
    print(clr("╔" + "═" * (w - 2) + "╗", C.CYAN))

    logo = [
        r"  ██████╗ ███████╗██╗  ██╗██╗███████╗██╗     ██████╗ ",
        r"  ██╔═══██╗██╔════╝██║  ██║██║██╔════╝██║     ██╔══██╗",
        r"  ██║   ██║███████╗███████║██║█████╗  ██║     ██║  ██║",
        r"  ██║   ██║╚════██║██╔══██║██║██╔══╝  ██║     ██║  ██║",
        r"  ╚██████╔╝███████║██║  ██║██║███████╗███████╗██████╔╝",
        r"   ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═════╝",
    ]
    for line in logo:
        pad = max(w - 2 - len(line), 0)
        print(clr("║", C.CYAN) + clr(line, C.CYAN, C.BOLD) + " " * pad + clr("║", C.CYAN))

    def _row(text, color=C.WHITE):
        raw = strip_ansi(text)
        pad = max(w - 2 - len(raw), 0)
        print(clr("║", C.CYAN) + text + " " * pad + clr("║", C.CYAN))

    print(clr("╠" + "═" * (w - 2) + "╣", C.CYAN))
    _row(clr("  Login Behavior Anomaly Engine — UEBA Platform  " + VERSION, C.MAGENTA + C.BOLD))
    _row(clr("  KDE · Temporal · Geo · Velocity · Device · Decay Weighting", C.WHITE))
    print(clr("╠" + "═" * (w - 2) + "╣", C.CYAN))
    _row(clr(f"  Developer: ", C.DIM) + clr("khaled.s.haddad", C.CYAN) +
         clr("   │   Website: ", C.DIM) + clr("owlsec.org", C.CYAN))
    print(clr("╚" + "═" * (w - 2) + "╝", C.CYAN))
    print()
