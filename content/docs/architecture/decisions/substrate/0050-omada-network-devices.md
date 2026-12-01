---
title: "ADR-0050: TP-Link Omada for Switching and Wireless"
weight: -50
---

# ADR-0050: The Switch, Access Point and Their Controller Are TP-Link Omada, Self-Hosted and Driven by Its API

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made before the site's records began; the owner gave its reasons on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | The vendor of the access switch, the wireless access point and the controller that manages them. Not who owns their configuration, which is [ADR-0009](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/) |
| **Related** | [ADR-0009](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/), [ADR-0013](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/) (the controller's VM), [Access Switch](/docs/platforms/network/access-switch/), [Wireless Access Point](/docs/platforms/network/access-point/), [Network Controllers](/docs/platforms/network/network-controllers/) |

---

## Context

**ADR-0009 decided that inventory owns the network devices' configuration and the controller applies
it, without saying why those devices are Omada.** This record writes the reason down, after the fact.

## Options considered

The alternatives are named for the record. **None was evaluated at the time.**

| Option | For | Against |
|---|---|---|
| **TP-Link Omada** | An Open API on a self-hosted controller; PPSK and a VLAN per SSID; affordable, compact gear | The controller is one more service to run and patch |
| UniFi, Aruba Instant On | Common choices | Not weighed |

## Decision

**The access switch, access point and controller are TP-Link Omada.** The owner's reasons:

- **It is managed through an API**, so inventory can own the configuration (ADR-0009).
- **It does PPSK and a VLAN per SSID**, which the edge-device model needs: a key per tenant and trust
  class, each on its own segment.
- **Its price and size suit a mobile kit.**
- **The controller is self-hosted and works offline**, with no cloud account, so the site runs
  air-gapped.

## Consequences

- **The controller is a substrate service of its own**, on `dv02nms001v01`, with a cold spare on the
  Builder ([Network Controllers](/docs/platforms/network/network-controllers/)).
- **Tenants' Wi-Fi keys live in the controller**, written by the Deevnet API through the same API.
- **Firmware and controller releases are the vendor's**, staged on the artifact server and applied
  by change record.
