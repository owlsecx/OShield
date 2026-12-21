from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List

from .config import UBAConfig
from .constants import APP_NAME, SCHEMA_VER, VERSION
from .model import UserBehaviorModel
from .storage import atomic_write_json, load_json
from .timeutil import is_service_account, iso, parse_dt

class UBAEngine:
    def __init__(self, cfg: UBAConfig):
        self.cfg       = cfg
        self.state     = load_json(cfg.state_file,    {"last_ts": ""})
        self.profiles  = load_json(cfg.profiles_file, {})
        self.alerts:   List[Dict] = []
        self.now       = datetime.now(timezone.utc)
        self.processed = 0
        self.skipped   = 0
        self.alerted   = 0
        self._model_cache: Dict[str, UserBehaviorModel] = {}

    # ── profile helpers ────────────────────────────────────────────────────
    def _ensure_user(self, user: str):
        if user not in self.profiles:
            m = UserBehaviorModel(
                baseline_window=self.cfg.baseline_window,
                decay_half_life_hours=self.cfg.decay_half_life_hours,
            )
            self.profiles[user] = {
                "schema": SCHEMA_VER, "total": 0,
                "last_ts": "", "last_country": "",
                "model": m.to_dict(),
            }

    def _load_model(self, user: str) -> UserBehaviorModel:
        if user not in self._model_cache:
            self._model_cache[user] = UserBehaviorModel.from_dict(
                self.profiles[user].get("model", {}),
                baseline_window=self.cfg.baseline_window,
                decay_half_life_hours=self.cfg.decay_half_life_hours,
            )
        return self._model_cache[user]

    def _flush_models(self):
        for user, model in self._model_cache.items():
            if user in self.profiles:
                self.profiles[user]["model"] = model.to_dict()
        self._model_cache.clear()

    # ── process ───────────────────────────────────────────────────────────
    def process(self, rows: List[Dict]) -> "UBAEngine":
        last_ts = parse_dt(self.state.get("last_ts"))
        cfg = self.cfg

        for r in rows:
            user    = (r.get("username") or "").strip()
            ts_raw  = (r.get("timestamp") or "").strip()
            ip      = (r.get("ip") or "").strip()
            country = (r.get("country") or "Unknown").strip()
            device  = (r.get("user_agent") or r.get("device_id") or "").strip()
            status  = (r.get("status") or "").strip().lower()

            # Skip failed if configured
            if cfg.skip_successful_only and status not in ("", "success", "ok", "200"):
                self.skipped += 1
                continue

            if not user or not ts_raw:
                self.skipped += 1
                continue
            if is_service_account(user, cfg.service_accounts):
                self.skipped += 1
                continue

            dt = parse_dt(ts_raw)
            if not dt:
                self.skipped += 1
                continue
            if last_ts and dt <= last_ts:
                self.skipped += 1
                continue

            # Optional geo coords
            lat = lon = None
            try:
                if r.get("lat"):
                    lat = float(r["lat"])
                    lon = float(r.get("lon", 0))
            except Exception:
                pass

            hour    = dt.hour
            weekday = dt.weekday()

            self._ensure_user(user)
            model = self._load_model(user)

            # Score only if enough history
            if self.profiles[user]["total"] >= cfg.min_logins:
                score, reasons = model.score(
                    hour, weekday, country, ip, device,
                    login_dt=dt, lat=lat, lon=lon, cfg=cfg
                )
                if score >= cfg.trigger:
                    self.alerts.append({
                        "user":      user,
                        "timestamp": ts_raw,
                        "ip":        ip,
                        "country":   country,
                        "device":    device[:80] if device else "",
                        "score":     score,
                        "reasons":   reasons,
                        "hour":      hour,
                        "weekday":   weekday,
                    })
                    self.alerted += 1

            model.add_event(dt, hour, weekday, country, ip, device, self.now,
                            lat=lat, lon=lon)
            self.profiles[user]["total"]       += 1
            self.profiles[user]["last_ts"]      = ts_raw
            self.profiles[user]["last_country"] = country
            self.processed += 1

            if not last_ts or dt > last_ts:
                last_ts = dt

        self.state["last_ts"] = iso(last_ts)
        self._flush_models()
        return self

    # ── finalize / save ────────────────────────────────────────────────────
    def finalize(self):
        atomic_write_json(self.cfg.profiles_file, self.profiles)
        atomic_write_json(self.cfg.state_file,    self.state)

        grouped: Dict[str, List] = defaultdict(list)
        for a in self.alerts:
            grouped[a["user"]].append(a)

        report = {
            "tool":      APP_NAME,
            "version":   VERSION,
            "developer": "khaled.s.haddad",
            "website":   "owlsec.org",
            "generated": iso(self.now),
            "stats": {
                "processed": self.processed,
                "skipped":   self.skipped,
                "alerted":   self.alerted,
            },
            "users": {
                u: {"count": len(v), "alerts": v}
                for u, v in sorted(grouped.items(),
                                   key=lambda kv: -len(kv[1]))
            },
        }
        atomic_write_json(self.cfg.alerts_file, report)
        return report
