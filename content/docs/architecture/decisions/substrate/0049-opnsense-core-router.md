---
title: "ADR-0049: OPNsense on the Core Router"
weight: -49
---

# ADR-0049: The Core Router Runs OPNsense, Automated Through Its API, Over pfSense and VyOS

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made before the site's records began; the owner gave its reasons on 2026-12-01, and the VyOS evaluation had recorded why it stayed |
| **Date** | 2026-12-01 |
| **Scope** | The core router's operating system and firewall. Not the edge router, and not the zone policy it enforces ([Network Segmentation](/docs/architecture/network-segmentation/)) |
| **Related** | [VyOS evaluation](/docs/platforms/evaluations/software/network/vyos/) (on hold), [Core Router](/docs/platforms/network/core-router/), [ADR-0009](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/) (inventory owns device configuration) |

---

## Context

**The core router is the site's firewall, resolver and DHCP server, and no record said why it runs
OPNsense.** A VyOS core router once existed, and VyOS was later evaluated as a replacement and put
on hold. That evaluation says why OPNsense stayed; this record adds why it was chosen.

## Options considered

| Option | For | Against |
|---|---|---|
| **OPNsense** | Free; a FreeBSD and pf base with Kea and Unbound bundled; a REST API the `deevnet.net` collection drives; a web UI for auditing the firewall | No PXE or unattended install: installed by hand from USB. Interface addressing has no API |
| pfSense | The same lineage | Netgate's licensing direction, and a less open development process and API |
| VyOS | Cloud-init and an unattended ISO; native CLI and Ansible modules | LTS needs a subscription and the rolling release is less predictable on a core device; no web UI ([evaluation](/docs/platforms/evaluations/software/network/vyos/)) |

## Decision

**The core router runs OPNsense.** The owner's reasons:

- **It is free, on a proven FreeBSD and pf base**, with Kea and Unbound in the box.
- **It was chosen over pfSense** because of Netgate's licensing direction and OPNsense's more open
  development and API.
- **Its Day-2 automation is mature**: the `deevnet.net` collection configures VLANs, firewall rules,
  DNS, DHCP and routes through the API.
- **A manual install is an accepted prerequisite**, like factory-resetting the switch and AP before
  the automated build.
- **The web UI stays useful** for auditing the firewall and one-off diagnostics.

## Consequences

- **A rebuilt router is installed by hand from USB**, then configured from inventory
  ([Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/)).
- **What the API cannot reach is configured once by hand and recorded**, such as interface addresses.
- **Each release line is upgraded in order, under a change record**
  ([Core Router Patch](/docs/runbook/substrate/lifecycle/core-router-patch/)).
- **The decision is revisited** if OPNsense's automation stops being enough, or VyOS LTS becomes
  freely available.
