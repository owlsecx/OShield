from __future__ import annotations

from .banner import banner
from .config import _CFG
from .ui import _prompt_bool, _prompt_float, _prompt_int, _prompt_path, clear, ok, print_header, print_kv, print_section

def module_settings():
    clear(); banner()
    print_header("Settings", "◈")
    print()

    cfg = _CFG

    print_section("Engine")
    print_kv("Baseline window",       cfg.baseline_window)
    print_kv("Decay half-life (h)",   cfg.decay_half_life_hours)
    print_kv("Min logins",            cfg.min_logins)
    print_kv("Alert trigger score",   cfg.trigger)
    print()

    print_section("Temporal / Night")
    print_kv("Night start",           f"{cfg.night_start:02d}:00")
    print_kv("Night end",             f"{cfg.night_end:02d}:00")
    print_kv("Night score",           cfg.night_score)
    print()

    print_section("Geographic")
    print_kv("Rare threshold",        f"{cfg.rare_threshold * 100:.0f}%")
    print_kv("Rare score",            cfg.rare_score)
    print()

    print_section("KDE")
    print_kv("KDE threshold",         cfg.kde_threshold)
    print_kv("KDE score",             cfg.kde_score)
    print()

    print_section("Velocity")
    print_kv("Velocity window (min)", cfg.velocity_window_min)
    print_kv("Velocity threshold",    cfg.velocity_threshold)
    print_kv("Velocity score",        cfg.velocity_score)
    print()

    print_section("Device / Travel / Failed logins")
    print_kv("New device score",      cfg.new_device_score)
    print_kv("Failed streak score",   cfg.failed_streak_score)
    print_kv("Impossible travel km/h",cfg.impossible_travel_kmh)
    print_kv("Impossible travel score",cfg.impossible_travel_score)
    print()

    print_section("Files")
    print_kv("State file",            cfg.state_file)
    print_kv("Profiles file",         cfg.profiles_file)
    print_kv("Alerts file",           cfg.alerts_file)
    print()

    if not _prompt_bool("Edit settings?"):
        return

    print()
    print_section("Engine")
    cfg.baseline_window       = max(1, _prompt_int("Baseline window",    cfg.baseline_window))
    cfg.decay_half_life_hours = _prompt_int("Decay half-life (hours)",   cfg.decay_half_life_hours)
    cfg.min_logins            = _prompt_int("Min logins before scoring",  cfg.min_logins)
    cfg.trigger               = _prompt_int("Alert trigger score",        cfg.trigger)

    print_section("Temporal")
    cfg.night_start = _prompt_int("Night start hour (0-23)",      cfg.night_start) % 24
    cfg.night_end   = _prompt_int("Night end   hour (0-23)",      cfg.night_end) % 24
    cfg.night_score = _prompt_int("Night login score",            cfg.night_score)

    print_section("Geographic")
    cfg.rare_threshold = _prompt_float("Rare threshold (0.0-1.0)",  cfg.rare_threshold)
    cfg.rare_score     = _prompt_int("Rare country score",           cfg.rare_score)

    print_section("KDE")
    cfg.kde_threshold = _prompt_float("KDE threshold",               cfg.kde_threshold)
    cfg.kde_score     = _prompt_int("KDE anomaly score",             cfg.kde_score)

    print_section("Velocity")
    cfg.velocity_window_min  = _prompt_int("Velocity window (min)",      cfg.velocity_window_min)
    cfg.velocity_threshold   = _prompt_int("Max logins in window",       cfg.velocity_threshold)
    cfg.velocity_score       = _prompt_int("Velocity score",             cfg.velocity_score)

    print_section("Device / Travel")
    cfg.new_device_score         = _prompt_int("New device score",           cfg.new_device_score)
    cfg.failed_streak_score      = _prompt_int("Failed streak score",        cfg.failed_streak_score)
    cfg.impossible_travel_kmh    = _prompt_float("Max speed (km/h)",          cfg.impossible_travel_kmh)
    cfg.impossible_travel_score  = _prompt_int("Impossible travel score",    cfg.impossible_travel_score)

    print_section("Files")
    cfg.state_file    = _prompt_path("State file",    cfg.state_file)
    cfg.profiles_file = _prompt_path("Profiles file", cfg.profiles_file)
    cfg.alerts_file   = _prompt_path("Alerts file",   cfg.alerts_file)

    print()
    ok("Settings updated for this session.")
