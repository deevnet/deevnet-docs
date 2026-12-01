---
title: "Recovery"
weight: 7
bookCollapseSection: true
aliases:
  - /docs/runbook/recovery/
---

# Recovery

Getting service back when something has failed.

- [The Health Banner](health-watcher/) — what the Builder's login banner says when a host, a unit, the API or the Omada controller has stopped, and where to look
- [Console Recovery](console-recovery/) — getting back into a device when the network cannot reach it: core router, hypervisors, access switch and AP
- [Troubleshoot a Service VM](service-vm-troubleshooting/) — a substrate service VM that is off the network, a service that is down or looping, a name the service proxy refuses, and a full or missing disk
- [Omada Controller Recovery](omada-controller-recovery/) — restoring the network controller from a data snapshot, including falling back from a bad upgrade
- [Backup and Restore](backup-and-restore/) — what is backed up (the API's database and the state bucket, and nothing else), when, how to check it, and how to restore it into a rebuilt provisioning VM
- [Rebuild the Core Router](rebuild-core-router/) — a fresh OPNsense install, brought back from a saved configuration or from nothing
- [Rebuild a Hypervisor](rebuild-hypervisor/) — a fresh Proxmox install, and what each hypervisor runs back on top of it
- [Repave the Builder](/docs/runbook/substrate/building-recovery/repave-builder/) — reinstalling the hardware Builder from a temporary builder VM, while it is still there to help
- [Build the Builder](/docs/runbook/substrate/building-recovery/build-the-builder/) — making the Builder from a bare machine, when it is already gone

## What a failure takes with it

**When one component fails, this is what is rebuilt, what has to be redone after it, and who feels
it.** It describes the site as it works today; where something doesn't come back on its own, the
last column says so. The order of a full build is in
[Building Infrastructure](/docs/runbook/substrate/building-recovery/#greenfield-build-sequence).

| Failed | Rebuild | Then redo | Tenants feel | Doesn't come back on its own |
|---|---|---|---|---|
| **Builder** | [Build the Builder](/docs/runbook/substrate/building-recovery/build-the-builder/), or [Repave the Builder](/docs/runbook/substrate/building-recovery/repave-builder/) if it is still there | Stage artifacts; rebuild locally built images from source | Nothing directly | The cold-fallback controller's data snapshot |
| **Core router** | [Rebuild the Core Router](rebuild-core-router/) | Redeploy the Deevnet API and reconcile, which rewrites tenants' DNS forwards | Tenant name resolution, until then | — |
| **Identity VM** (OpenBao, tenant DNS) | The VM; OpenBao and PowerDNS from their roles | If OpenBao's storage was lost: the rebuild in [OpenBao Drills](substrate-secrets-drills/#the-rebuild), which brings back the same tenant CAs and Transit key from the vault, locks in the new initialization ([INC-0003](/docs/incidents/2026/0003-openbao-credential-loss/)) and redeploys the API. Template and fabric builds do not need OpenBao: they read the vault | Names, until republished | Tenants' DNS records: a reconcile restores zones and keys, not records |
| **Provisioning VM** (Deevnet API, registry, backup job) | The VM and the API, then the newest backup's database: [Backup and Restore](backup-and-restore/#restore) | Reconcile; tenants reapply anything newer than the backup | Applies, until it is back. Nothing at runtime | If no backup survives: the registry and the audit log, and tenants are admitted again |
| **Object storage VM** (tenant state store, tenant buckets) | The VM and the store | Reconcile, which restores tenants' state users and their buckets' keys. If its disks were lost, the state files from the newest backup, by S3 ([Without the commands](backup-and-restore/#without-the-commands)) | Applies and bucket access, until it is back | Earlier versions of state files; anything in tenants' own buckets |
| **Messaging VM** (broker, log bridge) | The VM, VerneMQ and the bridge | Redeploy the API, which pins the broker's host key | Device MQTT | Tenants' broker accounts |
| **Observability VM** (log store, metrics store, alerting, Grafana, downloads) | The VM and its roles | Reconcile, which restores log and metrics users, Grafana organizations and tenants' alert rules; publish the downloads again | Logs, metrics, alerts and dashboards, until then | Stored logs and metrics |
| **Omada controller** | The VM, then its settings backup from the inventory ([Omada Controller Recovery](omada-controller-recovery/#restore-the-settings-backup)) | Adopt the AP again if it does not reconnect | Device Wi-Fi | Wi-Fi keys issued since the last backup, until each tenant applies again |
| **Management hypervisor** | [Rebuild a Hypervisor](rebuild-hypervisor/), then every VM on it | Every row above except the Builder and the core router | All tenants | Everything in those rows |
| **Tenant hypervisor** | [Rebuild a Hypervisor](rebuild-hypervisor/), the fabric and egress | Reconcile each tenant, which restores its networks; tenants push their applications again | Their workloads | Tenants' workloads: a plain apply sees no change ([After a Site Rebuild](/docs/runbook/tenant/recovery/after-a-site-rebuild/)) |

**A cell in the last column is a place where the site can't yet rebuild something from code.** The
[2026-10 Rebuild and Access review](/docs/architecture/reviews/2026-10-rebuild-and-access/) tracks
each one.

---

Rebuilding a site or a host from nothing is covered by [Building Infrastructure](/docs/runbook/substrate/building-recovery/). What happened in past failures is under [Incident Records](/docs/incidents/).
