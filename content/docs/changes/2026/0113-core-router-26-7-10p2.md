---
title: "CHG-0113: The Core Router Updated to OPNsense 26.7.10p2"
weight: -113
---

# CHG-0113: The Core Router Updated to OPNsense 26.7.10p2

| | |
|---|---|
| **Date** | 2026-12-05 |
| **Change type** | Upgrade |
| **Classification** | Routine |
| **Status** | **Complete, 2026-12-05**; recorded after the fact the same day |
| **Window** | About 17:00 EST, a few minutes. Before the discovery report of 17:03, which found it applied. No reboot: the router forwarded and its web interface answered throughout |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` |
| **Automation** | None: applied by hand through OPNsense's web interface |
| **Risk** | Not assessed beforehand |
| **Related changes** | [CHG-0096](/docs/changes/2026/0096-core-router-26-7-10/), the last update recorded after the fact; [CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/) and [CHG-0112](/docs/changes/2026/0112-hypervisors-openssl-point-updates/), the same day's hypervisor patching |
| **Related incidents** | None |
| **Related runbooks** | [Core Router Patch](/docs/runbook/substrate/lifecycle/core-router-patch/) |

---

## Summary

**This record was written after the change, because none was opened before it; the operator chose
to apply it at once and record it afterwards.** After the day's hypervisor patching, the operator
asked whether the core router needed updates. The update watcher has no access to the router
(CHG-0082), so a read-only check through the router's firmware API was prepared; before it ran, the
operator applied the waiting update from the web interface's firmware page.

**It was a packages-only point update within 26.7.10,** to 26.7.10p2, with the `os-wol` plugin.
The FreeBSD base and kernel sets were unchanged, so the router did not reboot.

## Goal

The router on the latest 26.7 point release.

## Scope

**In scope:** OPNsense and the packages its firmware update brought with it.
**Out of scope:** any change to the router's configuration.

## Risk and impact

Not assessed before the change. **No outage was seen:** from 17:00:40 the Builder checked the
router's web interface and a ping through it to `1.1.1.1` every 5 seconds, and both answered
every time until the operator reported the update finished. The operator saw no reboot. Discovery
at 17:03 read every system through the router, none missing.

## Procedure

Not recorded in detail. The update was applied from the web interface's firmware page.

## Verification

From the discovery reports (`make discover`, kept on the Builder in `/srv/discovery`):

| Item | Before (2026-12-02) | After (2026-12-05 17:03) |
|---|---|---|
| OPNsense | 26.7.10 | 26.7.10p2 |
| FreeBSD base | 15 (base set 26.7.10) | 15 (base set 26.7.10) |
| Kea DHCPv4 | 3.0.5 | 3.0.5 |
| Unbound | 1.26.2 | 1.26.2 |
| `os-isc-dhcp` | 1.0_7 | 1.0_7 |
| `os-wol` | 2.5_4 | 2.5_5 |

The router reports no reboot pending (`needs_reboot` 0). The same report found 16 systems
answering, no pin drift and no network drift.

## Undo

A point update is undone forward. The way back to 26.7.10 would be a reinstall and a restored
configuration from the inventory's router backup.

## To close

**This change closes when every item below is done.**

- [x] The update applied
- [x] The new version read and confirmed: discovery report, 2026-12-05 17:03
- [x] The Software Catalog lists 26.7.10p2

## Outcome

**The router runs OPNsense 26.7.10p2, with no interruption to the site.** As with CHG-0081 and
CHG-0096, what the change lacked was the record, the release notes and the backup before it.

## Follow-ups

- [x] Run `make backup-router` (operator), so the inventory holds 26.7.10p2's configuration: done 2026-12-05 ([ansible-inventory-deevnet#162](https://github.com/deevnet/ansible-inventory-deevnet/pull/162))
- [ ] The read-only firmware check prepared for this change (`core/firmware/check`, then
  `status`, through the router's API) belongs in the scoped router-update automation (CHG-0096's
  follow-up), so the next update starts from a record and a check
