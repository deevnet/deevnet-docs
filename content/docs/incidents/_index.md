---
title: "🚨 Incident Records"
weight: 7
bookCollapseSection: true
aliases:
  - /docs/runbook/rca/
---

# Incident Records

One record per incident on Deevnet infrastructure: what broke, how it was found, why it
happened, how service came back, and what was done so it does not happen again. Records are
numbered `INC-NNNN` in the order they are opened, like [ADRs](/docs/architecture/decisions/),
and grouped by year.

[Change Management](/docs/policies/change-management/) states that *"manual changes without
validation are considered defects."* Most incidents are what happened when a change reached a
live site without the validation that would have caught it. Each record is written so the next
person meets the failure mode in a document rather than in the dark.

Like [Change Records](/docs/changes/), these are **retained** information: evidence, written
once, updated only as their actions close. How to write one, and the template, are **maintained**
in the runbook under [Incident Management](/docs/runbook/substrate/incident-management/).

---

## Records

| ID | Date | Incident | Site | Root cause | Status | Substatus |
|----|------|----------|------|-----------|--------|-----------|
| INC-0009 | 2026-12-25 | [The API's VM Did Not Start Without Its Backup Drive](2026/0009-api-vm-not-started/) | mobile | Proxmox refuses to start a VM whose mapped USB device is absent, and the backup drive appeared 49 seconds late | Closed | {{< inc-status "Completed" >}} 2026-12-26 |
| INC-0008 | 2026-12-06 | [The Home Access Switch Died, Taking the Home Network With It](2026/0008-home-access-switch-failure/) | home | The UniFi access switch failed; mechanism not established | Open | {{< inc-status "Mitigated" >}} |
| INC-0007 | 2026-11-22 | [The API Answered 503 for a Day After the Site Powered On](2026/0007-api-sealed-after-power-on/) | mobile | The API waits for a sealed OpenBao after every power-on, and gates the egress agent's route on it though that route needs no secret | Closed | {{< inc-status "Completed" >}} 2026-11-24 |
| INC-0006 | 2026-11-20 | [The API VM's Kernel Panicked Under Backup Load](2026/0006-api-vm-scsi-panic/) | mobile | The emulated LSI controller's guest driver panicked under backup and restore load on the shared data disk | Open | {{< inc-status "Mitigated" >}} |
| INC-0005 | 2026-10-07 | [Core Router Hard Hang During a Provisioning VM Rebuild](2026/0005-core-router-hang-during-rebuild/) | mobile | Not established: a second hard hang during a bulk image push across the router, recurring INC-0004 | Open | {{< inc-status "Mitigated" >}} |
| INC-0004 | 2026-09-21 | [Core Router Lost: a Hard Hang, Then Recurring re0 Watchdog Timeouts](2026/0004-core-router-lost/) | mobile | `re0` (Realtek) watchdog timeouts, recurring; the first event's hard hang is not yet explained | Open | {{< inc-status "Investigating" >}} |
| INC-0003 | 2026-09-17 | [OpenBao's Recovery Key and AppRole Destroyed by a Git Reset](2026/0003-openbao-credential-loss/) | mobile | Once-only secrets not locked in (pushed) before `git reset --hard` in a decrypted repository | Closed | {{< inc-status "Completed" >}} 2026-09-21 |
| INC-0002 | 2026-09-15 | [Controller VM Silent — Running but Off the Network](2026/0002-controller-vm-network-hang/) | mobile | Not established; restored by a guest reboot | Open | {{< inc-status "Mitigated" >}} |
| INC-0001 | 2026-09-07 | [Firewall Policy Deleted, Total Connectivity Loss](2026/0001-firewall-policy-deletion/) | mobile | Empty desired set treated as authoritative by an ungated reconcile | Closed | {{< inc-status "Completed" >}} 2026-09-19 |

Status and substatus are defined in [Incident Management](/docs/policies/incident-management/#status).
