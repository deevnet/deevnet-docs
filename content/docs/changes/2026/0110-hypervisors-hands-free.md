---
title: "CHG-0110: Two Hypervisors Built Hands-Free over PXE"
weight: -110
---

# CHG-0110: Two Hypervisors Built Hands-Free over PXE

| | |
|---|---|
| **Date** | 2026-12-05 |
| **Change type** | Deployment |
| **Classification** | Structural |
| **Status** | **Complete.** 2026-12-05: `dv02hyp003p01` and `dv02hyp004p01` installed with no one at the console, tokens issued by automation, both in service; `dv02hyp003p01` reinstalled a second time to prove what survives |
| **Window** | One day, operator at the Builder, at the nodes only for firmware settings. Nothing in service was interrupted: the two nodes are new |
| **Site** | mobile |
| **Systems** | `dv02hyp003p01` (`pve3`), `dv02hyp004p01` (`pve4`): new hypervisors; switch ports `gi1/0/6` and `gi1/0/7`; the Builder `dv00bld001p01` (PXE, the watchers); `dv02hyp001p01` and `dv02hyp002p02` (root's password only) |
| **Automation** | `deevnet-image-factory`: `make proxmox-pve-node NODE=` ([#52](https://github.com/deevnet/deevnet-image-factory/pull/52), [#53](https://github.com/deevnet/deevnet-image-factory/pull/53), [#54](https://github.com/deevnet/deevnet-image-factory/pull/54)). `deevnet.builder`: `make hypervisor-install`, `hypervisor-bootstrap`, `hypervisor-access`, `hypervisor-orphans` ([#72](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/72)–[#78](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/78)). Inventory: the nodes, their switch ports, storage, access and vaults ([#149](https://github.com/deevnet/ansible-inventory-deevnet/pull/149), [#152](https://github.com/deevnet/ansible-inventory-deevnet/pull/152)–[#160](https://github.com/deevnet/ansible-inventory-deevnet/pull/160)) |
| **Risk** | Low for the site: new machines on unused switch ports. The install erases a node's OS disk, so it needs the node named twice and boots the installer only while armed. Root's new password on the two nodes in service was checked by logging in |
| **Related changes** | [CHG-0037](/docs/changes/2026/0037-builds-off-openbao/) (build tokens from the vault) |
| **Related incidents** | None |
| **Related runbooks** | [Build a Hypervisor](/docs/runbook/substrate/building-recovery/build-hypervisor/) |

---

## Summary

**A hypervisor rebuild had three manual steps:** installing Proxmox from a USB stick, typing two
bootstrap scripts at the console, and issuing its API token by hand. Two new Dell OptiPlex 7060
Micro machines were built without any of them, from code on the Builder. They stay in mobile as a
test bench in the `hypervisors` group, running no workloads, and will be reinstalled as home-site
hosts when that site is built.

## Goal

- `make hypervisor-install NODE=<node>` takes a powered-off node to one automation can reach,
  with no one at the console
- The installer comes from inventory and holds no secret
- The node cannot reinstall itself on a later boot
- The node's API token is issued by automation into its vault
- A reinstall keeps the data disk, and leaves nothing behind unreported
- Both nodes are built to the [Hypervisor Storage standard](/docs/standards/hypervisor-storage/)
  ([ADR-0055](/docs/architecture/decisions/substrate/0055-hypervisor-storage-layout/))

## Scope

**In scope:** the two new nodes, their switch ports and firmware; the installer, install and
bootstrap automation; token issuance; the orphan report; root's password from the vault on all four
hypervisors.

**Out of scope:** bringing `dv02hyp001p01` and `dv02hyp002p02` to the storage standard or the
hands-free install; workloads on the new nodes; Secure Boot for the PXE path.

## How the install works

**The Builder boots the node into an installer made for it, then takes the installer away.**

1. **The factory renders the node's answer file from inventory:** its name, its static address on
   the wired NIC (found by MAC), the OS disk (found by serial), the disk layout from the standard
   and `a_autoprov`'s key for root. Root's password is locked, and the node powers off when the
   install is done.
2. **The play arms the node's per-MAC GRUB entry,** wakes the node with Wake-on-LAN, and waits in
   nginx's log for one full transfer of the installer.
3. **It disarms the entry at once,** in an `always` block, so the entry boots the local disk again.
   The firmware boots the network first, so the GRUB entry is the only switch that decides between
   installing and booting.
4. **It wakes the node again when the installer has powered it off,** waits for SSH as root, and
   runs the bootstrap: repositories, `a_autoprov`, Wake-on-LAN, boot order, root's password, the
   data disk's storage entries.

**PXE needed a different initrd than Proxmox documents.** Since PVE 9, the installer's initrd no
longer contains the ISO; it is meant to be given as a second initrd named `proxmox.iso`, which GRUB
does with `newc:`. Fedora's UEFI GRUB, the Builder's, has no `newc:`. The factory now builds
`initrd-iso.img`: the initrd padded to 512 bytes, followed by a cpio archive holding the ISO. It was
tested in QEMU on the Builder before the next attempt on the node.

## What happened

| Time (EST) | Event |
|---|---|
| Morning | Firmware set on both nodes at their consoles (below). Switch ports declared and applied, `gi1/0/6` and `gi1/0/7` only |
| | First PXE attempts on `dv02hyp003p01`: GRUB lacked `echo` and `newc:`; then the installer could not find the ISO (the initrd was not padded); then "couldn't allocate initrd" after repeated warm restarts. Each fixed before the next attempt (factory #53, builder #74) |
| ~13:35 | `dv02hyp003p01` installed hands-free and bootstrapped |
| Afternoon | `dv02hyp004p01` installed from the merged code with no change, first try. Data disks given `vg_data`/`data-lvm`. Tokens issued into the vault. Root's password set from the vault on all four hypervisors |
| ~14:35 | Both nodes in service: site play clean and idempotent, site certificates, the health watcher reporting all well |
| ~14:45 | `dv02hyp003p01` reinstalled to prove what survives (below) |
| 15:16 | Its new host keys installed; the health watcher clears |

## Firmware

**Both nodes needed the same firmware settings,** made at their consoles before the first install.
They belong to the model, and the
[hardware page](/docs/platforms/hardware/compute/dell-optiplex-7060-mff/#firmware) lists them.

| Setting | From | To | Why |
|---|---|---|---|
| UEFI Network Stack | Enabled | Enabled w/PXE | UEFI PXE from the Builder |
| Secure Boot | Enabled | Disabled | The Builder's GRUB is built locally and unsigned |
| Wake on LAN | Disabled | LAN Only | `make hypervisor-install` wakes the node; LAN Only follows the normal boot order |
| Boot Sequence | Vendor default | UEFI PXE IPv4 first | The armed GRUB entry decides; the bootstrap keeps the order after the installer adds its own entry |
| Deep Sleep Control | Enabled in S4 and S5 | Disabled | With it on, the NIC loses power when the node is off and a magic packet does nothing |
| AC Recovery | Not noted | Last Power State | A node that was running comes back after a power cut |
| Virtualization, VT-d | Enabled | Enabled (checked) | Required by Proxmox; VT-d keeps passthrough possible |
| Trusted Execution | Disabled | Disabled (checked) | Not used by Proxmox |

`dv02hyp004p01`'s previous values were not recorded; it was set to the same values.

## Proven after the change

**Both nodes:** `pveversion` answers; `vmbr0` on the wired NIC with the node's address; the wireless
NIC down; LVM as the standard sets it (root 100 GiB, swap 8 GiB, `local-lvm` about 490 GiB, about
345 GiB reserved, `data-lvm` 920 GiB); network first in the boot order; Wake-on-LAN set; root
locked until the vault's hash was applied, then a SHA-512 hash; the API token answering HTTP 200;
the site play reporting `changed=0` on a second run; the health watcher's checks `ok`.

**The reinstall test on `dv02hyp003p01`:**
1. A test VM, 9999, with a 1 GiB disk on `data-lvm` and a marker written into it.
2. `make hypervisor-install NODE=dv02hyp003p01 CONFIRM=dv02hyp003p01 POWEROFF=1`.
3. After it: `data-lvm` re-added by the bootstrap; the disk still there with its marker intact; the
   VM's definition gone, as the standard intends.
4. `make hypervisor-orphans` listed the volume. Its first version had found nothing, because a
   fresh PVE 9.2 omits a field it relied on; fixed in builder #78. `REMOVE=1 CONFIRM=` freed it.
5. The API token was gone with `/etc/pve` and was issued again; the new host keys were recorded.
   The health watcher raised "host key verification failed" for the node until they were
   installed, then cleared.

## Follow-ups

- **`dv02hyp001p01` and `dv02hyp002p02` to the standard and the hands-free install:** on the
  [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/) roadmap.
- **Secure Boot** for the PXE path (a signed shim and GRUB), so it can be turned back on.
