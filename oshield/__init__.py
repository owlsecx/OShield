# OShield — Login Behavior Anomaly Engine (UEBA)
# Detects anomalous login behavior from CSV login logs using per-user adaptive
# baselines: 2D kernel density estimation (hour × weekday), rare-country and
# off-hours detection, login-velocity bursts, new-device flags and impossible
# travel (geo velocity), with decay-weighted profiles and risk scoring.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
