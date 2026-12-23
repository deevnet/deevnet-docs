---
title: "NTP Appliance (GPS Stratum 1)"
bookCollapseSection: true
aliases:
  - /docs/roadmap/raspberry-pi/stratum1/
  - /docs/roadmap/site-work/mobile/stratum1/
weight: 6
value: [works-anywhere]
waypoints:
  - title: "GPS time server accuracy targets set: within 5 µs of UTC, its antenna laid flat facing the sky"
    added: "2026-11-01"
    status: done
    date: "2026-12-17"
  - title: "GPS time server built from a baked Raspberry Pi image and locked to the GPS pulse at stratum 1 in the mobile lab"
    added: "2026-11-01"
    status: done
    date: "2026-12-17"
  - title: "NTP appliance console software released: one Go program keeping 30 days of the time server's history"
    added: "2026-12-18"
    status: done
    date: "2026-12-18"
  - title: "NTP appliance console live over HTTPS with a site certificate on the lab time server"
    added: "2026-12-18"
    status: done
    date: "2026-12-18"
  - title: "NTP Appliance v1 done: the GPS time server shows on its own console how good its time is, proven by a week's soak in the lab"
    added: "2026-12-18"
    milestone: true
    status: planned
  - title: "Mobile core router taking its time from the lab GPS time server, NIST as fallback"
    added: "2026-12-18"
    status: planned
  - title: "Wired single-board computer chosen and bought for the GPS time server"
    added: "2026-11-01"
    status: planned
  - title: "Home core router taking its time from the GPS time server, NIST as fallback"
    added: "2026-11-01"
    status: planned
---

# NTP Appliance

A stratum 1 NTP server that reports on itself. It is a small single-board computer with wired
Ethernet, its clock disciplined by a GPS receiver's pulse-per-second signal to within microseconds
of UTC, and its own console: a read-only HTTPS page showing whether its time is good and how it has
done over 30 days, with nothing else needed from the site. It is built for the home site, where the
core router takes its time from it and keeps NIST as a fallback, so the home site has correct time
without the internet and nothing fails if the appliance does.

The GPS time server runs today in the mobile lab, on a borrowed 8 GB Pi 4 built from
`deevnet-image-factory`'s `pi-ntp` image, locked to the GPS pulse at stratum 1 since 2026-12-17.
Its console, `deevnet-ntp-appliance`, shaped in the
[NTP Appliance proposal](/docs/architecture/proposals/ntp-appliance/), has been live over HTTPS since
2026-12-18. A week's soak is what v1 still needs.

The work is cut in versions. **v1** proves the appliance in the mobile lab. **v2** moves it home on
a lasting board, and the home core router prefers it. **v3** adds settings behind a login,
measurement of other clocks against GPS time, and history pushed to the site's metrics store.

The mobile core router, on NIST since [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/),
takes the lab server as its preferred source while the server is in the lab
([CHG-0124](/docs/changes/2026/0124-router-prefers-gps-time-server/), the owner's choice on
2026-12-18), keeping NIST as fallback. It is beside v1, not part of its definition of done.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [NTP Appliance](/docs/roadmap/stratum1/plan/)
