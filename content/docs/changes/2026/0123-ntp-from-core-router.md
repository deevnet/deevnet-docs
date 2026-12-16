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
| **Status** | **Planned.** To run before CHG-0122's move to the F12. PRs open: deevnet.net #68 (B), deevnet.builder #86 and deevnet.mgmt #169 (C) |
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
| Router upstream, switch, AP | Not yet read (Prerequisites) |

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

- [ ] Read the router's current NTP upstream: `ntpq -pn` on the router, or Services → Network
  Time → General
- [ ] Read what the switch and the AP use for time, and whether each can be pointed at a server
- [ ] [deevnet.net #68](https://github.com/deevnet/ansible-collection-deevnet.net/pull/68) (B) merged and installed on the Builder (`make install-dev`)
- [ ] [deevnet.builder #86](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/86) (C) merged and installed, then [deevnet.mgmt #169](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/169) (C), whose CI needs #86
- [ ] Runs before CHG-0122's move to the F12 (owner's decision, 2026-12-15). The router backup
  taken at the end of this change is the one the F12 should carry
- [ ] Router configuration backup taken (`make backup-router`)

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

- [ ] A: router synced to NIST, stratum 2
- [ ] B: every Kea subnet hands out its gateway as NTP, declared in the role
- [ ] C: every Fedora VM and Proxmox host syncs to its gateway only
- [ ] D: switch and AP set, or recorded as not settable
- [ ] Backups committed

## Outcome

Not yet run.

## Follow-ups

- When [Stratum 1 NTP](/docs/roadmap/stratum1/) has a server on the network, the router takes it
  as its preferred source and keeps NIST as fallback; nothing downstream changes.
