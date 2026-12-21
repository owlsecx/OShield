from __future__ import annotations

from .constants import DEFAULT_ALERTS_FILE, DEFAULT_PROFILES_FILE, DEFAULT_STATE_FILE, DEFAULT_SVC_PREFIXES

class UBAConfig:
    def __init__(self):
        # Engine
        self.baseline_window           = 200
        self.decay_half_life_hours     = 336
        self.min_logins                = 10
        self.trigger                   = 60
        # Temporal
        self.night_start               = 0
        self.night_end                 = 6
        self.night_score               = 15
        # Geo
        self.rare_threshold            = 0.05
        self.rare_score                = 30
        # KDE
        self.kde_threshold             = 0.002
        self.kde_score                 = 40
        # Velocity
        self.velocity_window_min       = 10
        self.velocity_threshold        = 5
        self.velocity_score            = 25
        # Device
        self.new_device_score          = 20
        # Impossible travel
        self.impossible_travel_kmh     = 900.0
        self.impossible_travel_score   = 50
        # Files
        self.state_file                = DEFAULT_STATE_FILE
        self.profiles_file             = DEFAULT_PROFILES_FILE
        self.alerts_file               = DEFAULT_ALERTS_FILE
        # Filters
        self.service_accounts          = list(DEFAULT_SVC_PREFIXES)
        self.skip_successful_only      = False   # if True, score only failed logins

_CFG = UBAConfig()
