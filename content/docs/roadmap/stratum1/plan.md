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

![The GPS stratum 1 against time over the internet, measured 2026-12-17: steady to about 0.3 µs, within 10 µs of UTC worst case; the mobile core router 1.06 ms off over two hours, about 100 times further](/docs/roadmap/stratum1/stratum1-perspective.svg)

**Phase 1 result (2026-12-17):** running on `dv02rpi004p01` (`stratum1.mobile.deevnet.net`, also
`ntp1`), on MicroSD card 07 with the factory's `pi-ntp` image. It locked to the GPS pulse at
stratum 1 within minutes of the first fix.

- **Accuracy:** worst case within **10 µs (10 millionths of a second) of UTC**, and most likely a
  few µs; steady to a few hundred nanoseconds (chrony's PPS standard deviation 100–330 ns, against a
  target of 5 µs).
- **What the 10 µs covers:** chrony can see only the scatter of the pulse as the Pi timestamps it,
  not delays that shift every pulse by the same amount: the GPS module's own pulse (about 10 ns),
  the antenna lead (about 5 ns a metre) and, by far the largest, the Pi's GPIO interrupt (a few µs,
  unmeasured). Doing better than about 1 µs needs hardware timestamping, which a GPIO pin does not
  have.
- **The pulse is what makes it:** without the PPS wire the Pi has only the GPS's NMEA messages,
  which arrive about 0.2 s after the second they name and jitter by about 1.7 ms (measured). NMEA
  alone is about a millisecond from UTC, no better than time over the internet; it is used only to
  number the seconds.
- **Against time over the internet:** the mobile core router, on NIST since
  [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/), measured from the Pi over one LAN hop
  every 16 s for two hours (17:56–19:56 UTC, 343 usable rounds): **1.06 ms** from GPS time
  (median; 95% confidence interval 0.86–1.67 ms), wandering between 0.37 and 1.92 ms as it follows
  NIST through the internet. Against the stratum 1's 10 µs worst case that is **about 100 times**
  further from UTC (58 to 184 times over the two hours), and most likely several hundred. NIST's
  servers seen from the lab read 2–5 ms off over the same two hours (each server's median), the
  internet path's asymmetry.
- **NMEA offset:** each second's NMEA time arrives 0.20–0.24 s after the second (median 0.223 s
  over the two hours); chrony's `offset` for the NMEA source is set to that.
- **Antenna:** in a north-facing window it heard only 3 satellites (from mid-northern latitudes the
  GPS satellites never pass high in the northern sky); laid flat by the window, facing up, it saw 8
  and had a 3D fix in about a minute.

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
