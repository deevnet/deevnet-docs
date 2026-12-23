---
title: "CHG-0124: The Core Router Prefers the GPS Time Server"
weight: -124
---

# CHG-0124: The Core Router Prefers the GPS Time Server

| | |
|---|---|
| **Date** | 2026-12-18 (planned) |
| **Change type** | Configuration |
| **Classification** | Routine. One time server added to the router's list, marked preferred; the four NIST servers stay. Removing it puts the router back exactly as it is |
| **Status** | Planned |
| **Window** | About an hour, most of it measuring. No outage expected |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` (OPNsense ntpd); reads only from `dv02rpi004p01` (the GPS time server) |
| **Automation** | By hand in the router's web interface (ntpd has no API), as in CHG-0123. Measurement from the Builder: `ntpcmp.py` and `analyze.py` from CHG-0123, with the GPS time server as their second reference in place of Cloudflare |
| **Risk** | Low. The one thing most likely to go wrong: the GPS time server loses its pulse or fails, and the router follows it to a worse source. Guarded by NIST kept in the list (see Risk and impact) |
| **Related changes** | [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/) (the router as the site's time source, on NIST); [CHG-0122](/docs/changes/2026/0122-core-router-f12/) (the router hardware move, which carries this setting in its backup) |
| **Related incidents** | None |
| **Related runbooks** | [Core Router console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/) |

---

## Summary

The core router takes its time from the lab's GPS time server, `dv02rpi004p01`, and keeps NIST as
fallback. Since [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/) every substrate host
and device takes its time from its gateway on the router, and the router from NIST over the
internet. The GPS time server has run at stratum 1 on the GPS pulse since 2026-12-17, within about
a microsecond of GPS time ([NTP Appliance](/docs/roadmap/stratum1/)).

**The router is milliseconds from GPS time today, and the whole site with it.** A first query from
the Builder on 2026-12-18 put the router 2.6 ms ahead of the GPS time server; the plan's two-hour
measurement on 2026-12-17 put it 1.06 ms off (median), wandering between 0.37 and 1.92 ms. The
error is the internet path's: an NTP offset can be wrong by up to half the round trip when the
path is lopsided, and the router reaches NIST over the Builder's Wi-Fi uplink, about 48 ms each
way. The GPS time server is one LAN hop from the router, a few hundred microseconds away.

Nothing downstream changes: DHCP keeps handing out each subnet's gateway (CHG-0123 B), and every
host keeps syncing to its gateway only (CHG-0123 C). Their time simply comes from GPS.

## Goal

- The router selects `10.20.30.14` (`dv02rpi004p01`) as its reference: an NTP query to
  `10.20.99.1` answers stratum 2 with reference ID `10.20.30.14`.
- The router within 0.5 ms of the GPS time server (median over 30 minutes, measured from the
  Builder), against 1–3 ms today.
- The four NIST servers still in the router's list, reachable.
- Every host still on its own gateway only, at stratum 3 (unchanged from CHG-0123).
- The GPS time server's console lists the router among its clients.

## Scope

**In scope:** the router's ntpd list: `10.20.30.14` added, **Prefer** checked, Pool unchecked;
the four NIST servers kept as they are.

**Out of scope:** DHCP and the hosts, which are unchanged; the GPS time server's own configuration;
the home site, whose router prefers the appliance in the NTP Appliance's v2; and what the mobile
router does when that move takes the lab server away (a follow-up below).

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The GPS time server loses its pulse (antenna, wire, no fix) | `dv02rpi004p01` | Its chrony falls back to NIST and serves stratum 2, which is the router's source today. Its console turns red and logs it. The soak's planned unplug test does exactly this, and is now also a test of the router's fallback |
| The GPS time server stops answering (power, card, network) | `dv02rpi004p01` | ntpd marks it unreachable after a few polls and selects among the four NIST servers: the router is back where it is today |
| The GPS time server serves a wrong time | `dv02rpi004p01` | ntpd's selection rejects a source that disagrees with the others beyond their error bounds, so four NIST servers outvote one server gone badly wrong. A small error (milliseconds) would pass: the console's health and the soak are the check for that |
| A lab Pi in the production time path | The site | It is the borrowed board of the NTP Appliance's v1. The owner chose this (2026-12-18). v2 moves the server home: see the follow-up |
| The router cannot reach the server | Firewall | The router's own traffic is not filtered by its rules, and the server serves NTP to every private address. Checked: the Builder already gets answers from `10.20.30.14` |

## Prerequisites

- [ ] Router configuration backup taken: `make backup-router` in `deevnet.net`; the operator seals it
- [ ] Baseline measured from the Builder for 30 minutes: router against the GPS time server and NIST
- [ ] The GPS time server green on its console (`https://stratum1.mobile.deevnet.net`): stratum 1, pulse selected
- [ ] The router's current list read and recorded (the four NIST servers, Pool and Prefer unchecked, from CHG-0123)

## Procedure

### Step 1: Add the GPS time server

In the router's web interface, **Services → Network Time → General**: add `10.20.30.14` to the time
servers, by address, so the router's time never waits on DNS. Check **Prefer**; leave **Pool** and
**Do not use** unchecked. Leave the four NIST servers and the interfaces as they are. Save.

**Verify:**

1. Within about 10 minutes, an NTP query to `10.20.99.1` from the Builder answers stratum 2, with
   reference ID `10.20.30.14`. The router reselects after a few polls; ntpd slews a few
   milliseconds within seconds.
2. The GPS time server's console lists the router's address among its clients.

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: Measure

From the Builder, the same 30-minute run as the baseline: an NTP query every 16 s to the router,
one to a NIST server (the four in turn), and one to the GPS time server. Router minus GPS time
server is the router's own error, to within about ±0.2 ms (half the LAN round trip).

```bash
cd ~/chg-0124-ntp-evidence && python3 ntpcmp.py after 30 && python3 analyze.py before.csv after.csv
```

**Verify:**

1. Router minus the GPS time server: median within 0.5 ms.
2. Router minus NIST: no wider than in the baseline. It is a check through the same lopsided path,
   not of accuracy.

### Step 3: Check the hosts

On each management-plane VM, the Builder and `dv02hyp001p01`, `dv02hyp002p02`: `chronyc -n
tracking` shows stratum 3, its own gateway as reference, and an RMS offset as before (0.02–0.06 ms
in CHG-0123's closing check).

### Step 4: Backup

Router configuration backup again; the operator seals it, and it is committed to the inventory.
It is the one CHG-0122 carries to the F12.

## Verification

The Goal's five points, each checked in Steps 1 to 3.

## Undo

### Undo Step 1

In **Services → Network Time → General**, remove `10.20.30.14` (or check **Do not use**) and save.
The router selects among the NIST servers again within a few polls, as it is today. Undo stays
practical at any time; nothing else depends on the change.

## To close

- [ ] Prerequisites: router backup, baseline measured, the GPS time server green
- [ ] Step 1: the router at stratum 2 on `10.20.30.14`, NIST still listed
- [ ] Step 2: the router within 0.5 ms of the GPS time server (median, 30 minutes)
- [ ] Step 3: every host still on its gateway at stratum 3
- [ ] Step 4: router backup sealed and committed

## Outcome

To be written when the change has run.

## Follow-ups

- **When the GPS time server moves home** (NTP Appliance v2), the mobile router loses its
  preferred source and falls back to NIST by itself. Remove it from the list then, or point the
  router at a second appliance if the mobile site gets one.
