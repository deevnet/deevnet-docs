---
title: "ADR-0054: Backup to an Attached Drive"
weight: -54
---

# ADR-0054: The Site Backs Up Two Things, Encrypted, to a USB Drive That Travels With the Kit

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The approach was built by [CHG-0039](/docs/changes/2026/0039-backup-to-an-attached-ssd/), started 2026-10-07; the owner gave its reasons on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | How the site backs up what it keeps: what, where to, and how. Not whether a backup is on the recovery path, which [ADR-0033](/docs/architecture/decisions/tenant-model/0033-code-is-the-state/) answers: it is a shortcut |
| **Related** | [ADR-0033](/docs/architecture/decisions/tenant-model/0033-code-is-the-state/), [ADR-0014](/docs/architecture/decisions/tenant-model/0014-tenant-state-durability/) (superseded), [Backup](/docs/platforms/management-plane/backup/), [Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/) |

---

## Context

**A rebuilt site recovers from code, but a backup spares every tenant a reapply and every device a
visit.** CHG-0039 built one; no record said why it takes this shape rather than another. This record
writes the reason down, after the fact.

## Options considered

The alternatives are named for the record. **None was evaluated at the time.**

| Option | For | Against |
|---|---|---|
| **A job that archives two things to an attached USB drive** | Small; offline; travels with the kit | One drive, on site: lost with the kit unless a second is rotated |
| Proxmox Backup Server, or VM snapshots | Whole VMs back | Saves mostly what code already rebuilds; another server to run |
| Off-site or cloud backup | Survives losing the kit | Needs a network target and an account; the site runs air-gapped |

## Decision

**A job on the provisioning VM writes the Deevnet API's database and the tenant state bucket, as one
encrypted archive, to a USB drive passed through from the management hypervisor.** The owner's
reasons:

- **Only two things matter.** Everything else on the site rebuilds from code; those two hold what
  tenants and devices would otherwise have to supply again.
- **It is offline and portable**: the drive works air-gapped and travels with the kit.
- **It is small and simple**: an archive of about 70 kB and a shell script, not a backup server.

Each archive is encrypted with age to a public key before it reaches the drive, so the VM that
writes backups cannot read them and a lost drive is ciphertext.

## Consequences

- **What is not in the archive is rebuilt, resupplied or lost**, OpenBao included, which is rebuilt
  from the vault ([Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/#what-is-not-backed-up)).
- **The drive is on site.** Losing the kit loses the backups with it, unless a second drive is kept
  apart.
- **Nothing alerts on a failed backup**; `make backup-status` is where it shows.
- **The restore assumes both halves are restored together.** Since the state store moved to its own
  VM, a database-only restore is needed and decided, and not yet built.
