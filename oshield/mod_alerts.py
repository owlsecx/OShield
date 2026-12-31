from __future__ import annotations

import os

from .badges import _badge, _risk_bar
from .banner import banner
from .colours import C, clr
from .config import _CFG
from .storage import load_json
from .ui import clear, err, nfo, ok, plain, print_header, print_kv, print_section, warn

def module_view_alerts():
    clear(); banner()
    print_header("Alert Report", "◈")

    path = _CFG.alerts_file
    if not os.path.isfile(path):
        warn(f"No alert file found: {path}")
        nfo("Run analysis first.")
        return

    try:
        report = load_json(path, {})
    except ValueError as e:
        err(str(e))
        return

    stats = report.get("stats", {})
    print_section("Run Statistics")
    print_kv("Generated",  report.get("generated", "—")[:19])
    print_kv("Processed",  stats.get("processed", "—"), vc=C.GREEN)
    print_kv("Skipped",    stats.get("skipped", "—"), vc=C.DIM)
    print_kv("Alerted",    stats.get("alerted", "—"),
             vc=C.RED + C.BOLD if stats.get("alerted", 0) else C.GREEN)
    print()

    users = report.get("users", {})
    if not users:
        ok("No alerts in this report.")
        return

    print_section(f"Alerted Users  ({len(users)} users)")
    for user, data in users.items():
        print()
        print(clr(f"  ┌─ {plain(user)}", C.CYAN + C.BOLD) +
              clr(f"  ({data['count']} alerts)", C.WHITE))
        for a in data.get("alerts", [])[:15]:
            badge = _badge(a["score"], _CFG.trigger)
            bar   = _risk_bar(a["score"], _CFG.trigger, width=15)
            print(clr("  │  ", C.YELLOW) +
                  clr(f"{a['timestamp'][:19]}  ", C.DIM) +
                  clr(f"{plain(a['ip']):<16}", C.WHITE) +
                  clr(f"{plain(a['country']):<14}", C.YELLOW) +
                  bar +
                  clr(f"  score={a['score']:<4}", C.CYAN) + badge)
            for r in a.get("reasons", []):
                print(clr("  │      ↳ ", C.YELLOW) + clr(plain(r), C.DIM))
        if data["count"] > 15:
            nfo(f"  … {data['count'] - 15} more alerts for {user}")
