---
title: "NTP Appliance"
---

# Proposal: An NTP Appliance

| | |
|---|---|
| **Status** | Accepted 2026-12-18; its versions are on the roadmap as [NTP Appliance](/docs/roadmap/stratum1/) |
| **Date** | 2026-12-18 |
| **Where** | A new repository, `deevnet-ntp-appliance` (Go), installed into the `pi-ntp` image by `deevnet-image-factory` and kept current by a role in `ansible-collection-deevnet.mgmt`; runs on the GPS time server itself |
| **Would extend** | [Stratum 1 NTP](/docs/roadmap/stratum1/), now the NTP Appliance item (taking over its open telemetry and alerting tasks), [ADR-0030](/docs/architecture/decisions/substrate/0030-site-certificate-hierarchy/), [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/) |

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
- **The console is read-only, open on the LAN and served over HTTPS.** Anyone on the network can
  see the server's state, and nothing on the page changes it. Its certificate is a site
  certificate: the mobile site's while the server is in the lab, the home site's once it moves.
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
the lab server (`stratum1.mobile.deevnet.net`), over HTTPS with a mobile site certificate, before the server moves home. Its page shows:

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

## The design so far

**The owner settled the design below on 2026-12-18. Version planning will turn it into ADRs where
a decision needs one.**

- **One Go binary does all of it.** It is a static arm64 build with the page, its charts and their
  scripts embedded. It loads nothing from the internet, so the console works on a site with no
  internet.
- **It reads chrony and gpsd through their own interfaces.** It uses chrony's command socket (what
  `chronyc` uses) and gpsd's JSON on port 2947. It runs no CLI tools.
- **It samples every 16 seconds and writes one row a minute.** The 16-second samples (chrony's
  pulse poll) stay in memory for the live view. Each minute becomes one row (minimum, median,
  maximum) in SQLite, written in batches about every 5 minutes. Thirty days is about 43,000 rows, a
  few MB.
- **Health uses fixed thresholds from the phase 1 results.** **Green:** a 3D fix, the pulse
  selected, stratum 1, and the pulse's standard deviation under 5 µs. **Amber:** no fix while the
  pulse still holds, or a standard deviation from 5 to 50 µs. **Red:** the pulse not selected
  (chrony fell back to NIST), or not synchronised. v1 builds them in; v2 makes them settings.
- **The certificate comes from the site, as ADR-0030 lays down.** After a card is flashed,
  `certs.yml` issues a one-year leaf from the site's Substrate CA (corrected 2026-12-18: not
  OpenBao, per ADR-0031 §4) (CN
  `stratum1.<site>.deevnet.net`, with `ntp1` and the host's FQDN as SANs) and installs it over SSH.
  The image carries no key, so the card stays generic.
- **Without a certificate the console does not start.** NTP is not affected. There is no plain
  HTTP and no self-signed fallback.
- **Releases come from GitHub, through the Builder.** CI cross-builds the arm64 binary and attaches
  it, with its sha256, to a tagged release. The `pi-ntp` image build and the role both fetch it on
  the Builder, check the checksum, and copy it to the appliance. The appliance itself downloads
  nothing.
- **A role in `ansible-collection-deevnet.mgmt` keeps a running appliance current.** It installs a
  new release and its configuration and restarts the service, with no reflash. The certificate
  tasks join `certs.yml` in the same collection.
- **The server moves home only once v1 is running.** The console has to have proved itself in the
  lab first. The move also waits on the home site having its own Substrate CA, to issue the
  certificate.

## Versions

- **v1, the MVP:** the read-only console with lock state, graphs, sky, clients and the event log,
  over 30 days of history kept on the card, installed by the `pi-ntp` image.
- **v2:** settings behind a login (the NMEA offset, the fallback servers); the console measures
  other clocks against GPS time, such as the home core router, the way the two-hour test did by
  hand; history is also pushed to the site's metrics store, once substrate metrics are decided.
- **Later:** push alerts through ntfy when the fix, the lock or the offset degrades, and again when
  it recovers; installation by Ansible on a board that is not a Pi (an Orange Pi Zero 3 or a Radxa
  Zero 3E); longer history, downsampled.

**On the roadmap these versions are numbered with the server's.** v1 there is this v1. v2 there is
the move home on a lasting board. This page's v2 is v3 there.

## Open questions

- **When the home site's CA is ready.** The move home waits on it, and it belongs to the
  [Home Site](/docs/roadmap/site-work/home-site/) roadmap item. Version planning records it as a
  dependency of the move, not as part of the appliance.
- **Which ADRs this needs.** These candidates are decided at version planning:
  - an appliance serving its own console on the substrate;
  - Go with SQLite, kept on the card;
  - a release fetched by the Builder rather than by the appliance.
- **How v2's login works.** A local password, or the site's identity directory
  ([ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/)), which the
  home site does not have. An ADR when v2 is planned.
- **How fast the card wears.** The design expects a few MB in 30 days. Measure the actual writes
  over a week on the lab server to confirm it.
- **Where the Stratum 1 plan's other open tasks go.** The appliance takes over the plan's telemetry
  and alerting tasks. The accuracy and antenna requirements stay with the server. Version planning
  rewrites the plan.
