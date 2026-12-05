---
title: "ADR-0055: Hypervisor Storage Layout"
weight: -55
---

# ADR-0055: A Hypervisor's Guests Go on Both Disks, and Part of Its Fastest Disk Is Reserved for a Storage Service

|  |  |
|--|--|
| **Status** | Accepted (2026-12-05): the owner chose the layout and sizes while `dv02hyp003p01` and `dv02hyp004p01` were built |
| **Date** | 2026-12-05 |
| **Scope** | The disk layout of a Proxmox hypervisor built from code: what goes on the OS disk and the data disk, the pool and storage names, redundancy, and what an OS reinstall keeps. Not the storage service itself, which is a later idea; not converging `dv02hyp001p01` and `dv02hyp002p02`, which the [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/) roadmap carries |
| **Related** | [Hypervisor Storage standard](/docs/standards/hypervisor-storage/) (the rules this decides), [ADR-0048](/docs/architecture/decisions/substrate/0048-proxmox-ve-hypervisor/) (Proxmox VE, unclustered), [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/) roadmap |

---

## Context

**The hypervisors' storage grew by hand and nothing explains it.** `dv02hyp001p01` has two thin
pools, one nearly unused, a thick `lvm` storage beside a thin pool on the same volume group, and a
storage named as if it were the installer's that lives on another disk. `dv02hyp002p02` keeps its
guests on the installer's `local-lvm`. The image factory needs a per-node storage override because
the pools differ.

**Two new nodes made the choice due now.** `dv02hyp003p01` and `dv02hyp004p01` (OptiPlex 7060
Micro) each have a 1 TB NVMe and a 1 TB SATA SSD, and are installed unattended from inventory, so
their layout has to be declared before the first install: the installer's sizes are fixed at
install time.

## Options considered

**A. OS only on the OS disk, guests on the data disk.** Simple and the same everywhere, but it
leaves most of the fastest disk idle and puts every guest on the slower one. Rejected.

**B. Give the installer's `local-lvm` the whole OS disk.** Most guest space on the fast disk, but a
thin pool can never shrink, so nothing on that disk could later be given to anything else.
Rejected.

**C. Guests on both disks, with part of the OS disk held back unallocated.** `local-lvm` gets a
fixed share of the NVMe, the SATA disk becomes a second thin pool, and the rest of the NVMe stays
free for a storage service. **Chosen.**

**D. Mirror the two disks (ZFS or mdadm RAID 1).** Survives a disk loss, at half the capacity, on
two disks of different speeds, and with ZFS's memory cost on 32 GB nodes. Guests are rebuilt from
code and their data restored from backup, which a disk loss already allows. Rejected.

## Decision

- **OS disk (the NVMe), laid out by the installer from inventory:** ext4 on LVM, root 100 GiB
  (`local`), swap 8 GiB, thin pool `local-lvm` 500 GiB requested, `minfree` 16 GiB.
- **The rest of the OS disk, about 345 GiB, stays unallocated and is reserved for a storage
  service** for tenants and perhaps the substrate. It is on the fastest disk on purpose. It is not
  spare space for `local-lvm`.
- **Data disk (the SATA SSD), whole disk:** volume group `vg_data`, thin pool `data` (920 GiB on
  1 TB), storage `data-lvm`.
- **Guests on either pool, thin only.** No thick volumes.
- **No redundancy.** A lost disk costs its guests, rebuilt from code, and their data, restored from
  backup.
- **An OS reinstall keeps `vg_data`, not guest definitions.** `/etc/pve` is not restored; every
  guest is rebuilt from code, and volumes no guest claims are reported and removed on request.

## Consequences

- **Every value is in inventory and applied by code:** `proxmox_install_disk_serial` and
  `proxmox_install_lvm` by the unattended installer, `proxmox_node_storage` by `deevnet.builder`'s
  bootstrap and site plays. A reinstall from `make hypervisor-install` re-attaches `data-lvm`.
- **Pool and storage names are the same on every node built to the standard,** so new nodes need
  no image-factory storage override.
- **`dv02hyp001p01` and `dv02hyp002p02` do not follow it yet.** Converging them means moving
  guests, and is planned separately.
- **The storage service is only a reservation.** What it is (block, file, object) and who may use
  it is a later idea; until then the space stays empty.
- **A disk failure costs a rebuild.** That is accepted for single-node hypervisors and revisited if
  a guest's data cannot be restored from backup.
