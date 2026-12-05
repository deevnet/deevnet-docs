---
title: "Hypervisor Storage"
weight: 8
---

# Hypervisor Storage

**A Proxmox hypervisor has an OS disk, its fastest, and a data disk, and guests may live on
either; part of the OS disk is held back, unallocated, for a storage service.** Every value
below is declared in the node's inventory and applied by code: the OS disk by the unattended
installer, the data disk by `deevnet.builder`'s `proxmox_node_storage` role. The decision and its
reasons are [ADR-0055](/docs/architecture/decisions/substrate/0055-hypervisor-storage-layout/).

## Applies to

**This standard applies to every hypervisor built from code, today `dv02hyp003p01` and
`dv02hyp004p01`.** `dv02hyp001p01` and `dv02hyp002p02` predate it (see [Older nodes](#older-nodes));
bringing them to it is on the [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/)
roadmap.

## The OS disk

**The OS disk is the node's fastest disk, chosen by its udev serial, and laid out by the Proxmox
installer from inventory.** The installer never picks a disk for itself
(`proxmox_install_disk_serial`), and its sizes come from `proxmox_install_lvm`. The installer
builds ext4 on LVM, volume group `pve`:

| Piece | Size | Holds |
|---|---|---|
| root (`local`) | 100 GiB | The OS, and storage `local`: installer ISOs and snippets |
| swap | 8 GiB | |
| thin pool `data` (`local-lvm`) | 500 GiB requested (the installer makes it a little smaller) | Guest disks |
| unallocated | the rest (about 345 GiB on a 1 TB disk, 16 GiB of it the installer's `minfree`) | **Reserved for a storage service** |

**The unallocated space is reserved, not spare.** It is kept for a future storage service, for
tenants and perhaps the substrate, on the node's fastest disk. It must not be used to grow
`local-lvm`: a thin pool can grow but never shrink, so space given to it cannot be taken back.

## The data disk

**The data disk is used whole, with no partition table: volume group `vg_data`, thin pool `data`,
storage `data-lvm`, for guest disks.** It is named by its stable `/dev/disk/by-id/` path, never
`/dev/sdX`. The pool is sized to leave about 3–4% of the volume group free, for the pool's
metadata and snapshot headroom (920 GiB on a 1 TB disk).

**Creating the volume group is a deliberate act on a blank disk.** The role refuses a disk that
carries any signature, never wipes one, and creates a volume group only when asked
(`make hypervisor-bootstrap LIMIT=<node> ALLOW_CREATE=1`).

## Guests

**A guest disk may go on `local-lvm` or `data-lvm`, always thin-provisioned.** There are no thick
volumes and no `lvm` (non-thin) storage entries. Choose `local-lvm` for speed and `data-lvm` for
size.

## Names

**Storage IDs and pool names are the same on every node, so the image factory and Terraform need
no per-node storage overrides.**

| Name | What |
|---|---|
| `local` | The installer's directory storage on root |
| `local-lvm` | The installer's thin pool on the OS disk |
| `vg_data` / `data` | The data disk's volume group and thin pool |
| `data-lvm` | The data disk's PVE storage entry |

## What a lost disk costs

**There is no redundancy: a lost disk costs its guests, which are rebuilt from code, and their
data, which is restored from backup.** This is an accepted risk for single-node hypervisors. A
mirror would halve capacity across two disks of different speeds.

## Reinstalling the OS disk

**A reinstall keeps the data disk, but not the guest definitions.** LVM finds `vg_data` as it is,
and the bootstrap play puts back its storage entry, which lived on the OS disk. Guest
configuration lives in `/etc/pve` on the OS disk and is **not** restored: every guest is rebuilt
from code. A volume left on `vg_data` by a guest that is not rebuilt is an orphan; reporting
orphans, and removing them on request, is on the
[Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/) roadmap.

## Older nodes

**`dv02hyp001p01` and `dv02hyp002p02` differ from this standard.** `dv02hyp001p01`'s data disk
has one partition, volume group `vgbigdata`, thin pool `bigthin` (`local-lvm-big-thin`) and a thick
`lvm` storage (`local-lvm-big`) beside it; its OS disk has no reserve. `dv02hyp002p02` keeps its
guests on `local-lvm`. Their layouts are recorded in inventory as they are.
