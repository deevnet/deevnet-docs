---
title: "Stratum 1 NTP"
bookCollapseSection: true
aliases:
  - /docs/roadmap/raspberry-pi/stratum1/
  - /docs/roadmap/site-work/mobile/stratum1/
weight: 6
value: [works-anywhere]
waypoints:
  - title: "GPS time server requirements defined: accuracy, antenna placement and alerting"
    added: "2026-11-01"
    status: planned
  - title: "Wired single-board computer chosen and bought for the GPS time server"
    added: "2026-11-01"
    status: planned
  - title: "GPS time server built, with chrony on the GPS pulse, telemetry and accuracy tests"
    added: "2026-11-01"
    status: planned
  - title: "Home core router taking its time from the GPS time server, NIST as fallback"
    added: "2026-11-01"
    status: planned
---

# Stratum 1 NTP Server

A stratum 1 NTP server at the home site: a small single-board computer with wired Ethernet, its
clock disciplined by a GPS receiver's pulse-per-second signal to within microseconds of UTC. The
home core router takes its time from it, keeping NIST as a fallback, so the home site has correct
time without the internet and nothing fails if the server does.

The GPS is in hand: an Adafruit Ultimate GPS breakout with an external antenna. It is built
first in the mobile lab on a borrowed 8 GB Pi 4, then moved home as a placeholder until a cheaper
Pi or another board (an Orange Pi Zero 3 or a Radxa Zero 3E) takes over. A Pi is built as an image
by `deevnet-image-factory`, so a cheaper Pi takes the same card; another board gets its vendor's
image and the same configuration by Ansible.

Out of scope for now: the mobile site, which keeps NIST (see
[CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/)); its router may later add this server
over the site link as a second source.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Stratum 1 NTP](/docs/roadmap/stratum1/plan/)
