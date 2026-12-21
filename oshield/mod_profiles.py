from __future__ import annotations

import os

from .banner import banner
from .colours import C, clr
from .config import _CFG
from .storage import load_json
from .ui import clear, err, nfo, print_header, warn

def module_view_profiles():
    clear(); banner()
    print_header("User Behavior Profiles", "◈")

    path = _CFG.profiles_file
    if not os.path.isfile(path):
        warn(f"No profiles file found: {path}")
        nfo("Run analysis first.")
        return

    try:
        profiles = load_json(path, {})
    except Exception as e:
        err(f"Cannot read {path}: {e}")
        return

    if not profiles:
        warn("Profiles file is empty.")
        return

    sorted_users = sorted(profiles.items(),
                          key=lambda kv: kv[1].get("total", 0), reverse=True)
    nfo(f"{len(sorted_users)} user profiles loaded")
    print()

    # Optional filter
    q = input(clr("  [?] Filter by username (Enter to show all): ", C.YELLOW)).strip().lower()
    if q:
        sorted_users = [(u, d) for u, d in sorted_users if q in u.lower()]
        nfo(f"Filtered to {len(sorted_users)} profiles")

    page_size = 30
    for user, data in sorted_users[:page_size]:
        total    = data.get("total", 0)
        last_ts  = data.get("last_ts", "—")[:19]
        last_c   = data.get("last_country", "—")
        model_d  = data.get("model", {})
        kde_s    = len(model_d.get("kde", {}).get("samples", []))
        countries = model_d.get("countries", {})
        devices   = model_d.get("devices", {})
        top_c    = sorted(countries.items(), key=lambda x: -x[1])[:4]
        top_d    = sorted(devices.items(),   key=lambda x: -x[1])[:2]
        top_c_str = "  ".join(clr(f"{c}({v:.0f})", C.YELLOW) for c, v in top_c)
        top_d_str = "  ".join(clr(f"{d[:30]}({v:.0f})", C.BLUE) for d, v in top_d)

        print(clr(f"  │  {user:<24}", C.WHITE + C.BOLD) +
              clr(f"logins={total:<7}", C.GREEN) +
              clr(f"kde={kde_s:<6}", C.CYAN) +
              clr(f"last={last_ts}  {last_c}", C.DIM))
        if top_c_str:
            print(clr("  │    countries: ", C.DIM) + top_c_str)
        if top_d_str:
            print(clr("  │    devices:   ", C.DIM) + top_d_str)

    if len(sorted_users) > page_size:
        nfo(f"… {len(sorted_users) - page_size} more profiles in {path}")
