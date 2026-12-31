from __future__ import annotations

import sys
import threading
import time

from .colours import C, clr

def spinner_start(msg: str) -> threading.Event:
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    stop = threading.Event()
    if not sys.stdout.isatty():
        return stop
    def _run():
        i = 0
        while not stop.is_set():
            sys.stdout.write(f"\r  {clr(frames[i % len(frames)], C.CYAN)}  {clr(msg, C.DIM + C.WHITE)}   ")
            sys.stdout.flush()
            time.sleep(0.08)
            i += 1
        sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
        sys.stdout.flush()
    threading.Thread(target=_run, daemon=True).start()
    return stop
