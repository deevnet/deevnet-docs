---
title: "NTP Appliance Console"
weight: 7
---

# NTP Appliance Console

Part of the [NTP Appliance](/docs/roadmap/stratum1/): the GPS time server's own console.

Shows whether the GPS time server's time is good and how it has done over 30 days, on a read-only
HTTPS page and API served by the server itself, with nothing else needed from the site
([ADR-0059](/docs/architecture/decisions/substrate/0059-ntp-appliance-reports-on-itself/)).

| | |
|---|---|
| **Repository** | [`deevnet-ntp-appliance`](https://github.com/deevnet/deevnet-ntp-appliance), Go ([version](/docs/platforms/software-catalog/#deevnets-own-software)) |
| **Runs on** | The GPS time server (the inventory's `ntp_appliances` group), as the `deevnet-ntp-appliance` service under its own user; installed by the `pi-ntp` image and by the `deevnet.mgmt` role `ntp_appliance` |
| **Reads** | chrony's command port on localhost (monitoring only), gpsd's JSON on localhost, and the client list a root timer writes every minute |
| **Writes** | Its own state directory: one SQLite row a minute, written every 5 minutes, and an event for every change of state |
| **Serves** | `https://stratum1.<site>.deevnet.net`: the page and `/api/v1`, read-only, open on the LAN, with a site certificate |

**It judges every reading green, amber or red.** Green is a 3D fix, the pulse selected, stratum 1
and the pulse's standard deviation under 5 µs. Amber is no fix while the pulse still holds, or a
standard deviation from 5 to 50 µs. Red is the pulse not selected, chrony unsynchronised or not
answering, or over 50 µs. Each change goes in the event log; nothing is pushed to anyone.

**It checks the chain from the GPS to the clock itself, not only chrony's word.** chrony can be
fooled: it kept a loose wire's mains hum selected as the pulse, and it keeps a pulse whose samples
have stopped as its reference, coasting. So the console counts the pulse's edges from the kernel
(one a second), and shows each link: gpsd reporting, the pulse on the wire, chrony answering, gpsd
passing the time of day to chrony, and chrony taking pulse samples. A broken link is red, and
named. All of these were found, and each fix proved, by the v1 failure tests
([plan](/docs/roadmap/stratum1/plan/)).

**It cannot change the time service, and it keeps no position.** The command port answers
monitoring requests only, gpsd is sent only the request to stream reports, and the unit gives the
console no capability but binding port 443. The antenna's location is never stored or served.

**On repair, it needs only its certificate.** A reflashed card carries the console but no key; it
starts once `certs.yml` has issued its certificate. Its history is on the card and is lost with
it: it is a view of the last 30 days, not a record anyone depends on. A newer release is installed
by the role, with no reflash.
