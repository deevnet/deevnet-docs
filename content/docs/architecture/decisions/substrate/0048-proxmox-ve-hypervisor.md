---
title: "ADR-0048: Proxmox VE as the Hypervisor"
weight: -48
---

# ADR-0048: Both Hypervisors Run Proxmox VE, Unclustered, Because It Is Free and Fits Small Single Nodes

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made before the site's records began; the owner gave its reasons on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | The hypervisor on the management and tenant hypervisors. Not how they are installed, which is the [Builder](/docs/roadmap/infrastructure/substrate/builder/) roadmap's; not the tenant fabric built on it, which is [ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/) |
| **Related** | [ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/) (the EVPN fabric on Proxmox SDN), [ADR-0013](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/) (service VMs), [ADR-0046](/docs/architecture/decisions/substrate/0046-vm-hardware-profile/) (their virtual hardware), [Management Hypervisor](/docs/platforms/management-plane/management-hypervisor/), [Tenant Hypervisors](/docs/platforms/tenant-compute/tenant-hypervisors/) |

---

## Context

**Every other substrate decision assumed a hypervisor no record chose.** ADR-0001 builds the tenant
fabric on Proxmox SDN, ADR-0013 places service VMs on it, and ADR-0046 sets their hardware, but none
of them asks why Proxmox VE. This record writes down the reason, after the fact.

**The site is a mobile kit of small machines, each a hypervisor of its own.** The management and
tenant hypervisors are repurposed Dell OptiPlex Micros, one each, unclustered.

## Options considered

The alternatives below are named for the record. **None was evaluated at the time**; the reasons
are the owner's.

| Option | For | Against |
|---|---|---|
| **Proxmox VE** | Free, every feature without a subscription; KVM, a REST API and SDN on a single node | The enterprise repository is a subscription; installed by hand from its ISO today |
| VMware ESXi / vSphere | Mature | Licensed, and no longer free for this use |
| XCP-ng, plain libvirt/KVM | Free | Not weighed |

## Decision

**Both hypervisors run Proxmox VE, each a single node, not a cluster.** The owner's reasons:

- **It is free, with no license gate.** The site runs every feature it uses from the no-subscription
  repository.
- **It fits small single nodes.** Nothing requires a cluster, which suits a kit of mini PCs that are
  carried and powered off.

## Consequences

- **The tenant fabric, workload provisioning and VM verification are built on Proxmox's API and
  SDN** (ADR-0001, ADR-0015, ADR-0046). Changing hypervisor would mean rebuilding all three.
- **Without a cluster, nothing enforces VMID uniqueness across the two nodes.** The site allocates
  VM identities itself ([Compute](/docs/architecture/substrate/compute/)).
- **Major upgrades follow Proxmox's path**, one release at a time, under a change record
  ([Patching](/docs/runbook/substrate/lifecycle/patching/)).
- **Installation is manual until the unattended ISO is finished**
  ([Builder](/docs/roadmap/infrastructure/substrate/builder/) roadmap).
