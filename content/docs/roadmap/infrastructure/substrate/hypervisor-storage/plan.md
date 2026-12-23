---
title: "Hypervisor Storage: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/hypervisor-storage/
  - /projects/hypervisor-storage/
weight: 5
tasks_completed: 10
tasks_in_progress: 0
tasks_planned: 4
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
- Moving this site's guests onto hypervisors built to that standard, and retiring the older pair from it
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

**Approach.** This site converges by moving its guests, once, onto the two nodes already built
to the standard: the management guests from `dv02hyp001p01` to `dv02hyp003p01`, and the tenant
guests from `dv02hyp002p02` to `dv02hyp004p01`. The new nodes stay as this site's hypervisors.
`dv02hyp001p01` and `dv02hyp002p02` then leave the site, for the home site, where they are rebuilt
to the standard as `dv01` hosts ([Home Site](/docs/roadmap/site-work/home-site/plan/)).

- **Each guest moves as a plain rebuild from code:** same name, MAC, IP and certificate
  ([naming standard](/docs/standards/naming/) §3.5). Only its node and storage change in
  inventory. Its data is restored from backup, and the old VM is removed once the guest's checks
  pass. Each move is a short outage per service: the old and new copy share a MAC and an IP, so
  they never run together.
- **Guest disks go where they fit.** A guest's OS disk goes on `local-lvm`, on the NVMe; a large
  data disk goes on `data-lvm`, on the SATA disk.
- **The NVMe's reserved space stays unallocated,** for a storage service for tenants: a fast tier
  on the NVMe and a larger one on the SATA disk, shaped later as its own proposal.

**Why this way round (owner, 2026-12-22).** The old pair have 2 TB data disks; the new pair have a
1 TB NVMe OS disk and a 1 TB SATA data disk. This site's guests use about 200 GB in all, while the
home site will hold media. The old pair's larger data disks suit home; the new pair's faster disks
suit this site; and every guest moves once instead of twice.

- ✅ Build `dv02hyp003p01` and `dv02hyp004p01` to the standard from their first install: NVMe OS
  disk with `local-lvm` and the reserved space, SATA data disk as `vg_data`/`data-lvm`
  ([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)) {{< added "2026-12-05" >}}
- ⏳ Retire `dv02hyp001p01` from this site once its guests have moved: out of inventory, Wake-on-LAN,
  DHCP and DNS, its switch port and its tokens, after `make hypervisor-orphans` finds nothing on it;
  it goes to the home site {{< added "2026-09-14" >}}
- ⏳ Retire `dv02hyp002p02` from this site the same way once the tenants have moved, and drop the
  image factory's per-node storage override {{< added "2026-09-14" >}}
- ⏳ Fit a 1 TB NVMe OS disk in `dv02hyp001p01` and `dv02hyp002p02` when each is rebuilt at the home
  site, and keep each old disk, still working, as a spare in the
  [Hardware Register](/docs/platforms/hardware/register/)
  ([R-19](/docs/policies/risk-management/risk-register/)) {{< added "2026-12-06" >}}
- ✅ Research before any move: both nodes' disks against the standard, and whether new disks
  are needed; how tenants are placed on `dv02hyp002p02` and what its network needs on
  `dv02hyp004p01`; what becomes of VM 104; what each guest restores from, and the gaps (tenant
  buckets on the object store, observability data) {{< added "2026-12-21" >}}

Done 2026-12-21. Findings, and the owner's decisions on them:

- **Disks.** Both nodes have a 512 GB SATA OS disk and a 2 TB SATA SSD data disk; the standard
  node has a 1 TB NVMe OS disk and a 1 TB SATA data disk. VM 104 is gone. `dv02hyp001p01` still
  holds ten snapshots taken before CHG-0094, which leave with it. On 2026-12-22 the owner chose,
  from these disks, which pair stays (see the approach above).
- **Order.** The management guests move first, and the tenants only once the management plane is
  proven on `dv02hyp003p01`: the tenant move needs the API, OpenBao and DNS up and stable.
- **Management guests.** Each changes only its node and storage in inventory. The stand-in needs
  its switch port to carry the guests' segments (25, 35), a VLAN-aware `vmbr0`, a Fedora template,
  and the backup drive's USB mapping; the drive moves with `dv02prv001v01`. The move of
  `dv02idn001v01` is the first real OpenBao rebuild from the vault.
- **Tenants move together.** The API places every tenant on one node (`deevnet_tenant_fabric.node`),
  so the node, the API's Proxmox address and token, the firewall rule to the tenant hypervisor
  and `tenant_hypervisors` switch in one step. The stand-in needs the tenant VLANs (50, 51) on its
  port, the transit and underlay interfaces, the egress agent, the API's Proxmox roles and token,
  a tenant template and its own fabric directory in `deevnet-tenant-fabric`. It takes over the
  exit node's addresses (`10.20.50.22`, `10.20.51.22`), so the router's route and the API's secret-reader binding stay as they are.
- **Workloads come back by replace.** `make reconcile --all` rebuilds the tenant networks;
  each workload is rebuilt with `terraform apply -replace`, one at a time, and keeps its VMID, MAC
  and address. A plain apply does not rebuild a missing VM.
- **Tenant data.** Nothing in the substrate backs up what is inside a tenant VM. `eds-services`'
  data is kept: dumped before its VM stops and restored after. `cdeever` starts empty and `tdemo`
  is rebuilt from its repository.
- ✅ Prepare the new nodes: switch ports and bridges (`proxmox_node_network`) matching the nodes
  they replace, a Fedora template on each (the image factory's per-node targets generalised), and
  no hypervisor address hard-coded in checks. `dv02hyp003p01` done 2026-12-22 ([CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/));
  `dv02hyp004p01` done 2026-12-23 in step 1 of
  [CHG-0129](/docs/changes/2026/0129-tenant-guests-to-hyp004/) {{< added "2026-12-21" >}}
- ✅ Move the management guests to `dv02hyp003p01`, in build order, one change record
  ([CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/), complete 2026-12-22; the
  standby Builder taken out of it)
  {{< added "2026-12-21" >}}
- ⏳ Rebuild the standby Builder (`dv02bld001v01`) on `dv02hyp003p01` in a change of its own, and
  make it active again; inactive since it was taken out of CHG-0128 {{< added "2026-12-22" >}}
- ✅ Move the tenant guests to `dv02hyp004p01`, one change record
  ([CHG-0129](/docs/changes/2026/0129-tenant-guests-to-hyp004/), steps done 2026-12-23; `cdeever`
  and `tdemo` removed rather than moved) {{< added "2026-12-21" >}}
- ✅ Point tenant placement at `dv02hyp004p01` for good: the API's tenant storage and the image
  factory's tenant template node (the API through the `tenant_hypervisors` group, the factory by
  its default node; CHG-0129)
  {{< added "2026-12-22" >}}

## Guest configuration survives a rebuild ✅

- ✅ Guest definitions live in `/etc/pve` on the OS disk, so a reinstall loses them even when their
  disks survive on the data disk. Back them up, or rely on rebuilding every guest from code, and
  say which in the recovery runbook. {{< added "2026-09-14" >}}

Done 2026-12-05: every guest is rebuilt from code, and `/etc/pve` is not restored. A reinstall of
`dv02hyp003p01` kept a test VM's disk on `data-lvm` intact and dropped its definition;
`make hypervisor-orphans` in `deevnet.builder` reported the leftover volume and removed it on
request. The [Build a Hypervisor](/docs/runbook/substrate/building-recovery/build-hypervisor/)
runbook says so in its first step.
