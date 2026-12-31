from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from .constants import APP_NAME, VERSION
from .htmlkit import html_bars, html_page, html_search, html_table, html_tiles

ALERT_COLUMNS = ["score", "user", "timestamp", "ip", "country", "device", "login", "reasons"]


def alert_rows(report: Dict) -> List[List[Any]]:
    """One row per alert, highest score first."""
    rows = [[a["score"], a["user"], a["timestamp"], a["ip"], a["country"], a.get("device", ""),
             "failed" if a.get("failed") else "good", "; ".join(a["reasons"])]
            for data in report.get("users", {}).values() for a in data["alerts"]]
    return sorted(rows, key=lambda r: -r[0])


def alerts_page(report: Dict) -> str:
    """The alerts as a self-contained page; every text is escaped."""
    stats, rows = report.get("stats", {}), alert_rows(report)
    why = Counter(reason.split("  (")[0].split(":")[0] for data in report.get("users", {}).values() for a in data["alerts"] for reason in a["reasons"])
    body = html_tiles([("Alerts", str(stats.get("alerted", 0)), ""), ("Users with alerts", str(len(report.get("users", {}))), ""),
                       ("Logins analysed", f"{stats.get('processed', 0):,}", ""), ("Skipped", f"{stats.get('skipped', 0):,}", ""),
                       ("Users still learning", str(stats.get("users_still_learning", 0)), "not judged yet")])
    if rows:
        body += html_bars("Alerts by user", [(u, d["count"]) for u, d in list(report["users"].items())[:15]])
        body += html_bars("Reasons", why.most_common(10))
        body += "<h2>Alerts</h2>" + html_search("Filter by user, address, country, reason…") + html_table([c.capitalize() for c in ALERT_COLUMNS], rows, True)
    else:
        body += "<p>No alerts.</p>"
    return html_page(APP_NAME, VERSION, "khaled.s.haddad · owlsec.org", "Login anomalies",
                     [("Analysed (UTC)", str(report.get("generated", ""))[:19].replace("T", " "))], body)
