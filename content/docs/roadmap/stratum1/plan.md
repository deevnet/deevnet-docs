---
title: "NTP Appliance: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/stratum1/
  - /projects/stratum1/
  - /docs/roadmap/site-work/mobile/stratum1/plan/
weight: 16
tasks_completed: 30
tasks_in_progress: 2
tasks_planned: 1
---

# NTP Appliance: Project Plan

A stratum 1 NTP server for the home site that reports on itself: a wired single-board computer
with a GPS pulse-per-second time source, preferred by the home core router, and its own console
showing how good its time is. The console was shaped in the
[NTP Appliance proposal](/docs/architecture/proposals/ntp-appliance/), whose design this plan
builds.

A Raspberry Pi is built by `deevnet-image-factory`; another board would get its vendor's image and
the same configuration by Ansible (Later).

**Roadmap item:** [NTP Appliance](/docs/roadmap/stratum1/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

**The home site keeps accurate time without the internet, and the operator can see that it does
without logging in.**

**In Scope**
- GPS-disciplined NTP server on a single-board computer with wired Ethernet (not Wi-Fi: its jitter would waste the GPS pulse)
- Its console, `deevnet-ntp-appliance`: a read-only HTTPS page with 30 days of history kept on the card
- The home core router prefers it and keeps NIST as fallback; home hosts get their time from the router
- Air-gap capable (no internet required)
- A Raspberry Pi as a baked image via deevnet-image-factory

**Out of Scope**
- Public NTP service
- Redundant time sources
- Substrate metrics in general (the [Observability](/docs/roadmap/infrastructure/substrate/observability/) item)
- The mobile site (later, perhaps, a second source over the site link)
- GPS wired into the home core router: the ODYSSEY has no serial port with the DCD line PPS needs, short of a PCIe card in its M.2 slot (considered 2026-12-16)

**Targets:** the server's clock within a few µs of UTC (chrony PPS standard deviation ≤ about
5 µs); the home core router within about 100 µs of it, 95% within 250 µs; when the GPS signal is
lost, the router falls back to NIST and returns by itself.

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

## Versions

### v1, the lab appliance (current)

The GPS time server, proven in the mobile lab, shows on its own console how good its time is.

**Done when:**

- [x] The GPS time server runs at stratum 1 on the GPS pulse in the mobile lab, from the `pi-ntp` image, within its accuracy target (PPS standard deviation ≤ 5 µs). Met 2026-12-17. {{< added "2026-12-18" >}}
- [x] `deevnet-ntp-appliance` has a tagged release: an arm64 binary and its sha256, built by CI. Met 2026-12-18 (v0.1.0). {{< added "2026-12-18" >}}
- [x] The `pi-ntp` image and a role in `ansible-collection-deevnet.mgmt` install that release on the lab server, and `certs.yml` gives it a mobile site certificate. {{< added "2026-12-18" >}} Met 2026-12-18: the role installed v0.1.0 with a certificate from the Mobile Substrate CA, and the image's install was proven on a copy of the image.
- [x] `https://stratum1.mobile.deevnet.net` shows the lock state, the offset, jitter and frequency graphs (1 hour, 1 day, 30 days), the satellites, the clients and the event log. {{< added "2026-12-18" >}} Met 2026-12-18, checked from the Builder over HTTPS verified against the Deevnet Root CA.
- [ ] A one-week soak in the lab passes: unplugging the PPS wire turns the console red and is logged, and it recovers to green; history prunes at 30 days (checked with an aged test row); the card's writes measure under 500 MB a month. {{< added "2026-12-18" >}} Pruning passed 2026-12-18: an aged minute and event put in the live history were removed by the console's next write. The PPS unplug passed 2026-12-18 at home on console v0.2.0, after the fixes it found (see the failure tests below); the week's soak and the card's writes remain.

Frozen 2026-12-18. A new idea goes to v2, v3 or Later; changing a point is the owner's call, noted
here with its date.

**Changed 2026-12-18 (owner): the card-write target, from "a few MB a month or less" to "under 500 MB
a month".** One routine 5-minute batch measured 16 KB, since each commit writes whole SQLite pages
however few rows it holds: about 140 MB a month. That is far inside any card's endurance, so the
owner changed the target rather than writing less often and risking more history on a power cut.
The soak measures the whole card from the kernel's counters, not only the console.

**Not in v1:** the move home and the lasting board (v2); settings, a login, measuring other clocks
and pushing to the metrics store (v3); alerts (Later).

**Beside v1 (owner, 2026-12-18):** the mobile core router prefers the lab server, NIST kept as
fallback ([CHG-0124](/docs/changes/2026/0124-router-prefers-gps-time-server/)). It is not a
definition-of-done point, and v1 closes without it.

### v2, at home (next)

