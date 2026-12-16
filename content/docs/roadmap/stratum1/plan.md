---
title: "Stratum 1 NTP: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/stratum1/
  - /projects/stratum1/
  - /docs/roadmap/site-work/mobile/stratum1/plan/
weight: 16
tasks_completed: 1
tasks_in_progress: 0
tasks_planned: 13
---

# Stratum 1 NTP: Project Plan

Stratum 1 NTP server for the home site: a wired single-board computer with a GPS pulse-per-second
time source, preferred by the home core router.

A Raspberry Pi is built by `deevnet-image-factory`; another board gets its vendor's image and the
same configuration by Ansible.

**Roadmap item:** [Stratum 1 NTP](/docs/roadmap/stratum1/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

Deploy a local Stratum 1 NTP server using GPS as the time source, so the home site keeps accurate time independent of internet connectivity.

**In Scope**
- GPS-disciplined NTP server on a single-board computer with wired Ethernet (not Wi-Fi: its jitter would waste the GPS pulse)
- The home core router prefers it and keeps NIST as fallback; home hosts get their time from the router
- Air-gap capable (no internet required)
- A Raspberry Pi as a baked image via deevnet-image-factory; another board by Ansible on its vendor image

**Out of Scope**
- Public NTP service
- Redundant time sources
- The mobile site (later, perhaps, a second source over the site link)
- GPS wired into the home core router: the ODYSSEY has no serial port with the DCD line PPS needs, short of a PCIe card in its M.2 slot (considered 2026-12-16)

**Phases (owner, 2026-12-16):**
1. **Build it in the mobile lab** on an 8 GB Pi 4 borrowed from the lab bank (`dv02rpi004p01`), on a new microSD card; the lab Pi's own card is kept aside. Get it working, and use it as a microsecond reference to measure the mobile core router (measurement only: the mobile site stays on NIST).
2. **Move it home** as a placeholder: the home core router prefers it. Later, either a cheaper Pi takes the same card (the image runs on any Pi 4 or 3B+) and the borrowed Pi goes back to the lab with its own card, or the server moves to another board (Orange Pi Zero 3, Radxa Zero 3E) with the same configuration by Ansible.

**Targets (proposed, for the requirements task):** the server's clock within a few µs of UTC (chrony PPS standard deviation ≤ about 5 µs); the home core router within about 100 µs of it, 95% within 250 µs; when the GPS signal is lost, the router falls back to NIST and returns by itself.

---

## Requirements ⏳

- ⏳ Define time accuracy requirements {{< added "2026-01-22" >}}
- ⏳ Define GPS antenna placement constraints {{< added "2026-01-22" >}}
- ⏳ Define telemetry and alerting requirements {{< added "2026-01-22" >}}

---

## Hardware ⏳

- ⏳ Board selection: wired Ethernet, GPIO for the pulse. Phase 1 on a borrowed lab Pi 4 (8 GB); the lasting board still to choose (a cheaper Pi, Orange Pi Zero 3, Radxa Zero 3E) {{< added "2026-01-22" >}}
- ✅ GPS module: Adafruit Ultimate GPS breakout with an external antenna, already owned (UART and a separate PPS pin, 3.3 V; CR1220 cell for fast restarts) {{< added "2026-01-22" >}}
- ⏳ Hardware acquisition {{< added "2026-01-22" >}}

---

## Image Build ⏳

- ⏳ Base image for the chosen board {{< added "2026-01-22" >}}
- ⏳ GPS daemon (gpsd) configuration {{< added "2026-01-22" >}}
- ⏳ chrony configuration for Stratum 1: the GPS pulse as the reference, the GPS messages to number the seconds, NIST as a cross-check only {{< added "2026-01-22" >}}
- ⏳ Telemetry and alerting configuration {{< added "2026-01-22" >}}
- ⏳ Test scripts for time accuracy validation {{< added "2026-01-22" >}}

---

## Deployment ⏳

- ⏳ Network position at the home site, with a fixed address {{< added "2026-01-22" >}}
- ⏳ Home core router prefers it, NIST kept as fallback (a change record at the home site) {{< added "2026-01-22" >}}
- ⏳ Build documentation {{< added "2026-01-04" >}}
