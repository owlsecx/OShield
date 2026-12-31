from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List

from .config import UBAConfig
from .constants import APP_NAME, SCHEMA_VER, VERSION
from .model import UserBehaviorModel
from .storage import atomic_write_json, load_json
from .timeutil import is_service_account, iso, parse_dt

_FAILED = ("denied", "deny", "error", "invalid", "rejected", "false", "0", "401", "403")


def _text(row: Dict, name: str) -> str:
    return str(row.get(name) or "").strip()


def is_failure(status: str) -> bool:
    return status.lower() in _FAILED or status.lower().startswith("fail")


class UBAEngine:
    def __init__(self, cfg: UBAConfig):
        self.cfg       = cfg
        self.state     = load_json(cfg.state_file,    {"last_ts": ""})
        self.profiles  = load_json(cfg.profiles_file, {})
        self.alerts:   List[Dict] = []
        self.now       = datetime.now(timezone.utc)
        self.processed = 0
        self.skipped   = 0
        self.why: Dict[str, int] = {"no user or time": 0, "service account": 0, "time not readable": 0, "already analysed": 0}
        self.learning: set = set()              # users with too few logins to judge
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
        # The mark of the last run: older rows are known. Rows of the very same
        # second are known only if they were among its last ones.
        mark    = parse_dt(self.state.get("last_ts"))
        at_mark = set(self.state.get("at_last_ts", []))
        cfg     = self.cfg

        def skip(reason: str) -> None:
            self.skipped += 1
            self.why[reason] += 1

        timed = []
        for r in rows:
            user, ts_raw = _text(r, "username"), _text(r, "timestamp")
            if not user or not ts_raw:
                skip("no user or time")
            elif is_service_account(user, cfg.service_accounts):
                skip("service account")
            else:
                dt = parse_dt(ts_raw, r.get("_month_first", False))
                key = "|".join((user, ts_raw, _text(r, "ip"), _text(r, "country")))
                if not dt:
                    skip("time not readable")
                elif mark and (dt < mark or dt == mark and key in at_mark):
                    skip("already analysed")
                else:
                    timed.append((dt, key, user, ts_raw, r))
        timed.sort(key=lambda x: x[0])          # a log need not be in order

        for dt, key, user, ts_raw, r in timed:
            ip      = _text(r, "ip")
            country = _text(r, "country") or "Unknown"
            device  = _text(r, "user_agent") or _text(r, "device_id")
            failed  = is_failure(_text(r, "status"))

            # Optional geo coords
            lat = lon = None
            try:
                if _text(r, "lat") and _text(r, "lon"):
                    lat, lon = float(r["lat"]), float(r["lon"])
                    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        lat = lon = None
            except ValueError:
                lat = lon = None

            hour    = dt.hour
            weekday = dt.weekday()

            self._ensure_user(user)
            model = self._load_model(user)

            # Score only if enough history
            if self.profiles[user]["total"] >= cfg.min_logins:
                score, reasons = model.score(
                    hour, weekday, country, ip, device,
                    login_dt=dt, lat=lat, lon=lon, cfg=cfg, failed=failed
                )
                if score >= cfg.trigger:
                    self.alerts.append({
                        "user":      user,
                        "timestamp": ts_raw,
                        "ip":        ip,
                        "country":   country,
                        "device":    device[:80] if device else "",
                        "score":     score,
                        "failed":    failed,
                        "reasons":   reasons,
                        "hour":      hour,
                        "weekday":   weekday,
                    })
                    self.alerted += 1

            else:
                self.learning.add(user)

            model.add_event(dt, hour, weekday, country, ip, device, failed, lat=lat, lon=lon)
            if not failed:
                self.profiles[user]["total"]   += 1
            self.profiles[user]["last_ts"]      = ts_raw
            self.profiles[user]["last_country"] = country
            self.processed += 1

        if timed:
            newest = timed[-1][0]
            self.learning -= {u for u in self.learning if self.profiles[u]["total"] >= cfg.min_logins}
            same = {key for dt, key, *_ in timed if dt == newest}
            self.state = {"last_ts": iso(newest), "at_last_ts": sorted(same | (at_mark if newest == mark else set()))}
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
                "skipped_because": {k: n for k, n in self.why.items() if n},
                "users_still_learning": len(self.learning),
            },
            "users": {
                u: {"count": len(v), "alerts": v}
                for u, v in sorted(grouped.items(),
                                   key=lambda kv: -len(kv[1]))
            },
        }
        atomic_write_json(self.cfg.alerts_file, report)
        return report
