from __future__ import annotations

import os

from .badges import _badge, _risk_bar
from .banner import banner
from .colours import C, clr
from .config import _CFG
from .model import UserBehaviorModel
from .storage import load_json
from .timeutil import parse_dt
from .ui import _prompt, _prompt_bool, clear, err, nfo, now_str, ok, plain, print_header, print_kv, print_section, warn

def module_simulate():
    clear(); banner()
    print_header("Simulate Login Event", "◈")

    path = _CFG.profiles_file
    if not os.path.isfile(path):
        warn("No profiles found. Run analysis first.")
        return

    try:
        profiles = load_json(path, {})
    except ValueError as e:
        err(str(e))
        return

    user = _prompt("Username to simulate")
    if user not in profiles:
        err(f"User '{user}' not found in profiles.")
        nfo(f"Available (first 10): {', '.join(list(profiles.keys())[:10])}")
        return

    print()
    nfo("Enter simulated login details:")
    ts_raw  = _prompt("Timestamp (YYYY-MM-DD HH:MM:SS)", now_str())
    ip      = _prompt("IP address", "1.2.3.4")
    country = _prompt("Country", "US")
    device  = _prompt("User-Agent / Device", "")
    lat_s   = _prompt("Latitude  (optional)", "")
    lon_s   = _prompt("Longitude (optional)", "")
    failed  = _prompt_bool("Failed login?", False)

    dt = parse_dt(ts_raw)
    if not dt:
        err("Invalid timestamp format.")
        return

    lat = lon = None
    try:
        if lat_s and lon_s:
            lat, lon = float(lat_s), float(lon_s)
    except ValueError:
        err("Coordinates are not numbers.")
        return

    model = UserBehaviorModel.from_dict(
        profiles[user].get("model", {}),
        baseline_window=_CFG.baseline_window,
        decay_half_life_hours=_CFG.decay_half_life_hours,
    )

    total_logins = profiles[user].get("total", 0)
    if total_logins < _CFG.min_logins:
        warn(f"User has only {total_logins} logins — below min_logins={_CFG.min_logins}. Scoring anyway…")

    score, reasons = model.score(
        hour=dt.hour, weekday=dt.weekday(),
        country=country, ip=ip, device=device,
        login_dt=dt, lat=lat, lon=lon, cfg=_CFG, failed=failed
    )

    print()
    print_header(f"Simulation Result for  {user}", "★")
    print_section("Event Details")
    print_kv("User",       user)
    print_kv("Timestamp",  ts_raw)
    print_kv("IP",         ip)
    print_kv("Country",    country)
    print_kv("Device",     device or "—")
    print_kv("Hour",       f"{dt.hour:02d}:xx  (weekday={dt.weekday()})")
    print_kv("Coordinates",f"{lat}, {lon}" if lat is not None else "—")
    print()
    print_section("Score")
    bar = _risk_bar(score, _CFG.trigger, width=30)
    badge = _badge(score, _CFG.trigger)
    print(clr(f"  │  Score: {score:<5}", C.WHITE + C.BOLD) + bar + badge)
    print()
    if reasons:
        print_section("Triggered Rules")
        for r in reasons:
            print(clr(f"  │    ↳ {plain(r)}", C.YELLOW))
    else:
        ok("No anomaly rules triggered.")
    print()
    print_kv("Alert triggered?",
             "YES" if score >= _CFG.trigger else "NO",
             vc=C.RED + C.BOLD if score >= _CFG.trigger else C.GREEN)
