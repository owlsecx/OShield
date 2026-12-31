from __future__ import annotations

import os

from .banner import banner
from .colours import C, clr
from .config import _CFG
from .ui import _prompt_bool, clear, err, nfo, ok, print_header, warn

def module_reset_profiles():
    clear(); banner()
    print_header("Reset Profiles", "⚠")
    print()
    warn("This will permanently DELETE all learned user baselines!")
    warn("This action cannot be undone.")
    print()
    if not _prompt_bool("Are you absolutely sure?", False):
        nfo("Cancelled.")
        return

    confirm = input(clr("  [»] Type  CONFIRM  to proceed: ", C.RED)).strip()
    if confirm != "CONFIRM":
        nfo("Cancelled — confirmation mismatch.")
        return

    deleted = []
    for f in [_CFG.profiles_file, _CFG.state_file]:
        if os.path.isfile(f):
            try:
                os.remove(f)
            except OSError as e:
                err(f"Not deleted: {e}")
                continue
            deleted.append(f)

    if deleted:
        ok("Deleted: " + "  │  ".join(deleted))
    else:
        nfo("No profile files found to delete.")