The appliance moves to the home site on a lasting board, and the home core router prefers it, NIST
kept as fallback. It waits on the home site having its own Substrate CA to issue the console's
certificate ([Home Site](/docs/roadmap/site-work/home-site/)). The borrowed Pi 4 goes back to the
lab. Its definition of done is written when it becomes current. Work already listed for it:

- Board selection: wired Ethernet, GPIO for the pulse; a cheaper Pi (same card), Orange Pi Zero 3 or Radxa Zero 3E {{< added "2026-01-22" >}}
- Hardware acquisition {{< added "2026-01-22" >}}
- Network position at the home site, with a fixed address {{< added "2026-01-22" >}}
- Home core router prefers it, NIST kept as fallback (a change record at the home site) {{< added "2026-01-22" >}}
- The mobile core router stops preferring it when it leaves the lab: back to NIST alone, or to a second appliance (a change record at the mobile site) {{< added "2026-12-18" >}}

### v3, more from the console

Settings behind a login (the NMEA offset, the fallback servers, the health thresholds); the console
measures other clocks against GPS time, such as the home core router, as phase 1's two-hour test
did by hand; history is also pushed to the site's metrics store once substrate metrics are decided.

### Later

- Push alerts through ntfy when the fix, the lock or the offset degrades, and on recovery
- Installation by Ansible on a board that is not a Pi
- Longer history, downsampled

---

## v1: Requirements ✅

- ✅ Define time accuracy requirements: the Targets above, met in phase 1 {{< added "2026-01-22" >}}
- ✅ Define GPS antenna placement constraints: flat and facing the sky, not in a north window (phase 1) {{< added "2026-01-22" >}}
- ✅ Define telemetry and alerting requirements: the console, history on the card, no alerts in v1 ([proposal](/docs/architecture/proposals/ntp-appliance/), 2026-12-18) {{< added "2026-01-22" >}}

---

## v1: Time Server ✅

- ✅ GPS module: Adafruit Ultimate GPS breakout with an external antenna, already owned (UART and a separate PPS pin, 3.3 V; CR1220 cell for fast restarts) {{< added "2026-01-22" >}}
- ✅ Phase 1 board: the borrowed lab Pi 4 (8 GB), `dv02rpi004p01`, on MicroSD card 07 {{< added "2026-01-22" >}}
- ✅ Base image for the Pi: the factory's `pi-ntp` target {{< added "2026-01-22" >}}
- ✅ GPS daemon (gpsd) configuration {{< added "2026-01-22" >}}
- ✅ chrony configuration for Stratum 1: the GPS pulse as the reference, the GPS messages to number the seconds (offset 0.223 s), NIST as fallback {{< added "2026-01-22" >}}
- ✅ Test scripts for time accuracy validation: phase 1's two-hour comparison against the mobile core router and NIST {{< added "2026-01-22" >}}

---

## v1: Decisions ✅

- ✅ ADR: the NTP appliance keeps its own history and serves its own console (Go and SQLite on the card, HTTPS only with a site certificate, releases fetched by the build server, installed by the image and an mgmt role): [ADR-0059](/docs/architecture/decisions/substrate/0059-ntp-appliance-reports-on-itself/) {{< added "2026-12-18" >}}
- ✅ Decide how the service runs safely: its own user, chrony's localhost command port (monitoring only), `CAP_NET_BIND_SERVICE` for port 443, systemd sandboxing (ADR-0059 §3–4) {{< added "2026-12-18" >}}
- ✅ Decide whether the page's JSON endpoints are a stable API from v1: yes, a read-only `/api/v1`, open on the LAN like the page (ADR-0059 §5) {{< added "2026-12-18" >}}
- ✅ Change record: none for the lab work, as for other lab Pi work, though `certs.yml` issues its certificate from the mobile site's Substrate CA (owner, 2026-12-18); v2's move home takes a home-site change {{< added "2026-12-18" >}}

---

## v1: Console Software ✅

In the new `deevnet-ntp-appliance` repository.

- ✅ Repository with CI: tests, an arm64 cross-build, and a tagged release carrying the binary and its sha256 {{< added "2026-12-18" >}}
- ✅ Collector: chrony's command port and gpsd's JSON on port 2947, sampled every 16 s into memory; the client list from a root timer's files, since chrony 4 refuses it on the port (ADR-0059, corrected) {{< added "2026-12-18" >}}
- ✅ Store: one row a minute (minimum, median, maximum) in SQLite, written in batches about every 5 minutes, pruned at 30 days {{< added "2026-12-18" >}}
- ✅ Health: green, amber and red from the fixed phase 1 thresholds, and an event log of fix, pulse and source changes {{< added "2026-12-18" >}}
- ✅ Console page: lock state, offset, jitter and frequency graphs (1 hour, 1 day, 30 days), satellites, clients and the event log, with every asset embedded {{< added "2026-12-18" >}}
- ✅ HTTPS only, from a certificate at a fixed path; the console does not start without one {{< added "2026-12-18" >}}

