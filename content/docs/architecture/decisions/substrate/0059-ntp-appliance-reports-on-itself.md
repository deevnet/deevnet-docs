---
title: "ADR-0059: The NTP Appliance Reports on Itself"
weight: -59
---

# ADR-0059: The GPS Time Server Keeps Its Own History and Serves Its Own Console, a Go Program Installed From a Release the Build Server Fetches

|  |  |
|--|--|
| **Status** | Accepted (2026-12-18): the owner chose each part while shaping the [NTP Appliance proposal](/docs/architecture/proposals/ntp-appliance/) and planning its v1. Corrected the same day, while building v1: §3, §6 and the card's writes (see Corrections) |
| **Date** | 2026-12-18 |
| **Scope** | How the GPS time server shows its state and history: where the console and its history live, what the program is built with, how it reads the time service, how it is secured, and how it is installed and updated. Not the time service itself (chrony and gpsd, configured by the `pi-ntp` image), and not substrate metrics in general, which stay with the [Observability](/docs/roadmap/infrastructure/substrate/observability/) roadmap item |
| **Related** | [NTP Appliance](/docs/roadmap/stratum1/) roadmap, [ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/) (metrics for tenants only), [ADR-0030](/docs/architecture/decisions/substrate/0030-site-certificate-hierarchy/) (site certificates laid down by the build), [ADR-0031](/docs/architecture/decisions/substrate/0031-deevnet-pki/) §4 (the substrate never depends on OpenBao for a certificate), [ADR-0052](/docs/architecture/decisions/substrate/0052-ansible-configures-the-substrate/) (Ansible configures the substrate) |

---

## Context

**The GPS time server keeps good time, but nobody can see it without logging in.** Built from the
`pi-ntp` image on a lab Pi 4, it has been locked to the GPS pulse at stratum 1 since 2026-12-17.
Whether it has a fix and is locked can be read only from `chronyc` and `gpsmon` over SSH. Its
phase 1 accuracy result came from scripts run by hand for two hours, and the server keeps no record
of its own. If it loses the sky, chrony falls back to NIST quietly.

**It is going to a site that has nothing to report to.** The server moves to the home site, which
has no metrics store, no Grafana and, by design, does not need the internet for its time. The site
has no substrate metrics anywhere yet: [ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/)
scoped the metrics store to tenants, and metrics for the substrate are undecided.

**The appliance is small and runs from a microSD card.** The lasting board may have 1 GB of memory
(an Orange Pi Zero 3 or a Radxa Zero 3E), and a card wears with every write.

## Options considered

Where the console and its history live:

| Option | For | Against |
|---|---|---|
| **On the appliance** | Works at any site, with or without the internet or a metrics store; the appliance is whole on one card | History limited by the card; a second place to look once the site has a metrics store |
| On the site's metrics store, with Grafana | Long history beside everything else | The home site has neither; it would decide substrate metrics as a side effect |
| Both from v1 | The best of each | Builds the push before there is anywhere to push to |

What the program is built with:

| Option | For | Against |
|---|---|---|
| **Go, with SQLite** | The site's other software is Go; one static binary with every asset embedded; SQLite batches writes and answers any query | A store to prune |
| Go, with round-robin files | Fixed size, downsampling built in | Awkward for the event log and for queries a fixed archive did not plan for |
| Python, with SQLite | Already on Raspberry Pi OS; quick to change on the box | Packages in the image; heavier on a 1 GB board |

How it reads chrony:

| Option | For | Against |
|---|---|---|
| **chrony's command port on localhost** | Monitoring commands only (`tracking`, `sources`, `sourcestats`), so the console cannot change chrony; needs no privilege | chrony's binary protocol to implement; chrony 4 refuses `clients` and `serverstats` there (see §3) |
| chrony's Unix socket, from the `_chrony` group | The same protocol | The socket also takes control commands |
| Running `chronyc` and parsing its output | Simplest to start | A process forked every sample; output meant for people |

How the console gets its certificate:

| Option | For | Against |
|---|---|---|
| **Issued by `certs.yml` over SSH after flashing** | ADR-0030's way for every substrate host; the card stays generic and carries no key | The console waits for a run before it can start |
| Issued into the image for each hostname | Works from first boot | A private key on a card, to be handled as a secret |
| Self-signed until the site's arrives | Works from first boot | Teaches the operator to click past a browser warning |

How a release reaches the appliance:

| Option | For | Against |
|---|---|---|
| **Fetched by the build server from GitHub, checked, and copied** | The appliance downloads nothing; one place checks every release | The build server is on the path of every update |
| The appliance updates itself | No step for the operator | Outbound access and a trusted release source on the appliance |
| Reflashing the card for every update | Nothing new to build | Downtime, and a visit to the home site for every change |

## Decision

