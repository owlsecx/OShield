from __future__ import annotations

from datetime import datetime, timezone

from .banner import banner
from .colours import C, clr
from .config import UBAConfig
from .constants import VERSION
from .kde import SimpleKDE2D
from .model import UserBehaviorModel
from .ui import err, ok

def run_self_test() -> int:
    """Offline sandboxed self-test — KDE/UEBA math, no log ingestion."""
    banner()
    print(clr("  OShield Self-Test  (offline / sandboxed)", C.CYAN + C.BOLD))
    print()
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1; ok(name)
        else:
            failed += 1; err(name)

    check("VERSION set", bool(VERSION))
    try:
        kde = SimpleKDE2D()
        # feed a few points
        for h, d in [(9, 1), (9, 1), (10, 1), (9, 2)]:
            kde.add(h, d)
        dens = kde.density(9, 1)
        check("KDE density numeric", isinstance(dens, (int, float)))
    except Exception as e:
        check(f"KDE density ({e})", False)
    try:
        model = UserBehaviorModel()
        now = datetime.now(timezone.utc)
        model.add_event(now, 9, 1, "KW", "10.0.0.1", "laptop")
        score, reasons = model.score(3, 1, "RU", "1.2.3.4", "phone", now, None, None, UBAConfig())
        check("UserBehaviorModel scores event", isinstance(score, int))
        check("new country and device are noticed", score >= 50)
        usual, why = model.score(9, 1, "KW", "10.0.0.1", "laptop", now, None, None, UBAConfig())
        check("the usual login is not", usual == 0 and not why)
    except Exception as e:
        check(f"UserBehaviorModel ({e})", False)
    print()
    if failed == 0:
        ok(f"ALL {passed} CHECKS PASSED — UEBA engine healthy.")
        return 0
    err(f"{failed} FAILED, {passed} passed.")
    return 1
