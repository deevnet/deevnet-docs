---
title: "Dell OptiPlex 7060 Micro"
aliases:
  - /docs/hardware/compute/dell-optiplex-7060-mff/
weight: 3
bookCollapseSection: true
---

# Dell OptiPlex 7060 Micro

The tenant hypervisor, and the two test-bench hypervisors built hands-free
([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)). A near-twin of the
[OptiPlex 7050 Micro](../dell-optiplex-7050-mff/), one generation newer, with the same single Intel
NIC and the same 32GB. What differs:

| | 7050 Micro (management) | **7060 Micro (tenant)** |
|---|---|---|
| **CPU** | i7-6700T, 4-core/8-thread | **i5-8600T, 6-core/6-thread** (2.3-3.7GHz, 35W TDP) |
| **Memory** | 32GB DDR4 | **32GB DDR4 (2x 16GB)** |
| **OS disk** | 512GB M.2 SATA SSD | **512GB SATA SSD (SK hynix SC311)** |
| **Data disk** | 2TB SATA SSD | **2TB SATA SSD (Crucial BX500)** |
| **NIC name** | `enp0s31f6` | **`eno2`** (Intel I219-LM) |
| **Wi-Fi** | none | **Intel CNVi. Present, not used** |

**`dv02hyp003p01` and `dv02hyp004p01` are a second configuration** of the same model, with their
disks laid out by the [Hypervisor Storage standard](/docs/standards/hypervisor-storage/):

| | `dv02hyp002p02` | `dv02hyp003p01`, `dv02hyp004p01` |
|---|---|---|
| **CPU** | i5-8600T, 6-core/6-thread | i5-8500T, 6-core/6-thread (2.1-3.5GHz, 35W TDP) |
| **Memory** | 32GB DDR4 (2x 16GB) | 32GB DDR4 (2x 16GB) |
| **OS disk** | 512GB SATA SSD (SK hynix SC311) | 1TB NVMe SSD (KIOXIA XG6 on `dv02hyp003p01`, SK hynix on `dv02hyp004p01`) |
| **Data disk** | 2TB SATA SSD (Crucial BX500) | 1TB SATA SSD (Inland) |

## Selection Rationale

The same reasons as the [7050 Micro](../dell-optiplex-7050-mff/#selection-rationale): a
repurposed enterprise desktop, 32GB for many VMs, compact, low-power, and Intel VT-x/VT-d.

## In Service

| Host | Role |
|---|---|
| `dv02hyp002p02` | [Tenant Hypervisor](/docs/platforms/tenant-compute/tenant-hypervisors/) |
| `dv02hyp003p01` | No workloads yet; becomes the management hypervisor ([CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/)) |
| `dv02hyp004p01` | No workloads yet; becomes the tenant hypervisor, in place of `dv02hyp002p02` |

## Physical

| NIC | Connects to |
|---|---|
| `eno2` on `dv02hyp002p02` | Switch `gi1/0/13`, trunk, native VLAN 99, VLANs 50 and 51 tagged (the tenant fabric) |
| `eno2` on `dv02hyp003p01`, `dv02hyp004p01` | Switch `gi1/0/6` and `gi1/0/7`, VLAN 99 untagged |

- **Single NIC:** as on the 7050.
- **Wake-on-LAN:** works from power-off with the firmware settings below, as on `dv02hyp003p01`
  and `dv02hyp004p01`, where `make hypervisor-install` depends on it. After a forced power-off
  (holding the button), the first magic packet can take a minute or two to work. On
  `dv02hyp002p02`, a replacement unit, it is not yet working until its firmware is set the same
  way; it is powered on by its button.
- **Wireless:** the wireless NIC is recorded in inventory for identity only, and kept down.
- **Console:** as on the 7050; see
  [Hypervisor console recovery](/docs/runbook/substrate/recovery/console-recovery/hypervisor/).

## Firmware

**A node of this model needs these BIOS settings to install hands-free,** set once at its console.
`dv02hyp003p01` and `dv02hyp004p01` have them
([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)):

| Setting | Value | Why |
|---|---|---|
| UEFI Network Stack | Enabled w/PXE | UEFI PXE boot from the Builder |
| Secure Boot | Disabled | The Builder's GRUB is built locally and unsigned |
| Wake on LAN | LAN Only | A wake follows the normal boot order, so it never forces PXE by itself |
| Deep Sleep Control (Power Management) | Disabled | Enabled, it cuts the NIC's power in S4 and S5: the switch port shows the link down and a magic packet does nothing |
| Boot Sequence | UEFI PXE IPv4 (the onboard NIC) first | The node's PXE entry on the Builder decides between installing and booting the disk. The Proxmox installer puts its own entry first; the bootstrap puts the NIC back first |
| AC Recovery | Last Power State | A running node comes back after a power cut; one left off stays off |
| Virtualization Technology, VT for Direct I/O | Enabled | Proxmox needs virtualization; VT-d keeps device passthrough possible |
| Trusted Execution | Disabled | Not used by Proxmox |

**GRUB's `exit` hangs this firmware.** A network GRUB that runs `exit` to hand back to the
firmware, expecting it to boot its next entry, stops instead. The Builder's PXE entry for a node
that is not being installed therefore chainloads the disk's own bootloader
(`/EFI/proxmox/shimx64.efi`) ([CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/)).

**A bootloader upgrade puts the disk's entry back in front of network boot.** Proxmox's shim and
GRUB packages rewrite the `proxmox` UEFI entry; `deevnet.builder`'s baseline puts the network
entry first again on its next run (`--tags boot-order`).

**GRUB needs a cold start to load the installer:** after repeated warm restarts it can fail with
"couldn't allocate initrd", and powering off clears it. The installer runs from RAM, so the 32GB
is ample; it needs about 7GB.

The BIOS version is in the Software Catalog, for
[`dv02hyp002p02`](/docs/platforms/software-catalog/#tenant-hypervisor-dv02hyp002p02) and for
[`dv02hyp003p01` and `dv02hyp004p01`](/docs/platforms/software-catalog/#test-bench-hypervisors-dv02hyp003p01-dv02hyp004p01).

## Evaluation

| | |
|---|---|
| **Role** | Tenant hypervisor |
| **Current** | {{< status-badge "planned" "Not yet evaluated" >}} In service from before the [Evaluation](/docs/policies/lifecycle-management/evaluation/) policy |

### Revisions

None yet.
