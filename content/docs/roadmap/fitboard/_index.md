---
title: "Fitboard"
bookCollapseSection: true
weight: 7
waypoints:
  - title: "Fitboard proposed: a Wi-Fi display of the owner's exercise, its numbers read from Garmin"
    added: "2026-12-31"
    status: done
    date: "2026-12-31"
  - title: "Fitboard running as a Deevnet tenant, with its own workload, message broker accounts and Wi-Fi key"
    added: "2026-12-31"
    status: planned
  - title: "Fitboard's backend collecting the owner's activities of every sport from Garmin, and refilling an empty store by itself"
    added: "2026-12-31"
    status: planned
  - title: "Fitboard's running totals, days since the last run and active-day streak matching Garmin Connect"
    added: "2026-12-31"
    status: planned
  - title: "Fitboard's display showing the running screen over Wi-Fi, back by itself after a power cut"
    added: "2026-12-31"
    status: planned
  - title: "Fitboard v1 done: a run reaches the display within 30 minutes of the watch syncing, with nobody touching it"
    added: "2026-12-31"
    milestone: true
    status: planned
---

# Fitboard

A small stand-alone Wi-Fi display that shows how much its owner has exercised, and how long it has
been since they last did. A backend service reads the owner's activities from Garmin, does the
sums, and sends the finished numbers to the display. It is to be a Deevnet tenant: the backend on a
workload, the display on the IoT Wi-Fi.

*Project implemented in a separate repository.*

- **GitHub:** https://github.com/cdeever/fitboard
- **Proposal:** [A Fitness Display](https://github.com/cdeever/fitboard/blob/main/docs/content/docs/architecture/proposals/fitboard.md)

The work is cut in versions. **v1** is the running screen, on the same board as EdS's cover screen.
**v2** adds the biking and swimming screens and moves through them by itself.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Fitboard](/docs/roadmap/fitboard/plan/)
