---
title: "Backup"
weight: 11
---

# Backup

Fills no architecture role of its own: it is a recovery shortcut, not the recovery path. Tenants
rebuild from their own code without it
([ADR-0033](/docs/architecture/decisions/tenant-model/0033-code-is-the-state/),
[Shared Tenant Services](/docs/architecture/tenant/shared-services/#5-tenant-content-is-the-tenants-to-restore)).
What it saves is time, and a visit to every device. It is **a job of the site's own, encrypting with
age to a USB drive**, on the provisioning VM `dv02prv001v01`
([CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/)). Checking, preparing a drive and
restoring are [Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/).

---

## What runs where

| | |
|---|---|
| **Job** | `deevnet-backup`, a shell script under a systemd service and timer |
| **Also installed** | `deevnet-backup-verify` and `deevnet-backup-restore` |
| **Backs up** | The Deevnet API's database, dumped inside `deevnet-api-db`; the current objects of the `tf-state` bucket on the [state store](/docs/platforms/management-plane/object-storage/), read over S3 |
| **S3 client** | `mc`, in a one-shot container from the state store's own image, loaded on this VM for this alone |
| **Drive** | One USB drive on the management hypervisor, passed through to the VM, found by its label `deevnet-backup` |
| **Encryption** | age, to `backup_age_recipient` |
| **Provisioned by** | `deevnet.mgmt`, role `backup`; drives prepared by `playbooks/backup-drive.yml` |

## Encryption

**The VM can write backups and cannot read them.** Each archive is encrypted to an age public key
before it reaches the drive, so the drive's filesystem is plain and a lost drive is ciphertext. The
private key is `vault_backup_age_identity` in the inventory's vault; it is held in memory on the VM
only while `make backup-verify` or a restore runs, and the role never installs it.

## Schedule

**There is no backup hour, because the kit is off most of the time.** A timer asks ten minutes after
each boot and then hourly whether the newest good archive is more than 24 hours old, and takes one if
it is. The drive is mounted only while a run writes, so it can be pulled at any other time; the newest
30 archives are kept.

**The job refuses rather than write somewhere wrong.** It stops without writing when no drive or
more than one carries the label, when the drive lacks the marker file that preparing it writes, when
the database or the store does not answer, when the object count differs from the bucket's, and when
the registry holds no tenants, so an empty archive never becomes the newest.

**Nothing alerts on a failed backup.** `make backup-status` is the only place it shows.

## Behaviour to know

**The archive holds the store's current objects, not its versions.** A restore does not depend on the
store being the same software or version; the dated archives are the history.

**The restore restores the database, the bucket or both, and refuses whichever it restores if it is
not empty.** The two are on different VMs, so losing one leaves the other full and current, and
`ONLY=database` or `ONLY=state` restores just the half that was lost
([Backup and Restore → Restore](/docs/runbook/substrate/recovery/backup-and-restore/#restore),
[CHG-0108](/docs/changes/2026/0108-restore-one-part/)). A state-only restore leaves the API running.

**The job reads the state store with the store's root credential**, because a restore writes. It is
held in a root-only file on the VM.

**Nothing else is backed up**, OpenBao included: it is rebuilt from the vault
([Secret Store](/docs/platforms/management-plane/secret-store/)).
