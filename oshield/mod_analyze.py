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
from .ui import _prompt, _prompt_bool, _prompt_path, clear, err, nfo, ok, plain, print_header, print_kv, print_section, warn

def module_analyze():
    clear(); banner()
    print_header("Analyze Login CSV", "◈")

    csv_path = _prompt_path("CSV file path")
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
        if from_raw and not from_dt or to_raw and not to_dt:
            err("Not a date (YYYY-MM-DD).")
            return
        if from_dt or to_dt:
            before = len(rows)
            rows = [r for r in rows
                    if _dt_in_range(r, from_dt, to_dt)]
            nfo(f"Date filter: {before:,} → {len(rows):,} rows kept")

    if not rows:
        warn("No rows to process after filtering.")
        return

    cfg = _CFG
    try:
        engine = UBAEngine(cfg)
    except ValueError as e:
        err(str(e))
        nfo("Repair or remove the file, or choose Reset Profiles.")
        return

    stop = spinner_start("Analyzing login events…")
    t0 = time.time()
    try:
        engine.process(rows)
        if engine.processed:
            report = engine.finalize()
    except OSError as e:
        stop.set()
        err(f"Results cannot be saved: {e}")
        return
    finally:
        stop.set()
        time.sleep(0.1)
    if not engine.processed:
        warn("No row was analysed; the last report and the profiles stay as they are.")
        for reason, n in engine.why.items():
            if n:
                print_kv(reason.capitalize(), f"{n:,}", vc=C.ORANGE)
        if engine.why["already analysed"]:
            nfo("Every login is learned once. Use Reset Profiles to start again.")
        return
    elapsed = time.time() - t0

    print_header("Analysis Complete", "✔")

    print_section("Statistics")
    print_kv("Rows total",   f"{len(rows):,}")
    print_kv("Processed",    f"{engine.processed:,}", vc=C.GREEN)
    print_kv("Skipped",      f"{engine.skipped:,}", vc=C.DIM)
    for reason, n in engine.why.items():
        if n:
            print_kv("  " + reason, f"{n:,}", vc=C.DIM)
    print_kv("Unique users", f"{len(engine.profiles):,}")
    if engine.learning:
        print_kv("Still learning", f"{len(engine.learning)} user(s) with fewer than {cfg.min_logins} logins: not judged", vc=C.ORANGE)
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
            print(clr(f"  │  {plain(a['user']):<22}", C.CYAN + C.BOLD) +
                  clr(f"{a['timestamp'][:19]}  ", C.DIM) +
                  clr(f"{plain(a['country']):<14}", C.YELLOW) +
                  clr(f"score={a['score']:<4}", C.WHITE) +
                  bar + badge)
            for reason in a["reasons"]:
                print(clr(f"  │      ↳ {plain(reason)}", C.DIM))
        if len(engine.alerts) > 25:
            nfo(f"… and {len(engine.alerts) - 25} more — see {cfg.alerts_file}")

        ask_save_output(report, "alerts", "analysis")
    else:
        ok("No anomalies detected above threshold.")
        nfo(f"Profiles saved → {cfg.profiles_file}")

def _dt_in_range(row, from_dt, to_dt) -> bool:
    dt = parse_dt(str(row.get("timestamp") or ""), row.get("_month_first", False))
    if not dt:
        return True
    if from_dt and dt < from_dt:
        return False
    if to_dt and dt > to_dt:
        return False
    return True