**1. The appliance keeps its own history and serves its own console.** It needs nothing else from
the site. Pushing history to the site's metrics store waits for substrate metrics to be decided
(the roadmap's v3).

**2. One Go program does it, with SQLite on the card.** It is a static arm64 binary with the page,
its charts and their scripts embedded, so the console loads nothing from the internet. It samples
every 16 seconds (chrony's poll of the pulse) and keeps those samples in memory for the live view.
It writes one row a minute (minimum, median and maximum) to SQLite, in batches about every 5
minutes, and deletes rows older than 30 days. Its code is in its own repository,
`deevnet-ntp-appliance`.

**3. It reads the time service and cannot change it.** It reads chrony through chrony's command port
on localhost, which accepts monitoring commands only. It reads gpsd's JSON on localhost port 2947
and sends gpsd only the request to stream reports. chrony 4 answers `clients` and `serverstats`
only on its Unix socket, which also takes control commands, so the console never asks for them: a
fixed root timer runs `chronyc -c clients` and `chronyc -c serverstats` every minute and writes
their output to files the console reads. It keeps no position: gpsd's latitude, longitude and
altitude are never stored or served.

**4. It runs with as little as it needs.** It runs as its own system user, with one added
capability (`CAP_NET_BIND_SERVICE`) to serve port 443. systemd keeps the filesystem read-only to it
except its state directory. The certificate's key is readable by the console's group only.

**5. The console and its API are read-only, open on the LAN, and served only over HTTPS.** The page
draws itself from a versioned JSON API, `/api/v1`, with the server's state, its series, satellites,
clients and events. That API is documented and kept stable for other programs. Nothing served
changes the appliance, so neither the page nor the API needs a login. Settings, and the login they
need, wait for v3.

**6. Its certificate is a site certificate, laid down as ADR-0030 lays down every other.** After a
card is flashed, `certs.yml` issues a one-year leaf from the site's Substrate CA, signed on the
control node through the `site_cert` role as every substrate certificate is
([ADR-0031](/docs/architecture/decisions/substrate/0031-deevnet-pki/) §4), and installs it over SSH.
The console picks up a renewed pair without a restart. The CN is `stratum1.<site>.deevnet.net`, with `ntp1` and the host's FQDN as
SANs. **Without a certificate the console does not start.** There is no plain HTTP and no
self-signed fallback. NTP is not affected.

**7. Releases are fetched by the build server, never by the appliance.** CI cross-builds the arm64
binary and attaches it, with its sha256, to a tagged GitHub release. The `pi-ntp` image build
installs the release current when the image is built. A role in `ansible-collection-deevnet.mgmt`
installs a later release and its configuration on a running appliance and restarts the service,
with no reflash. Both fetch the release on the build server, check its checksum and copy it over.

**8. Health uses fixed thresholds from the phase 1 results.**

- **Green:** a 3D fix, the pulse selected, stratum 1, and the pulse's standard deviation under 5 µs.
- **Amber:** no fix while the pulse still holds, or a standard deviation from 5 to 50 µs.
- **Red:** the pulse not selected (chrony fell back to NIST), or not synchronised.

Each change of state goes in the event log. In v1 nothing is pushed to anyone: alerts are on the
roadmap's Later list.

## Consequences

- **The appliance works at any site, the same way.** A site with no metrics store, no Grafana and
  no internet still gets a working console. The same card works in the mobile lab and at home.
- **History is 30 days.** Longer trends and comparisons across hosts wait for the push to the
  metrics store in v3, or for longer history on the card (Later).
- **Writes to the card stay well inside its endurance.** About 43,000 rows in 30 days, written in
  batches. Each batch writes whole SQLite pages, so the card sees about 140 MB a month, not the few
  MB the rows hold (measured 2026-12-18; the v1 soak checks it over a week).
- **The console cannot harm the time service.** It cannot change chrony, and it changes only its
  own state directory.
- **A new appliance shows nothing until its certificate is installed.** Flashing a card is not the
  last step: `certs.yml` must run, which needs the site's vault opened for the Substrate CA's key.
  At home, the move waits on the home site having its own Substrate CA.
- **Renewal is a person running `certs.yml`.** It is the same as for every other substrate
  certificate (ADR-0030 §6): no timer renews it, and an expired leaf stops the console, though not
  NTP.
- **The API is a promise.** Once `/api/v1` is published, changing it means a `/api/v2` beside it.
- **Anyone on the LAN can see the server's state and the addresses of its clients.** On a private
  site network this is accepted. Neither the page nor the API carries a secret.
- **The appliance is new software for the site to keep.** It needs a Deevnet Software page, a row
  in the Software Catalog, and its own patching through releases.

## Corrections

**Corrected 2026-12-18, while building v1, the day the record was accepted.** Three things were wrong
when the owner chose, and the choices stand on the corrected facts:

- **§6 named OpenBao as the certificate's issuer.** Under ADR-0031 §4, every substrate certificate
  is signed by the site's Substrate CA on the control node, and nothing in the substrate depends on
  OpenBao for one. The appliance follows that rule: its certificate needs the vault, not an
  unsealed OpenBao, and the move home waits on the home Substrate CA.
- **§3 assumed chrony's command port answers `clients` and `serverstats`.** On chrony 4.3 it
  refuses both ("501 Not authorised"); only the Unix socket answers them, and the socket takes
  control commands too. The owner chose a fixed root timer that writes the two answers to files,
  keeping the console unable to change chrony.
- **The consequences put the card's writes at a few MB a month.** One batch measured 16 KB, about
  140 MB a month, because each commit writes whole pages. The owner kept the 5-minute batches and
  set v1's target at under 500 MB a month.
