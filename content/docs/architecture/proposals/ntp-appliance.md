---
title: "NTP Appliance"
---

# Proposal: An NTP Appliance

| | |
|---|---|
| **Status** | Proposal, not decided and not built |
| **Date** | 2026-12-18 |
| **Where** | A new repository, `deevnet-ntp-appliance`, installed into the `pi-ntp` image by `deevnet-image-factory`; runs on the GPS time server itself |
| **Would extend** | [Stratum 1 NTP](/docs/roadmap/stratum1/) (taking over its open telemetry and alerting tasks), [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/) |

The GPS time server works: built from the `pi-ntp` image on a lab Pi 4, it has been locked to the
GPS pulse at stratum 1 since 2026-12-17. This proposal turns it into an **NTP appliance**, one
that reports on itself. A small app of Deevnet's own runs on the server. It keeps 30 days of the
server's timing history on the card and serves a read-only web console on the LAN: lock state at a
glance, offset and jitter graphs, the satellites in view, and the clients it serves. Its customer
is the operator, who today has to SSH in and read `chronyc` and `gpsd` output to know whether the
server is any good. The appliance needs nothing else from the site: no observability store, no
Grafana, no internet.

## Why

**Today the time server can be judged only by logging in and running scripts.**

- **Lock state is hidden.** Whether the GPS has a fix and chrony is locked to the pulse is visible
  only through `chronyc sources`, `chronyc tracking` and `gpsmon` over SSH.
- **Nothing is kept.** The phase 1 result (steady to a few hundred nanoseconds, the mobile core
  router 1.06 ms off) came from scripts run by hand for two hours. Once they stopped, the server
  kept no record of how it did.
- **Degradation goes unseen.** If the antenna loses the sky or the pulse stops, chrony falls back
  quietly. Nobody notices until someone happens to look.
- **It is about to move out of reach.** At the home site it leaves the lab, and the home site has
  no observability store. It has to report on itself.

## What it is

- **The appliance is the GPS time server and its console, delivered as one card.** The `pi-ntp`
  image installs the console app, so flashing the card and wiring the GPS gives the whole
  appliance.
- **One small service collects, stores and serves.** It polls chrony and gpsd, writes a sample to
  a local store about once a minute, and serves the console page with its charts. It is sized for a
  1 GB board and to keep writes to the card light.
- **Thirty days of history are kept on the card.** Older samples are deleted, so the store does
  not grow.
- **The console is read-only and open on the LAN.** Anyone on the network can see the server's
  state, and nothing on the page changes it.
- **Its code lives in its own repository**, `deevnet-ntp-appliance`, with its own tests and
  releases. The image installs a release, so a later board built by Ansible can install the same
  release.

## What it is not

- **It is not a substrate metrics system.** Metrics for the substrate are still undecided on the
  [Observability](/docs/roadmap/infrastructure/substrate/observability/) roadmap item
  ([ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/) scoped the
  metrics store to tenants). The appliance keeps its own history and depends on no store.
- **It is not the time service.** chrony and gpsd keep the time and serve it, configured by the
  image as now. The appliance only reads them.
- **It does not change the server.** v1 has no settings, and so no login.
- **It does not alert anyone.** v1 shows a degraded state on the console and in its event log;
  nothing is pushed.
- **It is not a product for others.** It is built for Deevnet's own sites. Packaging it for a
  tenant or anyone else is not planned.

## The MVP

**The console shows the operator, on first opening it, whether the time server is good and how it
has done.** v1 is the app in its own repository, installed by the `pi-ntp` image, and running on
the lab server (`stratum1.mobile.deevnet.net`) before the server moves home. Its page shows:

- **Lock state at a glance:** green, amber or red for the GPS fix, the pulse lock and the stratum,
  and the source chrony is using.
- **Offset and jitter graphs:** chrony's offset from the pulse, its standard deviation and its
  frequency, over an hour, a day and 30 days.
- **The sky:** satellites seen and used, their signal strength, the fix type.
- **Clients served:** who asks it for the time and how often.
- **An event log:** fix lost or regained, pulse lost or regained, and source changes, each with its
  time.

On the first day, the operator opens the page and sees what the two-hour hand test showed, without
SSH. After moving the server home, they check the page to see whether it still holds its lock.

## Versions

- **v1, the MVP:** the read-only console with lock state, graphs, sky, clients and the event log,
  over 30 days of history kept on the card, installed by the `pi-ntp` image.
- **v2:** settings behind a login (the NMEA offset, the fallback servers); the console measures
  other clocks against GPS time, such as the home core router, the way the two-hour test did by
  hand; history is also pushed to the site's metrics store, once substrate metrics are decided.
- **Later:** push alerts through ntfy when the fix, the lock or the offset degrades, and again when
  it recovers; installation by Ansible on a board that is not a Pi (an Orange Pi Zero 3 or a Radxa
  Zero 3E); longer history, downsampled.

## Open questions

- **The app's language and store.** Python or Go, SQLite or a round-robin database. To be settled
  in an ADR at version planning, against a 1 GB board and the card's write rate.
- **HTTP or HTTPS for the console.** HTTPS needs a site-CA certificate on the appliance, and the
  home site has no certificate path yet. The owner decides, at version planning.
- **Whether the move home waits for v1.** The server could move home as it is, with the console
  following, or wait for the console. The owner decides.
- **How v2's login works.** A local password, or the site's identity directory
  ([ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/)), which the
  home site does not have. An ADR when v2 is planned.
- **How fast the card wears.** Measure the store's writes over a week on the lab server before
  settling the retention and the sampling interval.
- **Where the Stratum 1 plan's other open tasks go.** The appliance takes over the plan's telemetry
  and alerting tasks. The accuracy and antenna requirements stay with the server. Version planning
  rewrites the plan.
