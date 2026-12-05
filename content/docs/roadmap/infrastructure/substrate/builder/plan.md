---
title: "Builder & Core Services: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/builder/
  - /projects/builder/
weight: 2
tasks_completed: 27
tasks_in_progress: 0
tasks_planned: 0
---

# Builder & Core Services: Project Plan 🔄

Builder infrastructure, network automation, and core services required to provision and rebuild the mobile (mobile) site from bare metal.

- **GitHub:** https://github.com/deevnet
- **Documentation:** https://deevnet.github.io/deevnet-docs/

**Roadmap item:** [Builder & Core Services](/docs/roadmap/infrastructure/substrate/builder/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

Achieve fully automated, repeatable provisioning of the mobile (mobile) site from bare metal to running core services, with complete air-gap recovery capability.

**In Scope**
- Bare-metal provisioning (PXE, Ansible)
- Network infrastructure automation (switching, wireless, routing)
- Image factory for all platforms
- Full air-gap rebuild capability

**Out of Scope**
- Extended management plane (logging, telemetry, secrets, identity — separate project)
- Patch automation and firmware upgrades — see [Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/)
- Full site rebuild event — see [Full Site Rebuild](/docs/roadmap/site-work/mobile/full-rebuild/)
- Application/tenant workload automation (separate per-tenant)
- Cloud infrastructure (this is on-prem only)

---

## Requirements ✅

- ✅ Define substrate inventory and MAC addresses {{< added "2026-01-22" >}}
- ✅ Define network topology and VLANs {{< added "2026-01-22" >}}
- ✅ Define air-gap artifact requirements {{< added "2026-01-22" >}}

---

## Substrate Provisioning ✅

Core infrastructure for building and deploying the substrate.

- ✅ Builder Node Ansible Collection (`deevnet.builder`) {{< added "2026-01-10" >}}
- ✅ Image Packaging - Proxmox Fedora template {{< added "2026-01-10" >}}
- ✅ Image Packaging - Proxmox installer {{< added "2026-01-10" >}}
- ✅ Image Packaging - Raspberry Pi Base Image {{< added "2026-01-10" >}}
- ✅ Bootstrap Node Provisioning Playbook {{< added "2026-01-10" >}}
- ✅ Full Air-Gap Support (Fedora Mirror) {{< added "2026-01-10" >}}

---

## Unattended Hypervisor Install ✅

`dv02hyp001p01` and `dv02hyp002p02` were installed by hand from the standard ISO. Since
2026-12-05 a hypervisor declared for it installs over PXE from the Builder, with no one at its
console ([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/),
[Build a Hypervisor](/docs/runbook/substrate/building-recovery/build-hypervisor/)).

- ✅ Unattended ISO in `deevnet-image-factory`: an embedded answer file with the install disk pinned
  by serial, rendered per node from inventory (`make proxmox-pve-node NODE=`) {{< added "2026-09-27" >}}
- ✅ Install a hypervisor from it, and make it the runbook's install step: `make hypervisor-install`
  installed `dv02hyp003p01` and `dv02hyp004p01`, and reinstalled `dv02hyp003p01` {{< added "2026-09-27" >}}

---

## Inventory & Standards ✅

Documentation and inventory definitions.

- ✅ Hugo-based Documentation Site {{< added "2026-01-10" >}}
- ✅ Standards and Correctness Docs {{< added "2026-01-10" >}}
- ✅ mobile Site Bare-Metal Inventory (MAC addresses) {{< added "2026-09-05" >}}

---

## Network Automation ✅

Automated configuration of network infrastructure. Migration from flat 192.168.10.0/24 to segmented 10.20.x.0/24 VLANs completed 2026-03-25. Authority transition automation completed 2026-03-26.

- ✅ OPNsense Alternatives Evaluation {{< added "2026-01-10" >}}
- ✅ Document network build/rebuild steps in recovery plan {{< added "2026-01-23" >}}
- ✅ mobile VLAN Plan {{< added "2026-09-05" >}}
- ✅ DNS Automation {{< added "2026-03-08" >}}
- ✅ DHCP Automation (Kea subnets auto-created, interface enablement automated) {{< added "2026-03-25" >}}
- ✅ Core Router Automation (OPNsense VLAN creation, firewall rules via API) {{< added "2026-03-25" >}}
- ✅ Access Switch Automation (SG2218 General mode, VLANs, trunk, access ports, default gateway) {{< added "2026-03-25" >}}
- ✅ Implement Network Segmentation (12 VLANs, zone-based firewall policy) {{< added "2026-03-25" >}}
- ✅ Migrate to RFC1918 10 space (10.20.x.0/24 subnets live) {{< added "2026-03-25" >}}
- ✅ Wireless AP SSID-to-VLAN configuration (manual via standalone UI — automation gap documented) {{< added "2026-03-25" >}}
- ✅ Document automation shortcomings and improvement backlog (see migration runbook and Patch Management project) {{< added "2026-03-25" >}}
- ✅ Authority transition automation (bootstrap-auth/core-auth playbooks, DNS/DHCP host records from inventory, IP swap) {{< added "2026-03-26" >}}
- ✅ Unify build sequence documentation (authority transitions and network segmentation inline) {{< added "2026-03-26" >}}
