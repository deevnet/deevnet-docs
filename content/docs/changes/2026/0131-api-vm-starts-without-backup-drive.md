---
title: "CHG-0131: The API's VM Starts Without the Backup Drive"
weight: -131
---

# CHG-0131: The API's VM Starts Without the Backup Drive

| | |
|---|---|
| **Date** | 2026-12-26 |
| **Change type** | Configuration |
| **Classification** | Disruptive: the API is down for about a minute while its VM is stopped and started |
| **Status** | In progress |
| **Window** | 2026-12-26, from 10:22 EST, about five minutes |
| **Site** | mobile |
| **Systems** | `dv02prv001v01` (the Deevnet API and the backup job), `dv02hyp003p01` |
| **Automation** | `deevnet.mgmt`: `playbooks/vm-usb.yml` (`proxmox_vm` role); inventory `ansible-inventory-deevnet.mobile` |
| **Risk** | Low. Most likely to go wrong: the drive does not reach the VM, and a backup is missed |
| **Related changes** | [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) (the drive), [CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/) (the VM's move to `dv02hyp003p01`) |
| **Related incidents** | [INC-0009](/docs/incidents/2026/0009-api-vm-not-started/) |
| **Related runbooks** | [Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/) |

---

## Summary

**The Deevnet API's VM no longer needs the backup drive in order to start.** The drive was attached
through a Proxmox resource mapping, which Proxmox checks when the VM starts: without the drive, the
start fails. It is now named by vendor and product ID, which is not checked. The VM starts with or
without the drive, and takes it when it appears.

## Goal

- `qm config 201` on `dv02hyp003p01` shows `usb0: host=13fe:6300,usb3=1`, and no mapping is left.
- With the drive absent, the VM starts and the API's `/healthz` answers 200.
- When the drive appears, it is in the VM without a restart.

## Scope

**In scope:** how the drive is attached, in the `proxmox_vm` role, the inventory and on the live VM.

**Out of scope:** the backup job, which already fails with a clear message when the drive is absent.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The drive does not reach the VM | `dv02prv001v01` | A backup taken first; the drive looked for in the VM after |
| The VM does not start | `dv02hyp003p01` | An absent device tried on a throwaway VM first |

## Procedure

### Step 1: The setting

**Run:** `ansible-playbook playbooks/vm-usb.yml --limit dv02prv001v01`

**Verify:** `qm pending 201` shows the new value waiting; a second run changes nothing.

**Undo:** set `usb0` back to the mapping, after creating it again.

### Step 2: A cold start with the drive absent

Take a backup, shut the VM down, switch the drive's USB port off on the hypervisor, and start the VM.
Then switch the port on again.

**Verify:** the API answers with the drive absent, and the drive appears in the VM once the port is on.

### Step 3: Remove the mapping

**Run:** `pvesh delete /cluster/mapping/usb/deevnet-backup`, once no VM names it.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the setting, by the role
- [x] Step 2: started with the drive absent, and the drive taken when it appeared
- [x] Step 3: the mapping removed
- [ ] Merged: deevnet.mgmt #182, then inventory #218

## Outcome

| When | Steps | What happened |
|---|---|---|
| 2026-12-26 | Before | A throwaway VM with a USB ID that does not exist started normally, and was destroyed |
| 2026-12-26 | Step 1 | One task changed, waiting for a cold start; a second run changed nothing. Run from the pull request's branch with a small inventory of its own, which holds no secrets |
| 2026-12-26 | Step 2 | Backup `20261226T152320Z` written. With the port off, the hypervisor saw no drive, the VM started, and `/healthz` answered 200. With the port on, the drive was in the VM within ten seconds |
| 2026-12-26 | Step 3 | No VM named the mapping; removed |

### Departures from the plan

- None.
