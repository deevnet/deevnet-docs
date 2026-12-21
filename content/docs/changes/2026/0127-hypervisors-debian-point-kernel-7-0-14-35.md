---
title: "CHG-0127: All Four Hypervisors Patched (Debian Point Updates, Kernel 7.0.14-35)"
weight: -127
---

# CHG-0127: All Four Hypervisors Patched (Debian Point Updates, Kernel 7.0.14-35)

| | |
|---|---|
| **Date** | 2026-12-21 |
| **Change type** | Upgrade |
| **Classification** | Disruptive: each node reboots, and the guests on `dv02hyp002p02` and `dv02hyp001p01` restart with it |
| **Status** | **In Progress.** Step 1 done 2026-12-21: both test-bench nodes on kernel 7.0.14-35, nothing waiting. Steps 2 and 3 wait for their windows |
| **Window** | Step 1: 2026-12-21, the test bench, no guests. Steps 2 and 3: one window each, chosen by the operator; step 3 stops every substrate service VM for the length of a reboot |
| **Site** | mobile |
| **Systems** | `dv02hyp003p01`, `dv02hyp004p01` (the test bench, no guests); `dv02hyp002p02` (5 tenant VMs); `dv02hyp001p01` (8 substrate service VMs) |
| **Automation** | None for the updates: `apt` on each node, by hand, as in [CHG-0112](/docs/changes/2026/0112-hypervisors-openssl-point-updates/). Checked by the update and health watchers |
| **Risk** | Low per package: point releases within Debian 13 and Proxmox VE 9.3. The kernel needs a reboot, which on the test bench also re-proves the warm reboot through the PXE chainload ([CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/)). Each node downloads 165 MB through the core router, which hangs under sustained bulk traffic ([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/)), so downloads are capped and run one node at a time |
| **Related changes** | [CHG-0112](/docs/changes/2026/0112-hypervisors-openssl-point-updates/) (the same procedure), [CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/) (the test bench's last upgrade and reboot) |
| **Related incidents** | [INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/) (why downloads are capped) |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**The update watcher reports 38 updates on each hypervisor in service, 25 of them from Debian's
point and security suites; the test-bench nodes, powered on again for this, wait on the same 38.**
Every node runs Proxmox VE 9.3.1 on kernel 7.0.14-32, so one package set serves all four: 38
upgrades and 1 new package, 165 MB each.

| Group | Packages | From → to |
|---|---|---|
| C library | `libc6`, `libc-bin`, `libc-l10n`, `locales` | 2.41-12+deb13u5 → +deb13u6 |
| D-Bus | `dbus` and its 6 companion packages | 1.16.2-2 → 1.16.6-0+deb13u1 |
| Shadow | `passwd`, `login.defs`, `uidmap`, `libsubid5` | 4.17.4 → 4.17.5 |
| Samba client libraries | `samba-common`, `samba-libs`, `smbclient`, `libsmbclient0`, `libwbclient0`, `libldb2`, `libtalloc2`, `libtdb1`, `libtevent0t64` | +deb13u1 → +deb13u3 |
| Other Debian | `libunbound8` 1.26.3, `libgstreamer-plugins-base1.0-0` | point releases |
| Kernel | `proxmox-kernel-7.0` → new `proxmox-kernel-7.0.14-35-pve-signed` | 7.0.14-32 → 7.0.14-35 |
| Proxmox VE | `qemu-server` 9.2.26, `pve-container` 6.1.30, `lxc-pve` 7.0.0-3, `libpve-common-perl`, `libpve-access-control`, `libpve-network-*`, `libpve-rs-perl`, `proxmox-widget-toolkit`, the backup client 4.2.16, `proxmox-enterprise-support-keyring` | point releases |

**The C library, D-Bus and the kernel take effect only at a reboot, so each node reboots after its
upgrade.** QEMU itself is not among them, but the guests restart with the reboot.

**The test bench goes first because it has no guests**: it shows the new kernel booting on the same
OptiPlex 7060 hardware as `dv02hyp002p02`, and the warm reboot through the PXE chainload, before any
node that carries work.

## Steps

**Each step runs on one node at a time and starts with a check that the core router answers
(`curl` to `https://10.20.99.1`) while the Builder pings `1.1.1.1` through it.**

1. **Test bench, `dv02hyp003p01` then `dv02hyp004p01`.** Refresh the package lists, download
   with `apt-get` capped at 10 MB/s (`Acquire::http::Dl-Limit=10000`), check the router, install
   (`apt-get dist-upgrade` with `--force-confdef --force-confold`, as a transient unit), then
   reboot and check the node comes back on kernel 7.0.14-35 through the PXE chainload.
2. **`dv02hyp002p02` (tenant VMs).** Record the VMs, SDN zones and vnets, FRR's running
   configuration and the VRFs; download, install and reboot as in step 1; check every VM is
   running, the SDN state matches the record, and tenant egress works.
3. **`dv02hyp001p01` (substrate service VMs).** Record the VMs; download, install and reboot as in
   step 1; check every VM is running and the health watcher shows all well.

**There is no way back to the old packages, and none is needed:** the old kernel stays installed
and can be picked at boot if the new one fails.

## To close

- [x] Step 1: `dv02hyp003p01` and `dv02hyp004p01` upgraded, nothing waiting, both on 7.0.14-35 after a warm reboot
- [ ] Step 2: `dv02hyp002p02` upgraded and rebooted, all 5 VMs running, SDN state unchanged, tenant egress works
- [ ] Step 3: `dv02hyp001p01` upgraded and rebooted, all 8 VMs running, health watcher all well
- [ ] The update watcher's fresh scan shows nothing waiting on any hypervisor

## Outcome

### Step 1: the test bench

**Both test-bench nodes took all 38 upgrades and the new kernel, and came back on 7.0.14-35 through
the PXE chainload.** Ran 2026-12-21 13:37–13:44 UTC, `dv02hyp003p01` first.

| Check | `dv02hyp003p01` | `dv02hyp004p01` |
|---|---|---|
| Download at the 10 MB/s cap | 165 MB in 18 s | 165 MB in 18 s |
| Install (`apt-get` in a transient unit) | success, 41 s, no errors or warnings | success, 38 s, no errors or warnings |
| `dpkg --audit`, upgradable, failed units | empty, 0, 0 | empty, 0, 0 |
| UEFI boot order before the reboot | the IPv4 NIC first | the IPv4 NIC first |
| Reboot to SSH | about 65 s, booted from the NIC | about 60 s, booted from the NIC |
| Running kernel, `pveversion` | 7.0.14-35, 9.3.1 | 7.0.14-35, 9.3.1 |
| Storage `local`, `local-lvm`, `data-lvm` | all active | all active |

**The core router held throughout:** it answered `curl` to `https://10.20.99.1` before and after
each download and each reboot, and the Builder's ping to `1.1.1.1` through it lost none of 151,
with a round trip of at most 27 ms.
