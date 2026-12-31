from __future__ import annotations

import argparse
import sys

from .banner import banner
from .colours import C, clr
from .constants import VERSION
from .help_text import show_help
from .interrupt import single_interrupt
from .menu import main_menu
from .self_test import run_self_test


def main():
    _ap = argparse.ArgumentParser(prog="OShield", add_help=False)
    _ap.add_argument("--self-test", dest="self_test", action="store_true")
    _ap.add_argument("--help", "-h", action="store_true")
    _ap.add_argument("--version", action="store_true")
    _ap.add_argument("topic", nargs="?", choices=["help"])
    _args = _ap.parse_args()
    if _args.version:
        print(f"OShield v{VERSION}"); sys.exit(0)
    if _args.self_test:
        sys.exit(run_self_test())
    if _args.help or _args.topic:
        banner()
        show_help()
        sys.exit(0)
    single_interrupt()
    try:
        main_menu()
    except KeyboardInterrupt:
        print(clr("\n\n  [!] Interrupted — owlsec.org  🦉\n", C.YELLOW))
        sys.exit(130)
    except EOFError:
        print(clr("\n\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
        sys.exit(0)
