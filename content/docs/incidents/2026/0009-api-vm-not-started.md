---
title: "INC-0009: The API's VM Did Not Start Without Its Backup Drive"
weight: -9
---

# INC-0009: The API's VM Did Not Start Without Its Backup Drive

| | |
|---|---|
| **Date** | 2026-12-25 |
| **Site** | mobile |
| **Systems** | `dv02prv001v01` (the Deevnet API), `dv02hyp003p01` (its hypervisor), `dv02hyp004p01` (the exit node's `deevnet-egress-agent`) |
| **Severity** | Low in effect. The Deevnet API was down for a day after a power-on, and one daily backup was missed. Recovery was starting the VM |
| **Status** | Open · Mitigated |
| **Times** | EST (UTC−5) |

---

## Summary

**After a power-on, Proxmox refused to start the Deevnet API's VM because the backup drive passed
through to it was not there yet.** The drive appeared 49 seconds later. Proxmox tries each VM once at
boot, so the VM stayed off until it was started by hand the next morning.

The drive was attached through a Proxmox resource mapping, which Proxmox checks when a VM starts. A
drive that only the backup job needs had become something the API could not start without.

## Impact

- **Provisioning:** the API did not answer from the shutdown at 09:05 on 2026-12-25 until about 10:18 on 2026-12-26.
- **Tenants:** none found. The exit node's egress agent could not reach the API and left its routes as they were.
- **Backups:** none between 2026-12-24 13:00 and 2026-12-26 10:23.

## Detection

**The health watcher reported it from its first checks**: the API, its database and the VM not
answering, then the failed egress agent. The cause was found the next morning, from the hypervisor.

## Timeline

| Time | Event |
|---|---|
| 2026-12-25 09:05 | The site is shut down in order |
| 10:24:08 | `dv02hyp003p01` boots |
| 10:25:29 | The start of VM 201 fails: `USB Mapping invalid (hardware probably changed): usb device '13fe:6300' not found`. The other VMs start |
| 10:26:18 | The hypervisor sees the drive |
| 10:26:37 | The egress agent on `dv02hyp004p01` fails to reach the API, and again every five minutes |
| 2026-12-26 10:18 | The VM is started by hand; the API answers |
| 10:23 | A backup is written |
| about 10:24 | [CHG-0131](/docs/changes/2026/0131-api-vm-starts-without-backup-drive/): the VM started with the drive absent |

## Symptoms

- `dv02prv001v01` answered neither ping nor SSH, while its gateway and the VMs beside it answered.
- `qm list` showed VM 201 stopped, with `onboot: 1`.
- The start's failure was in the hypervisor's task log and journal.

## Investigation

The VM's neighbours answering pointed to the VM rather than the network. `qm list` showed it stopped,
the task log held the refused start, and the kernel log placed the drive's arrival after it. On the
two boots before, the kernel saw the drive as it started. Why it came two minutes later this time is
not established.

## Root cause

**Proxmox refuses to start a VM whose mapped USB device is absent.** `parse_usb_device` in
`PVE/QemuServer/USB.pm` calls `assert_valid` for a mapping, and does no such check for a device given
as `host=<vendor>:<product>`. The `proxmox_vm` role used a mapping, because an API token may not set
a raw device, and its comments said the VM would start without the drive.

## Recovery

`qm start 201`. Nothing on the VM was damaged.

## Contributing factors

- The behavior with the drive absent was written down and never tested.
- Proxmox does not try a failed start again.

## Corrective actions

| # | Action | Where | Status |
|---|--------|-------|--------|
| 1 | Attach the drive by vendor and product ID, so the VM starts without it | `proxmox_vm` role, deevnet.mgmt #182; inventory #218; [CHG-0131](/docs/changes/2026/0131-api-vm-starts-without-backup-drive/) | {{< action-status "In Progress" >}} live on the VM 2026-12-26, pull requests open |

## Preventive actions

| # | Action | Where | Status |
|---|--------|-------|--------|
| 2 | Prove the VM starts, and takes the drive later, with the drive really absent | [CHG-0131](/docs/changes/2026/0131-api-vm-starts-without-backup-drive/) Step 2 | {{< action-status "Done" >}} 2026-12-26 |

## Lessons learned

- A device one job needs must not decide whether the service beside it starts.
- A claim about what happens when hardware is missing is tested with the hardware missing.

## Related changes

- [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) attached the drive.
- [CHG-0131](/docs/changes/2026/0131-api-vm-starts-without-backup-drive/) fixes this.

## Related runbooks

- [Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/), corrected for the new setting and the drive's hypervisor.
