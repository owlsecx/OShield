from __future__ import annotations

import os
import time

from .badges import _badge, _risk_bar
from .banner import banner
from .colours import C, clr
from .config import _CFG
from .csv_loader import OPTIONAL_COLS, REQUIRED_COLS, load_csv, validate_csv_columns
from .engine import UBAEngine
from .output import ask_save_output
from .spinner import spinner_start
from .timeutil import parse_dt
from .ui import _prompt, _prompt_bool, clear, err, nfo, ok, print_header, print_kv, print_section, warn

def module_analyze():
    clear(); banner()
    print_header("Analyze Login CSV", "◈")

    csv_path = _prompt("CSV file path")
    if not csv_path or not os.path.isfile(csv_path):
        err("File not found.")
        return

    try:
        rows = load_csv(csv_path)
    except Exception as e:
        err(f"Cannot read CSV: {e}")
        return

    ok_cols, col_err = validate_csv_columns(rows)
    if not ok_cols:
        err(col_err)
        nfo(f"Required: {', '.join(sorted(REQUIRED_COLS))}")
        nfo(f"Optional: {', '.join(sorted(OPTIONAL_COLS))}")
        return

    nfo(f"Loaded {len(rows):,} rows from  {csv_path}")

    # Optional filters
    print()
    if _prompt_bool("Filter by date range?", False):
        from_raw = _prompt("From date (YYYY-MM-DD)", "")
        to_raw   = _prompt("To date   (YYYY-MM-DD)", "")
        from_dt  = parse_dt(from_raw + " 00:00:00") if from_raw else None
        to_dt    = parse_dt(to_raw   + " 23:59:59") if to_raw   else None
        if from_dt or to_dt:
            before = len(rows)
            rows = [r for r in rows
                    if _dt_in_range(r.get("timestamp", ""), from_dt, to_dt)]
            nfo(f"Date filter: {before:,} → {len(rows):,} rows kept")

    if not rows:
        warn("No rows to process after filtering.")
        return

    cfg = _CFG
    engine = UBAEngine(cfg)

    stop = spinner_start("Analyzing login events…")
    t0 = time.time()
    engine.process(rows)
    report = engine.finalize()
    stop.set()
    elapsed = time.time() - t0

    print_header("Analysis Complete", "✔")

    print_section("Statistics")
    print_kv("Rows total",   f"{len(rows):,}")
    print_kv("Processed",    f"{engine.processed:,}", vc=C.GREEN)
    print_kv("Skipped",      f"{engine.skipped:,}", vc=C.DIM)
    print_kv("Unique users", f"{len(engine.profiles):,}")
    print_kv("Alerts",
             f"{engine.alerted:,}",
             vc=C.RED + C.BOLD if engine.alerted else C.GREEN)
    print_kv("Duration",     f"{elapsed:.2f}s", vc=C.CYAN)
    print_kv("Saved to",     cfg.alerts_file, vc=C.YELLOW)
    print()

    if engine.alerts:
        # Sort by score descending
        top = sorted(engine.alerts, key=lambda a: -a["score"])
        print_section(f"Top Alerts  (trigger ≥ {cfg.trigger})")
        print()
        for a in top[:25]:
            badge = _badge(a["score"], cfg.trigger)
            bar   = _risk_bar(a["score"], cfg.trigger)
            print(clr(f"  │  {a['user']:<22}", C.CYAN + C.BOLD) +
                  clr(f"{a['timestamp'][:19]}  ", C.DIM) +
                  clr(f"{a['country']:<14}", C.YELLOW) +
                  clr(f"score={a['score']:<4}", C.WHITE) +
                  bar + badge)
            for reason in a["reasons"]:
                print(clr(f"  │      ↳ {reason}", C.DIM))
        if len(engine.alerts) > 25:
            nfo(f"… and {len(engine.alerts) - 25} more — see {cfg.alerts_file}")

        ask_save_output(report, "alerts", "analysis")
    else:
        ok("No anomalies detected above threshold.")
        nfo(f"Profiles saved → {cfg.profiles_file}")

def _dt_in_range(ts_raw: str, from_dt, to_dt) -> bool:
    dt = parse_dt(ts_raw)
    if not dt:
        return True
    if from_dt and dt < from_dt:
        return False
    if to_dt and dt > to_dt:
        return False
    return True
