---
title: "Secret Store"
weight: 8
---

# Secret Store

Fills the [secret store](/docs/architecture/substrate/control-plane/#services-and-where-they-sit)
role: the substrate's runtime credentials, the sealing of tenant secrets, the two tenant CAs, and each
tenant's runtime secrets. It is **OpenBao**, on the identity VM `dv02idn001v01`
([ADR-0016](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/),
[ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/)).
How its keys are made, imported, rotated and opened is
[OpenBao's Keys](/docs/runbook/substrate/building-recovery/openbao-keys/).

---

## What runs where

| | |
|---|---|
| **Service** | OpenBao, container `openbao`, on `0.0.0.0:8200` with TLS; not behind the service proxy |
| **Names** | `dv02idn001v01.<site>` and `bao.<site>`, both on its listener certificate from the Substrate CA |
| **Storage** | Integrated storage (Raft), one node, under `/srv/openbao` on the VM's OS disk |
| **Audit** | A file audit device, `/srv/openbao/logs/audit.log`, rotated at 50 MB, ten kept |
| **Shares the VM with** | [Tenant DNS](/docs/platforms/management-plane/tenant-dns/) ([ADR-0013](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/)) |
| **Provisioned by** | `deevnet.mgmt`, role `openbao`; host group `openbao` |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**OpenBao refuses a request it cannot write to its audit log.** The role stops when less than 1 GB is
free under the log, rather than let OpenBao stop answering.

## Seal

**OpenBao starts sealed, and opens only for a work session.** It is sealed by three Shamir shares, any
two of which unseal it; one share is in the inventory's vault and an operator types a second
([CHG-0053](/docs/changes/2026/0053-openbao-shamir-seal/)). While it is sealed, the Deevnet API answers
503 and provisions nothing; deployed tenants, their devices and the rest of the site run on.

## What it holds

**Every key OpenBao uses is imported from the vault, never generated inside it.** A rebuilt OpenBao
imports the same keys, so what the old one signed still verifies and what it sealed still opens.

| Mount or path | Holds | Used by |
|---|---|---|
| `deevnet-api` (KV) | The Deevnet API's credentials for its backends | The API, read only |
| `transit`, key `tenant-secrets-v2` | The key that seals tenant secrets in the API's database | The API, to encrypt and decrypt |
| `pki-tenant-device` | The site's Tenant Device CA, which issues tenant devices' client certificates | The API |
| `pki-tenant-service` | The site's Tenant Service CA, which signs tenant services' server certificates through one CEL role | The API, through that role only |
| `tenants/<tenant>` (a namespace each) | The tenant's runtime secrets, read by its workloads | The API writes; the tenant's workloads read |
| Response wrapping | Single-use enrollment tokens | The API |

**The Tenant Service CA signs only what its CEL role allows.** A certificate names one tenant, only
`<service>.<tenant>.[<site>.]deevnet.net` names, no IP or other names, a year's lifetime, server use
only, and never a reserved label: the same list as the
[Deevnet API's](/docs/platforms/deevnet-software/deevnet-api/), kept in the role as its own copy
(`openbao_tenant_reserved_labels`). The [Certificates](/docs/standards/certificates/) standard sets
those rules.

**The API writes a tenant's secrets and can never read one.** Its policy has create and update on
`tenants/<tenant>/secrets/data/*` and no read; it sees only metadata.

## Who logs in

| AppRole | Policy | From |
|---|---|---|
| `deevnet-api` | Read its backend credentials, use the Transit key, sign through the CEL role, manage tenant namespaces | `dv02prv001v01` only; tokens last an hour, its secret ID a year |
| `ansible` | Write every mount, policy, AppRole and imported key: root-equivalent | The Builder, the standby builder, and the VM itself through Podman's bridge; tokens last 30 minutes |
| Each tenant's readers | Read that tenant's secrets | The tenant fabric's exit node, through which every workload's traffic leaves |

The addresses are `openbao_*_cidrs` in `group_vars/openbao`, taken from what OpenBao's audit log saw
for each caller.

## How it is rebuilt

**A lost OpenBao is rebuilt from the vault, never restored.** Its storage is not backed up
([Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/#what-is-not-backed-up));
the rebuild imports the same CAs and Transit key, makes new once-only credentials, and the API is
redeployed with them ([OpenBao Drills](/docs/runbook/substrate/recovery/substrate-secrets-drills/)).
Tenants' runtime secrets are lost with the storage; each tenant's next apply writes them again.
