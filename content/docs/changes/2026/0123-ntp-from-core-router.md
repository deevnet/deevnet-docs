---
title: "CHG-0123: The Core Router as the Site's Time Source"
weight: -123
---

# CHG-0123: The Core Router as the Site's Time Source

| | |
|---|---|
| **Date** | 2026-12-15 |
| **Change type** | Configuration |
| **Classification** | Routine. Each part changes where a clock takes its time from, not the time itself: a wrong source shows as a source going unreachable, which the checks below catch before the next part starts |
| **Status** | **Complete, 2026-12-18.** Run 2026-12-16: A–D done on every reachable system; the router is on NIST at stratum 2 and measured no worse than on the pool, better on its median offset. `dv02hyp003p01` and `dv02hyp004p01` descoped by the owner on 2026-12-18 |
| **Window** | About an hour, from the Builder. No outage expected |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` (OPNsense: ntpd and Kea); the management-plane VMs; the hypervisors; `dv02acc001p01`; `dv02wap001p01` |
| **Automation** | A: by hand in the router's web interface (ntpd has no API). B: `deevnet.net` `opnsense_dhcp`, converging `option_data.ntp_servers` on every subnet. C: `deevnet.builder` `time_sync` role, applied by deevnet.builder's `site.yml` (the Builders, the hypervisors) and deevnet.mgmt's (the management-plane VMs), tag `time_sync`. D: by hand on the switch and in the controller |
| **Risk** | Low. Every zone already has a pass rule to its own gateway on UDP 123 (the firewall role's gateway service rules), so no firewall change is needed. The router becomes the single time source for the site until [Stratum 1 NTP](/docs/roadmap/stratum1/) lands; a clock that loses it drifts slowly rather than failing |
| **Related changes** | [CHG-0122](/docs/changes/2026/0122-core-router-f12/) (the router hardware move; see Prerequisites) |
| **Related incidents** | None |
| **Related runbooks** | [Core Router console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/) |

---

## Summary

The core router becomes the one NTP server every substrate host and device uses, and it takes its
own time from NIST. Getting the router onto a stratum 1 source of our own is the
[Stratum 1 NTP](/docs/roadmap/stratum1/) project, not this change.

What was found on 2026-12-15, read-only from the Builder:

| Where | Time sources today |
|---|---|
| `dv02nms001v01`, `dv02col001v01` (DHCP on management) | Kea already hands out `ntp_servers = 10.20.99.1`; chrony uses it **and** `2.fedora.pool.ntp.org` |
| `dv02idn001v01`, `dv02prv001v01`, `dv02msg001v01`, `dv02obj001v01`, `dv02obs001v01` (static addresses) | `2.fedora.pool.ntp.org` only: a static host gets no DHCP options |
| `dv02bld001v01` (static) | `server _gateway iburst`, set by hand, not by any role |
| `dv02hyp001p01`, `dv02hyp002p02` | `2.debian.pool.ntp.org` only (Proxmox default) |
| `dv02hyp003p01`, `dv02hyp004p01` | Not reachable at the time; expected to match the other two |
| Router upstream | `0.`–`3.opnsense.pool.ntp.org`, each marked Pool; synced to a stratum 2 server (`t1.time.gq1.yahoo.com`, about 61 ms away), so the router served stratum 3 |
| `dv02acc001p01` | TP-Link's factory setting: `system-time ntp UTC+08:00 133.100.9.2 139.78.100.163 12`, so its clock read eight hours ahead of UTC. Settable over the CLI |
| `dv02wap001p01` | The controller's site NTP setting off (`ntpEnable: false`). The Open API reads it but cannot set it |

So Kea's NTP option is set already, but nothing in inventory declares it, and most hosts never
use it: they have static addresses, or they sync to public pools alongside it. A dry run of the
DHCP role with B (`playbooks/dhcp.yml --check`) found the option set on five of the six subnets;
`tenant_dev` is the only one it changes, from empty to `10.20.45.1`.

## Scope

**In scope:**

- **A.** The router's ntpd takes time from NIST: `time-a-g.nist.gov`, `time-b-g.nist.gov`,
  `time-a-wwv.nist.gov`, `time-b-wwv.nist.gov`, without `iburst` (NIST asks clients not to query
  more often than once every 4 seconds). It keeps serving every interface.
- **B.** Every Kea subnet hands out its own gateway as the NTP server (option 42), declared in
  `opnsense_dhcp` next to `routers` and `domain_name_servers`, so a subnet that lacks it is put
  right and one changed by hand is put back.
- **C.** Each Fedora VM and Proxmox host uses its gateway as its only NTP source: the public
  `pool` line goes, and a `server <gateway> iburst` line is written by Ansible, whether the host
  is on DHCP or static. The Builder's hand-made line is replaced by the same.
- **D.** The access switch and the AP use `10.20.99.1`, or their own segment's gateway, if each
  lets an NTP server be set.

**Out of scope:** the router's own upstream beyond NIST (Stratum 1 NTP); tenant devices and tenant
Pis, which take option 42 from B if their software uses it; lab Pis; any firewall rule.

## Prerequisites

- [x] Read the router's current NTP upstream: `ntpq -pn` on the router, or Services → Network
  Time → General
- [x] Read what the switch and the AP use for time, and whether each can be pointed at a server
- [x] [deevnet.net #68](https://github.com/deevnet/ansible-collection-deevnet.net/pull/68) (B) merged and installed on the Builder (`make install-dev`)
- [x] [deevnet.builder #86](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/86) (C) merged and installed, then [deevnet.mgmt #169](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/169) (C), whose CI needs #86
- [x] Runs before CHG-0122's move to the F12 (owner's decision, 2026-12-15). The router backup
  taken at the end of this change is the one the F12 should carry
- [x] Router configuration backup taken (`make backup-router`)

## Procedure

1. **A — router upstream.** In Services → Network Time → General, replace the time servers with
   the four NIST servers above; leave interfaces as they are. Save.
2. **Check A.** On the router, `ntpq -pn` shows the NIST servers reachable and one selected
   (`*`) within a few minutes; the router's stratum is 2. From the Builder,
   `scripts/timecheck/timecheck.sh` from `deevnet.mgmt` (mgmt #168) still shows `10.20.99.1` reachable and the NIST offset a few ms at most.
3. **B — plan.** In `deevnet.net`, `ansible-playbook playbooks/dhcp.yml --check` (the role reads the
   subnets and reports drift without writing). Expect `option_data.ntp_servers` reported only on subnets
   that lack it, each to its own gateway, and nothing else. Stop on anything else.
4. **B — apply.** `make dhcp`. The role reads every subnet back and fails if anything it was not sent
   moved.
5. **Check B.** On `dv02nms001v01`, renew the lease: `ntp_servers` in the lease is still
   `10.20.99.1`. A subnet that changed in step 3 is checked the same way from a host on it where
   one exists.
6. **C — apply** to one VM first, then the rest of the management plane, then the Builders and
   the hypervisors, one at a time: in deevnet.mgmt, `ansible-playbook playbooks/site.yml --tags
   time_sync --limit dv02obs001v01`, then the other VMs; in deevnet.builder, the same with
   `--limit` each Builder and each hypervisor. The role waits for chrony to sync and fails if
   any other source is left. On each: `chronyc -n sources` shows only its gateway, selected
   (`*`), reach climbing; `chronyc tracking` shows the offset settling under a millisecond.
7. **D.** Point the switch and the AP at their gateway where they allow it; check each shows the
   correct time.
8. **Backups.** Router backup again; the operator seals it.

## Undo

- **A:** put back the servers read in the Prerequisites.
- **B:** remove `ntp_servers` from the role's declared settings; the field stays on the router
  (the role never clears a field it does not declare) and does no harm. Clear it by hand if
  wanted.
- **C:** re-run with the public pool restored, or put the `pool` line back by hand; chrony picks
  it up on `systemctl restart chronyd`.
- **D:** put back what was read in the Prerequisites.

## To close

- [x] A: router synced to NIST, stratum 2
- [x] B: every Kea subnet hands out its gateway as NTP, declared in the role
- [x] C: every Fedora VM and Proxmox host syncs to its gateway only (`dv02hyp003p01`, `dv02hyp004p01` descoped, 2026-12-18)
- [x] D: switch and AP set, or recorded as not settable
- [x] Before and after measured: the router's accuracy no worse than on the pool
- [x] Backups committed ([inventory #183](https://github.com/deevnet/ansible-inventory-deevnet/pull/183), merged 2026-12-16)

## Outcome

**Run on 2026-12-16 from the Builder, the operator in the router's web interface and the
controller.** No outage, no rollback. Collections republished on the Builder from `main` first
(the user-level copies dated from 2026-11-27).

| Step | Time (UTC) | Result |
|---|---|---|
| Prerequisites | 2026-12-15 – 12:47 | Upstream, switch and AP read (Summary). Router backup taken by the operator. Router baseline measured, 12:13–12:43 (below) |
| 1 | about 12:47 | The four NIST servers entered, Pool and Prefer unchecked (each is one server, not a pool), service restarted |
| 2 | 12:49–12:56 | ntpd unsynchronised after the restart (stratum 0, `INIT`), then synced to `time-a-g.nist.gov` at 12:52: stratum 2. Its root dispersion fell from 943 ms to 6.8 ms by 12:56. Read by querying the router over NTP from the Builder, as SSH to the router is refused for the automation key |
| 3 | 12:56–13:00 | Plan: one change, `tenant_dev: option_data.ntp_servers: '' -> '10.20.45.1'`, nothing else |
| 4 | 12:56–13:00 | `make dhcp`: that change, read back; `failed=0` |
| 5 | 12:56–13:00 | `dv02nms001v01`'s lease, from `10.20.99.1`, carries `ntp_servers = 10.20.99.1` (not renewed by force: the management subnet's value did not change). No inventory host is on `tenant_dev` |
| 6 | 12:56–13:00 | `dv02obs001v01`, then the other six management-plane VMs, then `dv00bld001p01`, `dv02bld001v01`, `dv02hyp001p01`, `dv02hyp002p02`, each re-run with no change. Every one: one source, its gateway, selected (`*`), stratum 3. `dv02hyp003p01`, `dv02hyp004p01` unreachable, not done |
| 7 | 13:00–13:12 | Switch: `system-time ntp UTC 10.20.99.1 10.20.99.1 12`, saved; its clock reads UTC to the second. AP: site NTP enabled with `10.20.99.1` by the operator; the API reads `ntpEnable: true` |
| 8 | by 13:13 | Router backup taken and sealed by the operator; committed in [inventory #183](https://github.com/deevnet/ansible-inventory-deevnet/pull/183) |

**Departures:**

- The switch rejected `UTC+00:00` ("Invalid parameter"; the CLI's caret is offset by the
  prompt's length, so it seemed to point at the backup server). It takes plain `UTC`, and prints
  it as `UTC+00:00` in `show system-time`. Fixed in
  [deevnet.net #70](https://github.com/deevnet/ansible-collection-deevnet.net/pull/70) and
  [inventory #182](https://github.com/deevnet/ansible-inventory-deevnet/pull/182), after
  [#69](https://github.com/deevnet/ansible-collection-deevnet.net/pull/69) and
  [#181](https://github.com/deevnet/ansible-inventory-deevnet/pull/181) added the setting. The
  same address as main and backup server is accepted.
- Step 2's `ntpq -pn` and `timecheck.sh` were replaced by NTP queries to the router, which show
  the same: the reference it selected and its stratum.

### Accuracy, before and after

The owner asked for evidence that leaving the pool makes time no worse. From the Builder, every
16 s for 30 minutes (before 12:13–12:43, after 13:26–13:56 UTC): an NTP query to the router, one to a NIST server (the four in turn, so NIST's
one-query-per-4-s limit holds), and one to `time.cloudflare.com` as a second, independent
reference. Router minus reference cancels the Builder's own clock. Margins of error are 95%
intervals from a block bootstrap (2-minute blocks, as neighbouring samples are correlated).

| Router error (ms) | Before (pool) | After (NIST) | After − before (95% interval) | |
|---|---|---|---|---|
| vs NIST, median | −3.91 | −2.46 | −1.45 (−1.99 to −0.71) | **better** |
| vs NIST, spread (s.d.) | 5.47 | 5.48 | +0.01 (−1.27 to +1.43) | same |
| vs NIST, 95% of samples within | 15.1 | 13.6 | −1.49 (−7.6 to +6.2) | same |
| vs NIST, fastest quarter, median | −0.62 | +0.45 | −0.17 (−3.06 to +2.32) | same |
| vs Cloudflare, median | −4.77 | −3.56 | −1.20 (−1.32 to −1.03) | **better** |
| vs Cloudflare, spread (s.d.) | 2.00 | 2.46 | +0.46 (−0.75 to +1.33) | same |

The path to NIST was alike in both runs: median round trip 48.0 and 48.7 ms. The router's stratum
went from 3 to 2, and its own error bound (root distance) from 50 to 32 ms. Nothing measured worse.

**What this does not show** is the router's absolute offset to better than about ±18 ms: the
Builder reaches the internet over a Wi-Fi link and several hops, and an NTP offset can be wrong by
up to half the round trip if the path is lopsided. Both runs share that path, so the comparison
holds; the fastest quarter of samples, least delayed on that link, puts the router within about
±3 ms of NIST.

**Hosts.** Each host's clock against its own gateway, best of four NTP queries from the host:
before, the hosts followed five different pool servers and spread over 3.04 ms (−1.04 to
+2.00 ms); after, 0.107 ms (−0.040 to +0.067 ms).

**Method notes.** The router's ntpd drops a client querying more often than about once every 8 s
on average (`KoD RATE`, then silence): two runs at 4-s rounds and one that overlapped chrony's
restart on the Builder lost most of their samples and were rerun. Measuring from a host while its
own chrony restarts has the same effect.

### Closing, 2026-12-18

**The two unreachable hypervisors were descoped, and the hosts' jitter has settled.** The owner
descoped `dv02hyp003p01` and `dv02hyp004p01`: they are likely to serve the home site, which is not
decided yet, and whoever brings them back applies `time_sync` then (`--tags time_sync --limit
<host>` in deevnet.builder). The jitter recheck, read with `chronyc -n tracking` on each host at
about 14:00 UTC, found every host at stratum 3 on its own gateway:

| Host | Gateway | RMS offset (ms) |
|---|---|---|
| `dv02bld001v01` | 10.20.99.1 | 0.046 |
| `dv02col001v01` | 10.20.99.1 | 0.025 |
| `dv02nms001v01` | 10.20.99.1 | 0.045 |
| `dv02hyp001p01` | 10.20.99.1 | 0.044 |
| `dv02hyp002p02` | 10.20.50.1 | 0.040 |
| `dv02idn001v01` | 10.20.25.1 | 0.057 |
| `dv02obj001v01` | 10.20.25.1 | 0.034 |
| `dv02obs001v01` | 10.20.25.1 | 0.034 |
| `dv02prv001v01` | 10.20.25.1 | 0.053 |
| `dv02msg001v01` | 10.20.35.1 | 0.018 |

The VMs settled from about 0.5 ms within an hour of the run to 0.02–0.06 ms.

## Follow-ups

- [ ] **`dv02hyp003p01` and `dv02hyp004p01`: apply `time_sync`.** They were descoped here until they came
  back into service at this site. `dv02hyp003p01` did on 2026-12-22 and now runs every service VM
  ([CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/)); `dv02hyp004p01` does with [CHG-0129](/docs/changes/2026/0129-tenant-guests-to-hyp004/).
- The router's preferred source becomes the lab's GPS time server, NIST kept as fallback:
  [CHG-0124](/docs/changes/2026/0124-router-prefers-gps-time-server/).
