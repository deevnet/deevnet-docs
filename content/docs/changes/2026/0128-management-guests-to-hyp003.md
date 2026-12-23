---
title: "CHG-0128: Management Guests Moved to dv02hyp003p01"
weight: -128
---

# CHG-0128: Management Guests Moved to dv02hyp003p01

| | |
|---|---|
| **Date** | 2026-12-22 |
| **Change type** | Migration |
| **Classification** | Disruptive: each substrate service is down while its guest is rebuilt on the new node, one at a time |
| **Status** | Complete, 2026-12-22. Every service VM moved to `dv02hyp003p01`; step 8, the standby Builder, taken out of the change and made inactive |
| **Window** | 2026-12-22, operator at the Builder, one guest at a time; no tenant work through the API during the `dv02idn001v01` and `dv02prv001v01` moves |
| **Site** | mobile |
| **Systems** | `dv02hyp003p01` (the new management hypervisor), `dv02hyp001p01` (the node being emptied), `dv02acc001p01` (its port), and the guests `dv02idn001v01`, `dv02obj001v01`, `dv02prv001v01`, `dv02msg001v01`, `dv02col001v01`, `dv02obs001v01`, `dv02nms001v01`, `dv02bld001v01` |
| **Automation** | `deevnet.net`: `make switch`, `playbooks/proxmox-node-network.yml`; `deevnet.builder`: `site.yml --tags proxmox-access,isos --limit dv02hyp003p01`, `make hypervisor-orphans`; `deevnet-image-factory`: a Fedora template on the new node; `deevnet.mgmt`: `site.yml --limit <guest>`, `playbooks/openbao.yml`, `make backup-now`, `make backup-restore`, `make reconcile`, `make discover`; against `ansible-inventory-deevnet/mobile` |
| **Risk** | Medium. The `dv02idn001v01` move is the first real rebuild of OpenBao from the vault: its drill has never been run. Most likely to go wrong: a tenant secret that does not read back after it |
| **Related changes** | [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/) (the new node built to the standard), [CHG-0108](/docs/changes/2026/0108-restore-one-part/) (the one-part restore), [CHG-0036](/docs/changes/2026/0036-openbao-keys-from-the-vault/) (OpenBao's keys from the vault) |
| **Related incidents** | [INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/#recurrences): the core router hung during step 4 |
| **Related runbooks** | [Build a Management-Hypervisor VM](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/), [Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/), [OpenBao Drills](/docs/runbook/substrate/recovery/substrate-secrets-drills/), [Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/) |

---

## Summary

**Every substrate service VM moves for good from `dv02hyp001p01` to `dv02hyp003p01`, a node built to
the [Hypervisor Storage standard](/docs/standards/hypervisor-storage/), so that `dv02hyp001p01` can
leave this site for the home site.**
This is the first move of the [Hypervisor Storage plan](/docs/roadmap/infrastructure/substrate/hypervisor-storage/plan/)'s
converge approach. The tenant guests move to `dv02hyp004p01` in a later change.

Today `dv02hyp001p01` runs eight service VMs and the substrate Fedora template, all on
`local-lvm-big-thin`. `dv02hyp003p01` was built to the standard and has no guests: its port carries
only the management VLAN, and its `vmbr0` is not VLAN-aware.

**Each guest's disks go where they fit:** its OS disk on `local-lvm`, on the NVMe, and a large data
disk on `data-lvm`, on the SATA disk. The NVMe's reserved space stays unallocated.

**Each guest moves as a plain rebuild from code.** It keeps its name, MAC, IP and certificate
([naming standard](/docs/standards/naming/) §3.5). Only `mgmt_vm.hypervisor`, `mgmt_vm.node` and
its storage change in its host_vars. The old VM is stopped before the new one is built, because
both have the same MAC and IP. Its data comes back from the backup, from its own export, or from a
copy of its data directory. The old VM is removed once the new one's checks pass.

| Guest | Data | Comes back from |
|---|---|---|
| `dv02idn001v01` | OpenBao; PowerDNS (tenant zones and records) | OpenBao: rebuilt from the vault. PowerDNS: its SQLite file, copied from the old VM |
| `dv02obj001v01` | The state bucket; tenants' buckets | The state bucket: `make backup-restore ONLY=state`. Tenants' buckets: copied from the old VM's `/srv` |
| `dv02prv001v01` | The API's database | `make backup-restore ONLY=database` |
| `dv02msg001v01` | Broker accounts | The broker's data directory, copied from the old VM |
| `dv02col001v01` | Nothing of note | Code |
| `dv02obs001v01` | Logs, metrics, dashboards | Code and a reconcile. Stored logs and metrics are not kept |
| `dv02nms001v01` | The Omada controller | Its settings backup in the inventory |
| `dv02bld001v01` | None (the standby Builder) | Code |

**Copies go small and slow.** Each data copy is measured first. One of a few megabytes goes
through the Builder; anything large goes between the hypervisors on the management segment, never
in bulk through the core router.

## Goal

- `qm list` on `dv02hyp001p01` shows no guests but the substrate template; `dv02hyp003p01` runs all
  eight service VMs, with every OS disk on `local-lvm` and every data disk on `data-lvm`.
- Every guest's host_vars names `dv02hyp003p01` and those storages.
- The health watcher reports all well, and `make discover` reports no drift.
- Every tenant reads back with `secrets_stored` true, and both tenant CAs serve their baseline
  fingerprints.
- `make backup-now` runs from `dv02prv001v01` on its new node, to the backup drive.
- The Omada controller sees every device.
- `segment-check.sh` passes.

## Scope

**In scope:** preparing `dv02hyp003p01` (port, bridge, access, template, USB mapping); moving the
eight service VMs; the hypervisor addresses hard-coded in checks.

**Out of scope:** the tenant guests and `dv02hyp004p01` (a later change); retiring
`dv02hyp001p01` from this site (a later change); the substrate template and the snapshots on
`dv02hyp001p01`, which leave with it.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| A tenant secret does not read back after OpenBao's rebuild | `dv02idn001v01` | The OpenBao drill's baseline is taken first, and its checks run before anything else moves. Until the old VM is removed, it is the undo |
| The old and new VM run at once, with the same MAC and IP | Every guest | The old VM is stopped, and confirmed stopped, before `site.yml` runs |
| A bulk copy hangs the core router | Data copies | Measured first; large ones go between hypervisors on the management segment |
| The backup drive is not seen by the new node | `dv02prv001v01` | The USB mapping is made and checked on `dv02hyp003p01` before `dv02prv001v01` moves |
| The new node's port change cuts its management | `dv02acc001p01` gi1/0/6 | Only tagged VLANs are added; the management VLAN stays native |

## Prerequisites

- [ ] The inventory decrypted (`make unvault`), collections built
- [ ] The code PRs merged: host_vars for `dv02hyp003p01` (network, USB mapping role) and for each guest (node, storage); `dv02acc001p01` gi1/0/6 to `[25, 35, 99]`; the image factory's template target for any node; `segment-check.sh` reading hypervisor addresses from inventory
- [ ] The health watcher reports all well, and `make discover` no drift, before the start
- [ ] A fresh backup: `make backup-now`, and `make backup-verify`
- [ ] The Omada settings backup current: `make backup-wireless` in `deevnet.net`
- [ ] The OpenBao drill's baseline: both tenant CAs' fingerprints, and every tenant with `secrets_stored` true
- [ ] The unseal-share holders at hand for the OpenBao rebuild

## Procedure

**Each guest's move, from step 3 on, follows the same pattern:** export its data (where listed);
stop it on `dv02hyp001p01`, and confirm it is stopped; merge its host_vars change; run
`site.yml --limit <guest>`; restore its data; run its checks and the health watcher; remove the
old VM. The next guest starts only after the checks pass.

### Step 1: Prepare dv02hyp003p01

Not disruptive: no guest runs on it.

**Run:**

```bash
# deevnet.net: the port, then the bridge
make switch
ansible-playbook playbooks/proxmox-node-network.yml -e target=dv02hyp003p01 --tags interfaces
# deevnet.builder: access (USB mapping role) and the Fedora ISO
ansible-playbook playbooks/site.yml --tags proxmox-access,isos --limit dv02hyp003p01
# deevnet-image-factory: the substrate template on the new node
make proxmox-fedora-pve1 PVE1_HOST=dv02hyp003p01 PVE1_NODE=dv02hyp003p01 PVE1_STORAGE_POOL=local-lvm
```

Then make the `deevnet-backup` USB mapping on `dv02hyp003p01`, for the drive's `13fe:6300`.

**Verify:**

1. gi1/0/6 carries VLANs 25 and 35 tagged and 99 untagged; `dv02hyp003p01` still answers on 10.20.99.23.
2. `vmbr0` is VLAN-aware.
3. A `fedora-server-*` template is on `dv02hyp003p01`.
4. The `deevnet-backup` mapping exists.

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: The hard-coded hypervisor addresses

`segment-check.sh` reads the management hypervisor's address from inventory. Not disruptive.

**Verify:** `segment-check.sh` passes before any guest moves.

**Undo:** revert the PR.

### Step 3: dv02idn001v01 (OpenBao, PowerDNS)

Disruptive: name resolution for tenants and the substrate's secrets are down until it is back.
Tenant work through the API stops for this step.

**Run:** copy `/var/lib/powerdns/pdns.sqlite3` from the old VM, with PowerDNS stopped. Then stop the
old VM, and build the new one. Then follow [OpenBao Drills: The rebuild](/docs/runbook/substrate/recovery/substrate-secrets-drills/#the-rebuild)
steps 2 to 5 on the new VM: the new VM's empty storage stands in for the set-aside one, and the
old VM holds the storage the old shares open. Put the PowerDNS file back and restart it.

**Verify:** the drill's checks. Both tenant CAs serve the baseline fingerprints; every tenant reads
back with `secrets_stored` true; the image factory's credentials still resolve; and every tenant's
DNS zone answers with its records.

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: dv02obj001v01 (object store)

Disruptive: the state store is down until it is back.

**Run:** copy the tenants' buckets from the old VM's `/srv`, with MinIO stopped. Stop the old VM;
build the new one; `make backup-restore CONFIRM=dv02prv001v01 ONLY=state`; put the tenants'
buckets back; `make reconcile NAME=--all` for users and policies.

**Verify:** the state bucket lists every tenant's state; each tenant's bucket lists what it held.

**Undo:** [Undo a guest](#undo-a-guest)

### Step 5: dv02prv001v01 (the API, with the backup drive)

Disruptive: the API is down until it is back.

**Run:** stop the old VM; move the backup drive to `dv02hyp003p01`; build the new one;
`make backup-restore CONFIRM=dv02prv001v01 ONLY=database`.

**Verify:** the API's tenant count and each tenant's workloads match the backup; `make backup-now`
writes to the drive.

**Undo:** [Undo a guest](#undo-a-guest), with the drive moved back.

### Step 6: dv02msg001v01, dv02col001v01, dv02obs001v01

One at a time, in that order. Disruptive per service.

**Run:** copy the broker's data directory from the old `dv02msg001v01`, with the broker stopped,
before it is stopped. Then each guest as in the pattern, and `make reconcile NAME=--all` after
`dv02obs001v01` for its users and organizations.

**Verify:** each tenant's broker account connects; logs and metrics arrive on the new
`dv02obs001v01`.

**Undo:** [Undo a guest](#undo-a-guest)

### Step 7: dv02nms001v01 (Omada controller)

Disruptive for management of the wireless network; Wi-Fi keeps running.

**Run:** stop the old VM; build the new one; restore the settings backup as in
[Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/).

**Verify:** the controller sees the AP and the switch as connected; tenant PPSK keys are present.

**Undo:** [Undo a guest](#undo-a-guest)

### Step 8: dv02bld001v01 (standby Builder)

**Taken out of this change on 2026-12-22, by the owner.** Its rebuild needs downloads through the
core router (package updates and the artifact store), which hung under bulk traffic during step 4.
Until a change of its own rebuilds it on `dv02hyp003p01`, it is inactive (inventory #206): in no
group but `inactive`, so no play builds, patches, shuts down or discovers it.

Not disruptive: it is a standby.

**Run:** stop the old VM; build the new one.

**Verify:** the health watcher reports it well.

**Undo:** [Undo a guest](#undo-a-guest)

## Verification

Every point under [Goal](#goal), checked after step 8. Then `make hypervisor-orphans` in
`deevnet.builder` on `dv02hyp001p01` and `dv02hyp003p01` reports nothing left but the template.

## Undo

### Undo Step 1

Revert the port and bridge PRs and run `make switch` and `proxmox-node-network.yml` again; remove the
template and the mapping from `dv02hyp003p01`.

### Undo a guest

Until the old VM is removed: stop the new VM, revert its host_vars PR, and start the old VM on
`dv02hyp001p01`. Once the old VM is removed, the undo is to rebuild it there from code, as the
move did.

### Undo Step 3

As for any guest, with one addition: the old VM's OpenBao opens only with the old shares, so they
are kept until the new OpenBao's checks pass, then replaced by the new ones.

## To close

**This change closes when every item below is done.**

- [x] Step 1: dv02hyp003p01 prepared (port, bridge, access, template, USB mapping)
- [x] Step 2: segment-check.sh reads hypervisor addresses from inventory
- [x] Step 3: dv02idn001v01 on dv02hyp003p01, OpenBao rebuilt, every tenant's secrets read back
- [x] Step 4: dv02obj001v01 on dv02hyp003p01, state and tenants' buckets back
- [x] Step 5: dv02prv001v01 on dv02hyp003p01, database back, a backup written to the drive
- [x] Step 6: dv02msg001v01, dv02col001v01, dv02obs001v01 on dv02hyp003p01
- [x] Step 7: dv02nms001v01 on dv02hyp003p01, the controller sees every device
- [x] Step 8: taken out of this change; dv02bld001v01 inactive (inventory #206), rebuilt in a change of its own
- [x] Verification: health watcher all well, `make discover` no drift, `make hypervisor-orphans` clean
- [x] Hypervisor Storage plan: the management move marked done

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| 2026-12-22 15:05–15:19 UTC | 1 | Baseline: the health watcher all well. `make switch`: gi1/0/6 read back from the switch with 25 and 35 tagged and 99 untagged, the same as gi1/0/15; `dv02hyp003p01` answered throughout. The bridge play was refused (`403, /nodes/dv02hyp003p01, Sys.Modify`); after the grant below, `make hypervisor-access LIMIT=dv02hyp003p01` and the play again: `vmbr0` VLAN-aware (`vlan_filtering 1`, VLANs 2–4094), its address unchanged. The Fedora 44 ISO was already on the node from CHG-0110. Template `fedora-server-44-1.7` (VMID 100) built on `local-lvm` |
| 2026-12-22 | 2 | `segment-check.sh` takes `HYPERVISOR=` (`deevnet.net` #73), accepted by the owner without a laptop run |
| 2026-12-22 15:24–15:46 UTC | 3 | Prerequisites: `make backup-now` and `make backup-verify` (archive `20261222T152434Z`); `make discover`: 0 network drift, 0 pin drift. OpenBao was found sealed, as it is after any restart; the owner opened a work session and the baseline was taken: 4 tenants with `secrets_stored` true, both tenant CA fingerprints, 8 zones with their record counts. PowerDNS and OpenBao stopped on the old VM and their data copied to the Builder (108 KB and 9.7 MB); the old VM shut down and set not to start on boot. With the host_vars merged (inventory #192), the new VM built with the base plays only, the data put back, and `site.yml --limit dv02idn001v01` run: it stopped at "OpenBao is sealed", as expected; after `make bao-open` it ran clean. Tenants, CA fingerprints and zone record counts identical to the baseline; `pve2-env` resolves; tenant zones answer through the core router. Old VM 200 destroyed on `dv02hyp001p01`, with its pre-CHG-0094 snapshot; the data copy shredded |
| 2026-12-22 15:50–16:35 UTC | 4 | Baseline: 115 object files in the tenants' buckets and the state store (264 KB and 2.4 MB). MinIO stopped on the old VM, both directories copied, the old VM shut down and set not to start on boot. With the host_vars merged (inventory #194; OS disk on `local-lvm`, both data disks on `data-lvm`), the base build failed twice at *Assert exactly one disk carries serial deevnet-data*: fixed in the `data_disk` role (`deevnet.mgmt` #176), then the build ran clean and the data went back. The silo image was not staged on the Builder: recovered from the old VM's disk (below). The site play then hung the core router while pushing that image to the VM; the owner rebooted the router. The image and the nginx image were then carried to the VM on a disk instead, and the play ran clean with every push skipped. All 115 files back with the same sizes; MinIO, the bucket store and the service proxy active; `tfstate` answers; `make reconcile NAME=--all` reconciled all four tenants. Old VM 208 destroyed on `dv02hyp001p01`; the data copy shredded |
| 2026-12-22 16:40–16:58 UTC | 5 | Baseline: every API table's row count (4 tenants, 5 workloads). `make backup-now` and `make backup-verify` passed; the old VM shut down and set not to start on boot; the owner moved the backup drive to `dv02hyp003p01`. With the host_vars merged (inventory #196), the base build ran clean and attached the drive through the `deevnet-backup` mapping. The API, PostgreSQL, nginx and silo images were carried to the VM on a disk; the site play then ran clean with every push skipped. `make backup-restore CONFIRM=dv02prv001v01 ONLY=database` restored 4 tenants from the 16:47 archive; every table's row count matches the baseline. With the new host keys (inventory #197) installed, `make reconcile NAME=--all` reconciled all four tenants, and `make backup-now` wrote to the drive and `make backup-verify` passed. Old VM 201 destroyed on `dv02hyp001p01` |
| 2026-12-22 17:00–17:20 UTC | 6 | `dv02msg001v01`: the broker, its database and the log bridge stopped, the old VM shut down. Its root disk mapped read-only on `dv02hyp001p01`: `/srv` (1,602 files) and the VerneMQ and log bridge images, staged on neither Builder, copied to the Builder on the management segment and the images saved into the artifact store; the broker account writer the role pins (v0.5.1) likewise, into `binaries/`. With the host_vars merged (inventory #198), the base build ran clean; images, `/srv` and the writer carried to the VM on a disk; the site play ran clean with nothing pushed. `/srv` identical to the old disk; 16 broker accounts; 9 tenant clients reconnected on their own. Host keys (inventory #199) installed, the API's site play re-run to pin the new host key, `make reconcile NAME=--all` reconciled all four tenants with no writer errors. Old VM 205 destroyed |
| 2026-12-22 17:25–17:40 UTC | 6 | `dv02col001v01` (built empty, on management): old VM shut down, rebuilt with the host_vars merged (inventory #200), base and site plays clean, the update watcher's login back. Host keys inventory #201. Old VM 206 destroyed |
| 2026-12-22 17:45–19:25 UTC | 6 | `dv02obs001v01` (logs and metrics not kept): old VM shut down; with the host_vars merged (inventory #202; OS disk on `local-lvm`, `/srv` on `data-lvm`) the base build ran clean. Its ten images carried on a disk; the tenant downloads tree (8.4 GB), identical on the Builder, carried the same way with its times kept, and a dry run of the role's rsync sent no file. The site play then ran clean with nothing pushed. Old VM 207 destroyed. Host keys (inventory #203) installed, the API's site play re-run to pin the new log host key, `make reconcile NAME=--all` reconciled all four tenants: their Grafana organisations, users and data sources written, vmauth's 20 users loaded. Both ingest names answer through the proxy (401 without credentials). No tenant had sent logs or metrics in the first half hour; first arrivals still to be seen |
| 2026-12-22 19:35–20:05 UTC | 7 | Baseline: `make wireless` (read only): the AP connected, no drift, both PPSK networks present. The controller stopped and its data directory (1,825 files) copied to the Builder on the management segment; the old VM shut down. With the host_vars merged (inventory #204), the base build ran clean, the data went back, and the site play ran clean. The controller came up as the same one: 6.3.0.112, configured, the same `omadacId`. `make wireless` again: the same report as before, the AP connected without adopting it again. Host keys inventory #205. Old VM 204 and the Builder's copy removed |
| 2026-12-22 20:10 UTC | 8 | Taken out of this change by the owner: `dv02bld001v01` made inactive (inventory #206), to be rebuilt on `dv02hyp003p01` in a change of its own |
| 2026-12-22 20:15–20:45 UTC | Verify | VM 202 destroyed on `dv02hyp001p01`, with its snapshot, at the owner's word. With inventory #205 and #206 merged: host keys installed; the owner ran `make dns` and `make dhcp`; the OpenBao play on `dv02idn001v01` wrote Ansible's AppRole without the standby Builder's address; the watchers redeployed, now asking `dv02hyp003p01` and `dv02hyp004p01` too. The health watcher: all well, 19 checks. `make discover`: 15 systems, all answered, 0 pin drift, 0 network drift; Podman 5.8.11 on the seven rebuilt VMs (the catalog updated) and Proxmox SDN on `dv02hyp002p02` (below) the only mismatches. `make hypervisor-orphans`: nothing on `dv02hyp001p01` or `dv02hyp003p01`. `dv02hyp001p01` holds only the substrate template; `dv02hyp003p01` runs the seven service VMs and its template. The Goal's "all eight" is seven, the standby Builder being out of the change |

### Departures from the plan

- **The automation token could not change the node's network.** It holds `DeevnetAutomation`,
  which has no `Sys.Modify`; `dv02hyp001p01`'s bridge was made VLAN-aware before the token was
  narrowed. `dv02hyp003p01` now grants `DeevnetNodeNetwork` (`Sys.Audit`, `Sys.Modify`) on
  `/nodes/dv02hyp003p01` only, as `dv02hyp002p02` grants `DeevnetFabricNode` (inventory #191).
- **The USB mapping is made in step 5, not step 1.** The `proxmox_vm` role creates the
  `deevnet-backup` mapping when it builds `dv02prv001v01` with the drive attached; step 1 only
  gave the token the role for it.
- **`segment-check.sh` does not read inventory.** It is a hand-written copy meant to run on a laptop
  with nothing installed, so it takes the hypervisor's address as `HYPERVISOR=` instead, with
  `dv02hyp001p01` as the default.
- **OpenBao's storage was copied, not rebuilt from the vault** (owner, 2026-12-22). The copy keeps
  every secret, AppRole and unseal share, so no shares were reissued; the rebuild drill stays
  untried. The new VM opened the copied storage as initialized and sealed, and the existing
  shares opened it.
- **PowerDNS's database is at `/srv/pdns/data`** on the VM; `/var/lib/powerdns` is the path inside
  its container.
- **The rebuilt VM has new SSH host keys.** The health watcher raised `Host key verification
  failed` for it until `make host-keys` (inventory #193) and `make host-keys-install`: each later
  guest gets the same refresh as part of its move.
- **The core router hung during step 4.** The `podman_service` role pushes a container image
  from the Builder to the guest, from management to Platform, through the core router. The silo
  image (252 MB) hung it, about 16:05 UTC, until the owner rebooted it; the OpenBao and PowerDNS
  images had crossed in step 3 without trouble. Clients' time service recovered on its own
  within minutes. From then on each guest's images are carried instead: the Builder copies the
  tarball to `dv02hyp003p01` on the management segment, writes it to a temporary `data-lvm`
  volume, attaches that to the guest, and loads it there with `podman load`; the volume is then
  removed. The role finds the image loaded and pushes nothing.
- **The data disk was not found by serial.** Current udev names a QEMU disk in `/dev/disk/by-id`
  by its device identifier (`drive-scsi1`), not by the serial PVE sets, so the `data_disk` role's
  by-id lookup found nothing. The existing `dv02obs001v01` shows the same naming: any rebuild with
  a data disk would have failed. The role now reads the serial with `lsblk` (`deevnet.mgmt` #176).
- **The silo image was not staged.** The Builder had been rebuilt since it was built, and the image
  is built from source, not pulled. Rather than build it from source through the core router
  mid-change, the old VM's root disk was mapped read-only on `dv02hyp001p01`, its container store
  copied to the Builder on the management segment, and the same image (factory commit `8df5e29`)
  saved into the artifact store as `make stage` would.
- **The backup host needs the silo image, and nothing loads it.** The `backup` role runs the
  state store's client from `backup_state_image` and only checks it is loaded; the old VM's had
  been loaded by hand. It was carried to the new VM with the others.
- **Images and files went to each guest on a disk, never over the network,** after the core
  router hung in step 4. Some were staged nowhere: the VerneMQ and log bridge images, and the
  broker account writer, were recovered from the old VM's disk.
- **The API pins the broker's and the log store's ssh host keys** when its own play runs, so after
  `dv02msg001v01` and `dv02obs001v01` were rebuilt the API's site play was run again before
  reconciling. Not in the plan.
- **The Omada controller's data directory was copied, not its settings backup restored** (step 7):
  the same version on the same address, so the controller kept its identity and the AP stayed
  adopted, with no browser restore and no backup to seal.
- **Step 8 was taken out of the change** and the standby Builder made inactive (above). Until its
  own change moves or retires it, VMID 202 is still on `dv02hyp001p01`, which cannot leave the site
  before then.
- **The state bucket was copied, not restored from the backup,** with the tenants' buckets: the
  copy keeps the store's users and policies too. `make reconcile` still ran, as a check.
- **The template is on `local-lvm`**, with every guest's OS disk, after the owner's 2026-12-22
  placement decision (OS disks on the NVMe, data disks on `data-lvm`).

## Follow-ups

- [x] `dv02hyp004p01`'s stale "not cabled" note in its host_vars (inventory #190)
- [x] Redeploy the health and update watchers so they check `dv02hyp003p01` and `dv02hyp004p01`.
  Done 2026-12-22, during the verification above.
- [ ] The health watcher's "Deevnet API alive" passes while OpenBao is sealed, when the API
  answers 503 to tenant work: add a check that sees it
- [x] Software Catalog: Proxmox SDN on `dv02hyp002p02` is 1.6.16 since CHG-0127 (`make discover`
  2026-12-22).
  Done 2026-12-23.
- [ ] Schedule the OpenBao rebuild drill on its own: this change copied the storage instead
- [ ] `podman_service` pushes images through the core router, which hung under one: give images
  a path that does not cross it
- [ ] Have the `backup` role load `backup_state_image` itself, so a rebuilt backup host does not
  stop at its check
- [ ] Confirm the first tenant logs and metrics arrive on the new `dv02obs001v01`
- [ ] Build the VerneMQ and log bridge images from source, so the staged ones again come from
  `make stage`
- [ ] Move the broker account writer off v0.5.1 (`vernemq_writer_binary`) to the API's current
  release
- [ ] Rebuild the silo image from source in a quiet window, so the staged image again comes from
  `make stage`
