<h1 align="center">🦉 OShield</h1>

<p align="center"><b>Login Behavior Anomaly Engine — UEBA Platform</b><br/>
KDE · temporal · geo · velocity · device · impossible travel · decay weighting</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY.** Monitor login activity only on systems you own or
> are explicitly permitted to assess. Unauthorized monitoring of user activity
> may be illegal.

## 📌 Overview

OShield is a **UEBA (User and Entity Behavior Analytics)** engine that detects
anomalous login behavior from CSV login logs. It builds **per-user adaptive
baselines** with **decay weighting** (14-day half-life by default) and scores
each login against them: **2D kernel density estimation** over hour × weekday,
**rare-country** frequency analysis, **off-hours** detection, **login-velocity**
burst detection, **new-device / user-agent** flags and **impossible travel**
(geographic velocity). Logins above the configurable trigger score are raised as
alerts with per-rule reasons and risk bars.

## 💭 Why I built this

A compromised account rarely announces itself — it just logs in from a new place,
at an odd hour, a little too fast. Spotting that means knowing what *normal* looks
like for each user and measuring how far a login strays. I wanted one engine that
learns those baselines from ordinary login logs, weights recent behavior more
than old, and scores anomalies in a way you can read and tune — without needing a
SIEM or any third-party packages.

## ✨ Features

- **Temporal KDE** — weighted 2D kernel density over hour × weekday (circular hour axis)
- **Geo** — rare-country frequency analysis and **impossible-travel** detection via haversine speed
- **Velocity** — login-burst detection over a sliding window
- **Device** — new device / user-agent first-seen flags
- **Baselines** — per-user profiles with exponential **decay weighting** and service-account skipping
- **Scoring** — additive risk score with configurable per-rule weights and trigger
- **Simulate** — test a single login event against a user profile
- **Output** — TXT / JSON / CSV export; `oshield_alerts.json`, `oshield_profiles.json`, `oshield_state.json`
- Interactive console TUI with offline self-test

## 📥 Install

```bash
git clone https://github.com/owlsecx/OShield.git
cd OShield
pip install .           # installs the `OShield` command
# or: python3 -m oshield
```

Pure standard library — no third-party dependencies.

## 🚀 Usage

```bash
OShield                  # interactive console
OShield --self-test      # offline sandboxed engine self-test
OShield --version        # print version
OShield --help           # usage guide, CSV format, scoring rules
```

Input CSV requires `username`, `timestamp`, `ip`, `country`; optional
`user_agent`, `device_id`, `status`, `city`, `lat`, `lon`.

## 🗂️ Project layout

A Python package (`oshield/`): `colours`, `banner`, `help_text`, `ui`,
`spinner`, `output`, `constants`, `storage`, `timeutil`, `kde`, `model`,
`config`, `csv_loader`, `engine`, `badges`, the interactive `mod_*` modules,
`self_test`, `menu` and `entry_point`.

## 📦 Part of OwlSec Toolkit

275+ original security and privacy tools — [owlsec.org](https://owlsec.org).

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU GPL-3.0](LICENSE).
