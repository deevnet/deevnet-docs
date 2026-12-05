---
title: "CHG-0112: Management and Tenant Hypervisors Patched (OpenSSL Security Fix, Point Updates)"
weight: -112
---

# CHG-0112: Management and Tenant Hypervisors Patched (OpenSSL Security Fix, Point Updates)

| | |
|---|---|
| **Date** | 2026-12-05 |
| **Change type** | Upgrade |
| **Classification** | Routine |
| **Status** | **Complete.** 2026-12-05: 17 upgrades and 1 new package on each node, nothing waiting on either, no guest restarted. The new kernel and the guests' OpenSSL take effect at each node's next reboot, which this change does not make |
| **Window** | About 25 minutes from the Builder, 16:30–16:55 EST, one hypervisor at a time, the management hypervisor first. No reboot and no guest restart |
| **Site** | mobile |
| **Systems** | `dv02hyp001p01` (8 substrate service VMs), `dv02hyp002p02` (5 tenant VMs) |
| **Automation** | None for the updates: `apt` on each node, by hand, as in [CHG-0095](/docs/changes/2026/0095-hypervisors-proxmox-9-3/). Checked by the update and health watchers |
| **Risk** | Low: point releases within Proxmox VE 9.3, no QEMU and no SDN or FRR package among them |
| **Related changes** | [CHG-0095](/docs/changes/2026/0095-hypervisors-proxmox-9-3/) (the same procedure), [CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/) (the test-bench hypervisors, the same day) |
| **Related incidents** | None |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**The update watcher reported 17 updates on each of the two hypervisors in service, 3 of them
security:** OpenSSL 3.5.10 from Debian's security suite (`openssl`, `libssl3t64`,
`openssl-provider-legacy`). The rest are Proxmox point releases: `pve-cluster` and its libraries
9.1.18, `libpve-access-control` 9.2.4, `pve-container` 6.1.29, the backup client 4.2.15,
`pve-firmware`, translations, and a kernel rebuild, 7.0.14-32 (running: 7.0.14-30).

**None of them is QEMU, so no guest restarts.** A guest's QEMU process keeps the OpenSSL it started
with until the guest is stopped and started, or the node reboots; QEMU uses OpenSSL only for TLS on
VNC and migration, which nothing here exposes.

## Steps

1. **Record** each node's VMs with their QEMU process IDs, logical volumes and storage; on
   `dv02hyp002p02` also the SDN zones and vnets, FRR's running configuration and the VRFs.
2. **Download** on both at once, capped at 3 MB/s each, with the Builder pinging `1.1.1.1` through
   the core router meanwhile: 418 MB each in 2 min 12 s; 1 of 68 pings lost, round trip at most
   27 ms.
3. **Install,** `dv02hyp001p01` first, as a transient unit (`systemd-run`, `apt-get dist-upgrade`
   with `--force-confdef --force-confold`), waiting on `apt-get` and `dpkg` themselves.
4. **Restart the daemons still mapping the old OpenSSL,** found through `/proc/*/maps`: `ssh`,
   `pve-firewall`, `proxmox-firewall`, `pve-notify-worker`, `systemd-journald`, `systemd-logind`,
   `systemd-udevd`, `zfs-zed`, and `systemctl daemon-reexec`. The package scripts had already
   restarted the Proxmox API and web daemons. **Not** Open vSwitch on `dv02hyp002p02`: restarting
   it cuts the tenants' network briefly, so it waits for the reboot with the guests.

## Proven after the change

| Check | `dv02hyp001p01` | `dv02hyp002p02` |
|---|---|---|
| `apt-get` | exit 0, 17 upgraded, 1 new | exit 0, 17 upgraded, 1 new |
| `dpkg --audit`, upgradable | empty, 0 | empty, 0 |
| Failed units | none | none |
| VMs | all 8 running, every QEMU process ID unchanged | all 5 running, every QEMU process ID unchanged |
| On the old OpenSSL afterwards | the 8 QEMU processes only | the 5 QEMU processes and Open vSwitch |
| SDN zones, vnets, FRR configuration, VRFs | — | identical to before; the 4 tenant VRFs up |
| Tenant egress | — | the egress agent's run succeeds; `vrf_tdemo` reaches `1.1.1.1` |

The update watcher's fresh scan: nothing waiting on any hypervisor. The health watcher: all well.

## Left for the next reboot

**Each node's next reboot loads kernel 7.0.14-32 and restarts the guests, and with them OpenSSL in
QEMU (and Open vSwitch on `dv02hyp002p02`).** Rebooting `dv02hyp001p01` stops every substrate
service VM, so it is a disruptive change of its own, with a record.
