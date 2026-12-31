from __future__ import annotations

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
    """The last `baseline_window` good logins of one user. Older ones weigh
    less: half after every half-life, counted from login to login and not from
    the day of the analysis."""

    def __init__(self, baseline_window: int = 200, decay_half_life_hours: int = 336):
        self.baseline_window       = max(baseline_window, 1)
        self.decay_half_life_hours = decay_half_life_hours
        self.events: deque         = deque(maxlen=self.baseline_window)
        # velocity tracking: ISO timestamps of the latest logins, failed ones too
        self.recent_ts: deque = deque(maxlen=100)
        # last event geo (lat, lon, timestamp) for impossible travel
        self.last_geo: Optional[Tuple[float, float, str]] = None
        self.failed_streak = 0
        self._stale = True

    def _weigh(self):
        """Shares of countries, devices and times, newest login = weight 1."""
        if not self._stale:
            return
        self.countries: Dict[str, float] = defaultdict(float)
        self.devices:   Dict[str, float] = defaultdict(float)
        self.kde = SimpleKDE2D()
        times  = [parse_dt(e["ts"]) for e in self.events]
        newest = max((t for t in times if t), default=None)
        for e, t in zip(self.events, times):
            hours = (newest - t).total_seconds() / 3600.0 if t else 0.0
            w = 0.5 ** (hours / max(self.decay_half_life_hours, 1))
            self.countries[e["country"]] += w
            if e["device"]:
                self.devices[e["device"]] += w
            self.kde.add(e["hour"], e["weekday"], w)
        self._stale = False

    def add_event(self, dt: datetime, hour: int, weekday: int,
                  country: str, ip: str, device: str, failed: bool = False,
                  lat: Optional[float] = None, lon: Optional[float] = None):
        self.recent_ts.append(iso(dt))
        if failed:                              # an attacker must not teach the profile
            self.failed_streak += 1
            return
        self.failed_streak = 0
        self.events.append({"ts": iso(dt), "hour": hour, "weekday": weekday,
                            "country": country, "ip": ip, "device": device})
        self._stale = True
        if lat is not None and lon is not None:
            self.last_geo = (lat, lon, iso(dt))

    def score(self, hour: int, weekday: int, country: str,
              ip: str, device: str,
              login_dt: datetime,
              lat: Optional[float], lon: Optional[float],
              cfg: "UBAConfig", failed: bool = False) -> Tuple[int, List[str]]:
        self._weigh()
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
        start, end = cfg.night_start % 24, cfg.night_end % 24
        if start <= hour < end if start <= end else hour >= start or hour < end:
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

        # ── Failed logins in a row ──
        if self.failed_streak >= 2 and failed:
            total += cfg.failed_streak_score
            reasons.append(f"Failed login streak  ({self.failed_streak + 1} in a row)")
        elif self.failed_streak >= 3:
            total += cfg.failed_streak_score
            reasons.append(f"Login succeeded after {self.failed_streak} failed ones in a row")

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
                hours_diff = max((login_dt - prev_dt).total_seconds() / 3600.0, 1 / 60)
                dist_km = _haversine_km(prev_lat, prev_lon, lat, lon)
                if dist_km > 50:                # two readings of one place differ a little
                    speed   = dist_km / hours_diff
                    if speed > cfg.impossible_travel_kmh:
                        total += cfg.impossible_travel_score
                        reasons.append(
                            f"Impossible travel  ({dist_km:.0f} km in {hours_diff:.1f}h = {speed:.0f} km/h)")

        return total, reasons

    # ── serialize ────────────────────────────────────────────────
    def to_dict(self) -> Dict:
        self._weigh()
        return {
            "schema":    SCHEMA_VER,
            "events":    list(self.events),
            "countries": dict(self.countries),
            "devices":   dict(self.devices),
            "recent_ts": list(self.recent_ts),
            "last_geo":  list(self.last_geo) if self.last_geo else None,
            "failed_streak": self.failed_streak,
        }

    @classmethod
    def from_dict(cls, d: Dict, baseline_window: int, decay_half_life_hours: int) -> "UserBehaviorModel":
        """The shares are worked out again from the events, also for old profiles."""
        m = cls(baseline_window=baseline_window,
                decay_half_life_hours=decay_half_life_hours)
        for e in d.get("events", []):
            if isinstance(e, dict) and parse_dt(str(e.get("ts", ""))):
                m.events.append({"ts": e["ts"], "hour": int(e.get("hour", 0)), "weekday": int(e.get("weekday", 0)),
                                 "country": str(e.get("country", "")), "ip": str(e.get("ip", "")), "device": str(e.get("device", ""))})
        m.recent_ts.extend(str(ts) for ts in d.get("recent_ts", []))
        geo = d.get("last_geo")
        if geo and len(geo) == 3:
            m.last_geo = (float(geo[0]), float(geo[1]), str(geo[2]))
        m.failed_streak = int(d.get("failed_streak", 0))
        return m
