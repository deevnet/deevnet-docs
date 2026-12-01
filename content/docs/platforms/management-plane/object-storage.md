---
title: "Object Storage"
weight: 10
---

# Object Storage

Fills the [state store and tenant buckets](/docs/architecture/tenant/shared-services/#1-where-they-run)
role: the Terraform state store offered to tenants, and S3 buckets of their own. It is **pgsty/silo**,
a maintained fork of MinIO, run twice on the object storage VM `dv02obj001v01`
([ADR-0026](/docs/architecture/decisions/platform-services/0026-object-storage/), built by
[CHG-0068](/docs/changes/2026/0068-object-store-vm/) and
[CHG-0069](/docs/changes/2026/0069-tenant-buckets/)). The state store is offered, not mandated: a
tenant may keep its state elsewhere
([ADR-0007](/docs/architecture/decisions/tenant-model/0007-terraform-state-custody/)).

---

## What runs where

| | State store | Bucket store |
|---|---|---|
| **Container** | `minio` | `silo-buckets` |
| **Reached at** | `https://tfstate.<site>`, and port 9000 | `https://s3.<site>` |
| **Listens on** | `127.0.0.1:9000`, console `9001` | `127.0.0.1:9100`, console `9101` |
| **Data** | `/srv/state/minio`, on a 5 GB disk of its own | `/srv/buckets`, on the 100 GB data disk |
| **Holds** | The `tf-state` bucket: one prefix per tenant, `tenants/<name>/`, and the fabric's | Tenants' own buckets |

| | |
|---|---|
| **In front of both** | The host's [service proxy](/docs/platforms/management-plane/substrate-service-vms/#the-service-proxy), which holds the certificate; silo itself serves plain HTTP on loopback, and its console is reachable from the VM alone |
| **Image** | Built from silo's tagged source by `deevnet-container-image-factory`; it keeps MinIO's environment, data format and `mc` client |
| **Provisioned by** | `deevnet.mgmt`, role `minio`, twice: host groups `tenant_state` and `tenant_buckets` |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**State and buckets are two stores on two disks because silo's bucket quota is not hard.** A tenant
can overrun a bucket's quota by one large object, plus whatever it writes in the minute before silo
counts the bucket. That can fill only the bucket store's disk, never the state store's
(ADR-0026 §1).

## Credentials

**Each caller holds a credential for its own job; only the role and the backup job hold root's.**

| Credential | On | May |
|---|---|---|
| Root (`vault_minio_root_*`) | Both | Everything. Used by the role, and on the state store by the [backup](/docs/platforms/management-plane/backup/) job, which must write when it restores. Never given to a tenant or the API |
| `deevnet-api` | State store | Create and delete users and policies, and list and delete object versions under `tenants/`, to purge a deleted tenant's state. It cannot read or write any state |
| `deevnet-api` | Bucket store | Create, configure and delete buckets, and empty one it is removing. It never reads or writes a tenant's objects |
| A tenant's state user | State store | Its own `tenants/<name>/` prefix only |
| A tenant's bucket keys | Bucket store | Its own buckets only, read-write or read-only as declared |

**The API's admin credential can grant any user anything, so it is a separate, rotatable credential
rather than a confinement.** It is `vault_minio_deevnet_api_secret`, the same secret on both stores.

## Behaviour to know

**The state bucket is versioned, so every apply keeps the previous state.** A tenant's delete removes
every version under its prefix, its lock included. The [backup](/docs/platforms/management-plane/backup/)
copies only the current version of each object.

**Silo is checked against a contract, not trusted from its documentation.** ADR-0026 §1 lists nine
checks, among them a conditional write that returns 412 atomically, keys confined to a prefix or a
bucket, versioning and lifecycle rules. They are the regression test for any engine change.

## How it is rebuilt

**A rebuilt store gets its users and buckets back from a [reconcile](/docs/runbook/substrate/recovery/),
not its contents.** If the state disk was lost, the state files come back from the newest
[backup](/docs/runbook/substrate/recovery/backup-and-restore/); anything in tenants' own buckets is
lost.
