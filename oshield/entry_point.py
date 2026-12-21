from __future__ import annotations

import argparse
import signal
import sys

from .banner import banner
from .colours import C, clr
from .constants import VERSION
from .help_text import show_help
from .menu import main_menu
from .self_test import run_self_test


def _sig_handler(sig, frame):
    print(clr("\n\n  [!] Interrupted — owlsec.org  🦉\n", C.YELLOW))
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT,  _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)

    _ap = argparse.ArgumentParser(prog="OShield", add_help=False)
    _ap.add_argument("--self-test", dest="self_test", action="store_true")
    _ap.add_argument("--help", "-h", action="store_true")
    _ap.add_argument("--version", action="store_true")
    _args, _ = _ap.parse_known_args()
    if _args.version:
        print(f"OShield v{VERSION}"); sys.exit(0)
    if _args.self_test:
        sys.exit(run_self_test())
    if _args.help or (len(sys.argv) > 1 and sys.argv[1].lower() in ("help",)):
        banner()
        show_help()
        sys.exit(0)
    try:
        main_menu()
    except SystemExit:
        pass
    except EOFError:
        print(clr("\n\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN + C.BOLD))
        sys.exit(0)
    except Exception as e:
        print(clr(f"\n  [✘] Fatal error: {e}", C.RED))
        import traceback
        traceback.print_exc()
        sys.exit(1)
