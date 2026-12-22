from __future__ import annotations

import math
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from typing import TYPE_CHECKING as _TYPE_CHECKING

from .constants import SCHEMA_VER, _haversine_km
from .kde import SimpleKDE2D
from .timeutil import iso, parse_dt

if _TYPE_CHECKING:
    from .config import UBAConfig

class UserBehaviorModel:
    def __init__(self, baseline_window: int = 200, decay_half_life_hours: int = 336):
        self.baseline_window       = baseline_window
        self.decay_half_life_hours = decay_half_life_hours
        self.events: deque         = deque(maxlen=baseline_window)
        self.countries: Dict[str, float]   = defaultdict(float)
        self.devices:   Dict[str, float]   = defaultdict(float)
        self.ips:       Dict[str, float]   = defaultdict(float)
        self.kde        = SimpleKDE2D()
        # velocity tracking: list of ISO timestamps (last 60 min window)
        self.recent_ts: deque = deque(maxlen=100)
        # last event geo (lat, lon, timestamp) for impossible travel
        self.last_geo: Optional[Tuple[float, float, str]] = None

    def decay_weight(self, event_dt: datetime, now_dt: datetime) -> float:
        hours = abs((now_dt - event_dt).total_seconds()) / 3600.0
        return math.exp(-math.log(2) * hours / max(self.decay_half_life_hours, 1))

    def add_event(self, dt: datetime, hour: int, weekday: int,
                  country: str, ip: str, device: str, now_dt: datetime,
                  lat: Optional[float] = None, lon: Optional[float] = None):
        w = self.decay_weight(dt, now_dt)
        self.events.append({
            "ts": iso(dt), "hour": hour, "weekday": weekday,
            "country": country, "ip": ip, "device": device, "w": w
        })
        self.countries[country] += w
        if ip:
            self.ips[ip] += w
        if device:
            self.devices[device] += w
        self.kde.add(hour, weekday, weight=w)
        self.recent_ts.append(iso(dt))
        if lat is not None and lon is not None:
            self.last_geo = (lat, lon, iso(dt))

    def score(self, hour: int, weekday: int, country: str,
              ip: str, device: str,
              login_dt: datetime,
              lat: Optional[float], lon: Optional[float],
              cfg: "UBAConfig") -> Tuple[int, List[str]]:
        total = 0
        reasons = []

        # ── KDE temporal density ──
        d = self.kde.density(hour, weekday)
        if d < cfg.kde_threshold:
            total += cfg.kde_score
            reasons.append(f"Temporal density anomaly  (kde={d:.5f}  threshold={cfg.kde_threshold})")

        # ── Rare country ──
        if country and self.countries:
            ctotal = sum(self.countries.values())
            cr = self.countries.get(country, 0.0) / max(ctotal, 1e-9)
            if cr < cfg.rare_threshold:
                total += cfg.rare_score
                reasons.append(f"Rare country: {country}  ({cr*100:.1f}% of login history)")

        # ── Night login ──
        if cfg.night_start <= hour < cfg.night_end:
            total += cfg.night_score
            reasons.append(f"Off-hours login  (hour={hour:02d}:xx  window={cfg.night_start:02d}–{cfg.night_end:02d})")

        # ── Login velocity (burst detection) ──
        if self.recent_ts:
            window_start = login_dt - timedelta(minutes=cfg.velocity_window_min)
            burst = sum(1 for ts in self.recent_ts
                        if parse_dt(ts) and parse_dt(ts) >= window_start)
            if burst >= cfg.velocity_threshold:
                total += cfg.velocity_score
                reasons.append(f"Login velocity burst  ({burst} logins in {cfg.velocity_window_min} min)")

        # ── New device / user-agent ──
        if device and device not in ("", "unknown", "-"):
            if device not in self.devices:
                total += cfg.new_device_score
                reasons.append(f"New device/UA seen for first time  ({device[:60]})")

        # ── Impossible travel ──
        if (lat is not None and lon is not None and
                self.last_geo is not None):
            prev_lat, prev_lon, prev_ts_str = self.last_geo
            prev_dt = parse_dt(prev_ts_str)
            if prev_dt:
                hours_diff = (login_dt - prev_dt).total_seconds() / 3600.0
                if hours_diff > 0:
                    dist_km = _haversine_km(prev_lat, prev_lon, lat, lon)
                    speed   = dist_km / hours_diff
                    if speed > cfg.impossible_travel_kmh:
                        total += cfg.impossible_travel_score
                        reasons.append(
                            f"Impossible travel  ({dist_km:.0f} km in {hours_diff:.1f}h = {speed:.0f} km/h)")

        return total, reasons

    # ── serialize ──────────────────────────────────────────────────────────
    def to_dict(self) -> Dict:
        return {
            "schema":   SCHEMA_VER,
            "events":   list(self.events),
            "countries": dict(self.countries),
            "devices":   dict(self.devices),
            "ips":       dict(self.ips),
            "kde":       self.kde.to_dict(),
            "recent_ts": list(self.recent_ts),
            "last_geo":  list(self.last_geo) if self.last_geo else None,
        }

    @classmethod
    def from_dict(cls, d: Dict, baseline_window: int, decay_half_life_hours: int) -> "UserBehaviorModel":
        m = cls(baseline_window=baseline_window,
                decay_half_life_hours=decay_half_life_hours)
        for k, v in d.get("countries", {}).items():
            m.countries[k] = float(v)
        for k, v in d.get("devices", {}).items():
            m.devices[k] = float(v)
        for k, v in d.get("ips", {}).items():
            m.ips[k] = float(v)
        for e in d.get("events", []):
            if isinstance(e, (list, tuple)):
                m.events.append(tuple(e))
            else:
                m.events.append(e)
        m.kde = SimpleKDE2D.from_dict(d.get("kde", {}))
        for ts in d.get("recent_ts", []):
            m.recent_ts.append(ts)
        geo = d.get("last_geo")
        if geo and len(geo) == 3:
            m.last_geo = (float(geo[0]), float(geo[1]), str(geo[2]))
        return m
