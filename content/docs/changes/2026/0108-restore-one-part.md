---
title: "CHG-0108: The Backup Restores the Database or the State Alone"
weight: -108
---

# CHG-0108: The Backup Restores the Database or the State Alone

| | |
|---|---|
| **Date** | 2026-12-01 |
| **Change type** | Configuration |
| **Classification** | Routine |
| **Status** | **Complete.** 2026-12-01: the script installed, rehearsed into a scratch database and bucket, and merged ([deevnet.mgmt#155](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/155)) |
| **Window** | Under half an hour, operator at the Builder, ending 22:02 UTC. The API was stopped for one second (22:00:47–22:00:48), by the database rehearsal. The live registry and bucket were never written |
| **Site** | mobile |
| **Systems** | `dv02prv001v01` (the provisioning VM: the backup job, the API's database); `dv02obj001v01` (the state store, where the scratch bucket was made and removed) |
| **Automation** | `deevnet.mgmt`: role `backup` (`deevnet-backup-restore`), `playbooks/backup.yml`, `make backup-restore`; `playbooks/site.yml --tags backup --limit dv02prv001v01` |
| **Risk** | Low. The rehearsal restores into a scratch database and bucket named in a copy of the backup's configuration, never the live ones. A database rehearsal stops the API for as long as `pg_restore` takes. The most likely problem is a scratch name left behind; the last step removes them and checks |
| **Related changes** | [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/) (the backup and its restore), [CHG-0068](/docs/changes/2026/0068-object-store-vm/) (the state store moved to its own VM, which split the two halves) |
| **Related incidents** | None |

---

## Summary

**The restore needed the database and the bucket both empty, and since CHG-0068 losing one VM leaves
the other full.** The database is on the provisioning VM and the state bucket on the object storage
VM. A rebuilt provisioning VM met a bucket still holding every state file, and
`make backup-restore` stopped at *"the bucket tf-state already holds N objects"*; the runbook could only
say to restore the database by hand.

**`ONLY=database` and `ONLY=state` restore one half, and need only that half empty.** Without `ONLY=`
the restore is as before. A state-only restore leaves the API running.

## Goal

1. `make backup-restore CONFIRM=<host> ONLY=database` restores the registry from an archive, leaving
   the bucket as it is, and refuses a registry that holds tenants
2. `ONLY=state` restores the bucket, leaving the database and the API as they are
3. Neither touches the live registry or bucket in the rehearsal

## Procedure

### Step 1: The script installed

**Run:** `ansible-playbook playbooks/site.yml --limit dv02prv001v01 --tags backup`, from the branch,
after a check-mode run.

**Verify:** the check-mode run changes `/usr/local/sbin/deevnet-backup-restore` and nothing else.

### Step 2: A fresh backup, and the scratch targets

**Run:** `make backup-now`. On the VM, a copy of `/etc/deevnet/backup.conf` in `/run`, naming
`deevnet_api_rehearsal` and `tf-state-rehearsal`; the bucket made, empty, with the backup's own client.

**Verify:** the newest archive is minutes old; the scratch bucket holds nothing and no scratch database
exists.

### Step 3: The rehearsal

**Run:** `playbooks/backup.yml -e backup_action=restore -e backup_restore_confirm=dv02prv001v01
-e backup_restore_config=/run/deevnet-backup-rehearsal.conf`, with `backup_restore_only` set to
`database`, then `state`, then `database` again.

**Verify:**

1. `database`: every table's row count in the scratch database equals the live registry's, and the
   tenants table hashes the same
2. `state`: every object in the scratch bucket has the SHA-256 of the live one; the API's start time is
   unchanged
3. `database` again: refused, the registry named as holding tenants, nothing changed

### Step 4: The scratch targets removed

**Run:** remove the scratch bucket and database and the configuration copy.

**Verify:** none of the three is left.

## Undo

Revert the role commit and run step 1 again: the restore is the both-halves one it was.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the script installed
- [x] Step 2: a fresh backup and the scratch targets
- [x] Step 3: the three rehearsals
- [x] Step 4: the scratch targets removed
- [x] The role change merged ([deevnet.mgmt#155](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/155))

## Outcome

**Each half restores alone, and a restore into a registry that holds tenants is refused.** On
2026-12-01, from `deevnet-backup-dv02prv001v01-20261201T220005Z.tar.age`, taken minutes before:

| Rehearsal | Result |
|---|---|
| `ONLY=database` | 4 tenants. All 19 tables' row counts equal to the live registry's (381 audit entries, 40 tenant steps, 8 devices, among them); the tenants table's hash equal. The API stopped and started again in one second |
| `ONLY=state` | 3 state files, each SHA-256 equal to the live bucket's. The API was not restarted |
| `ONLY=database` again | Refused: *"the registry already holds 4 tenants"*. Nothing changed |

After the rehearsal the API answered `/readyz` with 503 because OpenBao was sealed, as it is outside
a work session ([ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/)).
No reconcile was needed: nothing live was restored.

### Departures from the plan

**The refusals were not run against the live registry and bucket.** A one-half restore pointed at the
live host, which should refuse, was blocked by the operator's tooling before it ran, as a restore
against live data. The refusal was shown on the scratch database instead; the bucket's check is the
one the script already had, unchanged, now run only when the state is restored.