---

## v1: Install and Certificate ✅

- ✅ The `pi-ntp` image fetches the release on the build server, checks its sha256 and installs it (`deevnet-image-factory`): tested on a copy of the image {{< added "2026-12-18" >}}
- ✅ The lab time server in the mobile inventory, reachable by Ansible: the `ntp_appliances` group {{< added "2026-12-18" >}}
- ✅ A role in `ansible-collection-deevnet.mgmt` installs or upgrades the release and its configuration and restarts the service: `ntp_appliance`, run 2026-12-18 {{< added "2026-12-18" >}}
- ✅ `certs.yml` issues and installs the console's leaf (CN `stratum1.mobile.deevnet.net`, SANs `ntp1` and the host's FQDN) {{< added "2026-12-18" >}}

---

## v1: Proof and Documentation 🔄

- 🔄 One-week soak in the lab: PPS unplug and recovery (passed 2026-12-18), 30-day pruning with an aged test row (passed 2026-12-18), card writes measured. The week waits until the lab is set up at home: the mobile site moves too often for a week's uninterrupted run (owner, 2026-12-18) {{< added "2026-12-18" >}}
- ✅ Failure tests at home: the PPS wire pulled at the GPS end, the GPS covered, its power pulled, gpsd stopped, chrony stopped. Each turned the console red, named and logged, and it came back to green by itself (below) {{< added "2026-12-18" >}}
- ✅ The console counts the pulse's edges itself (v0.2.0): a PPS wire pulled at the GPS end, left dangling from the Pi, picked up mains hum, which chrony kept selected as the pulse while the console showed green {{< added "2026-12-18" >}}
- ✅ The PPS pin pulled down, in the `pi-ntp` image and on the lab server, so a loose wire reads low rather than floating {{< added "2026-12-18" >}}
- ✅ The console shows the chain from the GPS to the clock, link by link (v0.2.1): after the GPS's power came back, gpsd stopped passing the time to chrony, chrony coasted on its last pulse, and the console showed green {{< added "2026-12-18" >}}
- ✅ chrony falls back to NIST when the pulse stops: `prefer` dropped and `maxclockerror 10` (owner, 2026-12-18), so it coasts about 70 minutes, then hands over; set on the lab server, image factory #63, merged the same day, for the image {{< added "2026-12-18" >}}
- 🔄 The console says chrony is coasting, not "now PPS", when its pulse goes stale (v0.2.2, deevnet-ntp-appliance #3). Released 2026-12-18 and pinned in the role and the image; still to confirm on the lab server, which the Software Catalog has on v0.2.1 {{< added "2026-12-18" >}}

**The failure tests, 2026-12-18.** The console read every 5 to 15 s from the Builder.

| Failure | Console | Back to green | What it found |
|---|---|---|---|
| PPS wire pulled at the GPS end (v0.1.0) | Stayed green | | The dangling wire picked up mains hum (329 edges in 5 s), and chrony kept it selected as the pulse. Fixed by the edge count and the pull-down |
| The same, with the pull-down (v0.2.0) | Red in one reading: no pulse | When plugged back in | chrony kept the dead pulse selected (`prefer`) and coasted; the clock stayed true |
| GPS covered | Red when its pulses stopped, 1½ minutes before gpsd reported losing the fix | When uncovered | The receiver's own antenna held a fix indoors until fully covered |
| GPS power pulled | Red in one reading: no pulse, no fix | About a minute after power returned | Back up, the GPS gave a date a day out, and gpsd stopped passing the time to chrony until restarted. Fixed by the chain (v0.2.1) |
| gpsd stopped (v0.2.1) | Red in 2 s: gpsd; after 64 s also gpsd → chrony and chrony coasting | 18 s after gpsd started | chrony, without `prefer` and with `maxclockerror 10`, coasted 72 minutes, then took NIST; the clock was 0.11 ms from NIST |
| chrony stopped (v0.2.1) | Red in 12 s: chrony not answering | About 50 s after chrony started | |
- ✅ Build documentation: the factory's `pi-ntp` page updated for the console, and the repository's README {{< added "2026-01-22" >}}
- ✅ A Deevnet Software page for `deevnet-ntp-appliance`, and its row in the Software Catalog {{< added "2026-12-18" >}}

---

## Beside v1: Mobile Core Router ⏳

- ⏳ The mobile core router prefers the lab server, NIST kept as fallback, measured before and after ([CHG-0124](/docs/changes/2026/0124-router-prefers-gps-time-server/)) {{< added "2026-12-18" >}}
