---
title: "Hypervisor Storage: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/hypervisor-storage/
  - /projects/hypervisor-storage/
weight: 5
tasks_completed: 5
tasks_in_progress: 0
tasks_planned: 3
---

# Hypervisor Storage: Project Plan

Give each hypervisor a deliberate, documented storage layout, and make the storage a rebuild
depends on recoverable from code.

**Roadmap item:** [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

The hypervisors' storage grew by hand. Nothing records why each node is laid out the way it is, and
until recently nothing recorded the layout at all. This project first captures what exists, so a
rebuild recreates it, and then improves it.

**In Scope**
- Recording each node's data-disk storage in inventory, and recreating it from there
- A storage standard for hypervisors: which disk holds what, pool naming, thin versus thick
- Bringing `dv02hyp001p01` and `dv02hyp002p02` in line with that standard
- What happens to guest disks, and guest configuration, when a node's OS disk is rebuilt

**Out of Scope**
- Shared storage across nodes: not planned
- The VM disk model (OS disk versus data disk), which that page already defines

---

## Current layout of dv02hyp001p01

Read on the node on 2026-09-14 with `lsblk`, `vgs` and `lvs`.

| Disk | Size | Volume group | Contents |
|---|---|---|---|
| OS disk | 476.9G | `pve` (installer) | root 96G, swap 8G, thin pool `data` 348.8G (`local-lvm`), 16G free. Holds VM 100's disk. |
| Data disk | 1.8T, one partition | `vgbigdata` | thin pool `bigthin` 1.07T (`local-lvm-big-thin`): the Fedora template and the provisioner VMs. Thick LVs for VM 104 (`local-lvm-big`, an `lvm` storage on the same volume group). 442.86G free. |

Things this layout does not explain:
- **Two thin pools.** The installer's `local-lvm` on the OS disk is nearly unused, while management
  VMs go to the data disk.
- **Mixed provisioning.** VM 104 uses thick volumes directly in `vgbigdata` (storage
  `local-lvm-big`), beside a thin pool in the same volume group.
- **The name.** `local-lvm-big-thin` suggests the installer's local storage, but it lives on
  another disk.
- **Different pools per node.** `dv02hyp002p02` uses `local-lvm`, so the image factory needs a
  per-node storage override.
- **No redundancy.** Each data disk is a single disk. Losing it loses every VM disk on it.

---

## Record the layout as code ✅

- ✅ Declare `dv02hyp001p01`'s data-disk volume group, thin pool and PVE storage entries in inventory,
  applied by `deevnet.builder`'s `proxmox_node_storage` role. A reinstalled OS disk gets its
  storage entries back; a replacement data disk gets its volume group and pool recreated. {{< added "2026-09-14" >}}

Done 2026-12-05: declared since 2026-09-14. The same role, declared the same way, gave
`dv02hyp003p01` its storage entries back after its reinstall
([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)).

## Decide the standard ✅

- ✅ Write a hypervisor storage standard: the OS disk holds the OS only (or also guests); where
  templates, management VMs and data disks live; thin versus thick; how pools and storage IDs
  are named {{< added "2026-09-14" >}}
- ✅ Decide what a data-disk failure should cost, and whether that calls for redundancy or for
  backups {{< added "2026-09-14" >}}

Done 2026-12-05: the [Hypervisor Storage standard](/docs/standards/hypervisor-storage/) and
[ADR-0055](/docs/architecture/decisions/substrate/0055-hypervisor-storage-layout/), decided while
`dv02hyp003p01` and `dv02hyp004p01` were built to it. A lost disk costs a rebuild from code and a
restore from backup; there is no redundancy.

## Converge the nodes 🔄

- ✅ Build `dv02hyp003p01` and `dv02hyp004p01` to the standard from their first install: NVMe OS
  disk with `local-lvm` and the reserved space, SATA data disk as `vg_data`/`data-lvm`
  ([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)) {{< added "2026-12-05" >}}
- ⏳ Bring `dv02hyp001p01` to the standard: retire or repurpose the unused `local-lvm`, move VM 104
  off thick volumes or document why it stays, and rename storage where it is worth the migration {{< added "2026-09-14" >}}
- ⏳ Apply the same standard to `dv02hyp002p02`, and drop the image factory's per-node storage
  override if the pools converge {{< added "2026-09-14" >}}
- ⏳ Fit a new OS disk in `dv02hyp001p01` and `dv02hyp002p02` as each is reinstalled, and keep each
  old disk, still working, as a spare in the [Hardware Register](/docs/platforms/hardware/register/)
  ([R-19](/docs/policies/risk-management/risk-register/)) {{< added "2026-12-06" >}}

## Guest configuration survives a rebuild ✅

- ✅ Guest definitions live in `/etc/pve` on the OS disk, so a reinstall loses them even when their
  disks survive on the data disk. Back them up, or rely on rebuilding every guest from code, and
  say which in the recovery runbook. {{< added "2026-09-14" >}}

Done 2026-12-05: every guest is rebuilt from code, and `/etc/pve` is not restored. A reinstall of
`dv02hyp003p01` kept a test VM's disk on `data-lvm` intact and dropped its definition;
`make hypervisor-orphans` in `deevnet.builder` reported the leftover volume and removed it on
request. The [Build a Hypervisor](/docs/runbook/substrate/building-recovery/build-hypervisor/)
runbook says so in its first step.
