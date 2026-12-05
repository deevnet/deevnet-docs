---
title: "CHG-0111: Test-Bench Hypervisors Brought to Proxmox VE 9.3.1"
weight: -111
---

# CHG-0111: Test-Bench Hypervisors Brought to Proxmox VE 9.3.1

| | |
|---|---|
| **Date** | 2026-12-05 |
| **Change type** | Upgrade |
| **Classification** | Routine |
| **Status** | **Complete.** 2026-12-05: both nodes on Proxmox VE 9.3.1 and kernel 7.0.14-32, nothing waiting on either; the reboot fault it found fixed and proven on both ([deevnet.builder#79](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/79)) |
| **Window** | About 45 minutes from the Builder, 15:30–16:12 EST. The nodes run no workloads. `dv02hyp003p01` needed the operator at its console once (below) |
| **Site** | mobile |
| **Systems** | `dv02hyp003p01`, `dv02hyp004p01`; the Builder `dv00bld001p01` (its PXE GRUB image and per-node entries) |
| **Automation** | None for the updates: `apt` on each node, by hand, as in [CHG-0095](/docs/changes/2026/0095-hypervisors-proxmox-9-3/). The fix: `deevnet.builder` `bootstrap` role (`site.yml --tags pxe`) and `proxmox_node_base` (`--tags boot-order`). Checked by the update and health watchers |
| **Risk** | Low: no guests. A new kernel, so each node rebooted |
| **Related changes** | [CHG-0095](/docs/changes/2026/0095-hypervisors-proxmox-9-3/) (the other two hypervisors to 9.3.1), [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/) (these nodes' hands-free build) |
| **Related incidents** | None |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/), [Build a Hypervisor](/docs/runbook/substrate/building-recovery/build-hypervisor/) |

---

## Summary

**`dv02hyp003p01` and `dv02hyp004p01` were installed from the 9.2 ISO and ran Proxmox VE 9.2.2,**
behind the other two hypervisors' 9.3.1. Each had 233 upgrades and 11 new packages waiting,
among them pve-manager 9.3.1, QEMU 11.1, the SDN packages and kernel 7.0.14-32. This change
installs them.

**The first reboot found a fault in CHG-0110's boot design,** fixed in the same window: the
Builder's PXE entry for a node that is not being installed could not hand the boot back to the
disk on this hardware.

## Goal

- Both nodes run Proxmox VE 9.3.1 on the new kernel, with nothing waiting
- Each boots through its PXE entry to the disk unattended, and its boot order is network first

## Steps

1. **Download** on both nodes at once, capped at 3 MB/s each (6 MB/s across the core router, under
   its 10 MB/s limit): `apt-get -o Acquire::http::Dl-Limit=3000 -y dist-upgrade --download-only`.
   693 MB each, 3 min 45 s.
2. **Install,** one node at a time, as a transient unit so a dropped SSH session cannot interrupt
   `dpkg`: `systemd-run --unit=deevnet-upgrade` running `apt-get dist-upgrade` with
   `--force-confdef --force-confold`. Upgrading systemd drops the session's bus connection, so
   wait on the `apt-get` and `dpkg` processes, not on the unit's state.
3. **Check:** `dpkg --audit` empty, nothing upgradable, no `.dpkg-dist` or `.dpkg-new` file, no
   failed unit, and the boot order: network first.
4. **Reboot** and check the running kernel.

## What happened

| Time (EST) | Event |
|---|---|
| 15:30 | Download on both, 3 min 45 s each |
| ~15:34 | `dv02hyp003p01` installed: 233 upgraded, 11 new, exit 0, `dpkg --audit` empty, nothing upgradable. **The boot order had changed:** the upgrade's new shim and GRUB put the disk's `proxmox` entry first. Put back by hand with `efibootmgr -o`, because the role that enforces it ran only at first contact and the vault was encrypted |
| 15:35 | Reboot. The node netbooted, fetched its per-MAC entry, **"Boot from local disk", and hung there.** It answered ping from the firmware's network stack; every TCP port timed out |
| ~15:50 | The operator booted it from the console with F12 → `proxmox`. Up on 9.3.1 and kernel 7.0.14-32, healthy |
| 16:06 | [deevnet.builder#79](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/79) applied on the Builder: GRUB image rebuilt, both nodes' entries chainload the disk |
| 16:08 | `dv02hyp003p01` warm reboot through PXE and the new entry: back in 65 s, the operator watching the console |
| 16:10 | `dv02hyp004p01` installed, as clean as the first; the same boot-order change, put back by hand |
| 16:11 | `dv02hyp004p01` reboot through PXE and the new entry: back in 65 s on 9.3.1 and kernel 7.0.14-32 |
| 16:12 | Update watcher: nothing waiting on either node. Health watcher: all well |

## The reboot fault

**GRUB's `exit` hangs the OptiPlex 7060's firmware.** CHG-0110 left each node's per-MAC GRUB entry
disarmed as "Boot from local disk", which runs `exit`: GRUB returns to the firmware, which should
boot its next entry, the disk. This firmware stops instead.

**Nothing had run that path before.** Every earlier boot of these nodes followed an install, and
the installer puts its own `proxmox` entry first, so the firmware booted the disk without asking
the Builder. This upgrade's reboot was the first through the network entry since the bootstrap
put it first. `dv02hyp004p01` would have hung the same way.

**The fix (deevnet.builder#79):**
- The Builder's network GRUB image gains `chain`, `search` and `search_fs_file`, and is rebuilt
  whenever its module list changes.
- The disarmed entry finds the disk's own bootloader, `/EFI/proxmox/shimx64.efi` (the file the
  installer's UEFI entry boots), and chainloads it; `exit` is only the last resort.
- The boot-order task moves into `proxmox_node_base`, so every site run puts network boot first
  again after a bootloader upgrade.

It was proven in QEMU with OVMF on the Builder first, then on both nodes.

## Proven after the change

- Both nodes: `pveversion` 9.3.1, running kernel 7.0.14-32-pve; `data-lvm`, `local` and
  `local-lvm` active; no failed unit; boot order network first, and the last boot through it
  (`BootCurrent` is the NIC's entry).
- The update watcher's fresh scan: 0 waiting on either. The health watcher: all well, both nodes'
  "answers" and "VM hardware report" `ok`.

## Runbook

The [Patching](/docs/runbook/substrate/lifecycle/patching/) runbook now says: on a node that boots
the network first, run `site.yml --limit <node> --tags boot-order` after an upgrade that touches
the bootloader, before rebooting it.
