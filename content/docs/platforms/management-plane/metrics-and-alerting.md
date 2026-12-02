---
title: "Metrics and Alerting"
weight: 6
---

# Metrics and Alerting

Fills the [tenant metrics and alerting](/docs/architecture/tenant/management/#metrics-and-alerting)
role: each tenant's own metrics partitions, its own alert rules, and a push topic only it can read.
It is a **VictoriaMetrics cluster**, with **vmalert**, **Alertmanager** and **ntfy**, on the
observability VM `dv02obs001v01`, behind the same vmauth as the [log store](/docs/platforms/management-plane/log-store/)
([ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/), built by
[CHG-0070](/docs/changes/2026/0070-tenant-metrics-store/) and
[CHG-0071](/docs/changes/2026/0071-tenant-alerting/)).

---

## What runs where

| | |
|---|---|
| **Metrics store** | The VictoriaMetrics cluster as three containers: `vmstorage` (`127.0.0.1:8482`, and `8400`/`8401` for the other two), `vminsert` (`127.0.0.1:8480`), `vmselect` (`127.0.0.1:8481`) |
| **Rule evaluation** | `vmalert@<tenant>`, one per tenant with alert rules: a binary from the vmalert image under a systemd template unit, not a container. Ports from 20000 up |
| **Alert routing** | Alertmanager, container `alertmanager`, on `127.0.0.1:9093` |
| **Notifications** | ntfy, container `ntfy`, on `127.0.0.1:2586`, reached at `https://ntfy.<site>` through the service proxy |
| **In front** | vmauth at `https://metrics.<site>`, the same process as the log store's |
| **Data** | `/srv/victoriametrics` and `/srv/alerting`, on the VM's data disk |
| **Provisioned by** | `deevnet.mgmt`, roles `metrics_store` and `alerting` (the latter after `victorialogs`); host group `observability_store` |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**The cluster build is used on one host because only it partitions by tenant.** Single-node
VictoriaMetrics has no `(AccountID, ProjectID)`; the cluster's three components share the VM and talk
over loopback.

## Metrics

**A tenant pushes; the platform never scrapes a tenant workload.** Writes arrive at
`https://metrics.<site>` with the tenant's ingest token and land in `(index, 0)`. The tenant reads
`(index, 0)` and `(index, 1)` with its read token; `(index, 1)` is kept for the workloads' resource
use, which the substrate will publish there (ADR-0023 step C, not built).

**vmauth routes only a fixed list of Prometheus API paths to the cluster.** Writes are
`/api/v1/write` and `/api/v1/import/prometheus`; reads are the query, series, labels and metadata
endpoints. The cluster's cross-tenant paths and its delete API can't be reached with a tenant token
([Log Store → Partitions and users](/docs/platforms/management-plane/log-store/#partitions-and-users)).

**One retention period and one series limit apply to every tenant.** Metrics are kept 90 days.
`vmstorage` accepts at most 200,000 new series an hour and 500,000 a day across the store.

**The metrics have no disk cap of their own.** They share `obs`'s data disk with the logs, and
VictoriaMetrics does not drop old data to make room: when the disk is nearly full, `vmstorage` stops
taking writes. The series limits are what holds its growth. The logs' cap of 80% counts the whole
disk, so metrics that grow shorten the logs' history first
([Log Store → Retention](/docs/platforms/management-plane/log-store/#retention)). ADR-0023 §6
accepts a store-wide limit; this is the risk that comes with it.

**A deleted tenant's series are deleted through vmselect's delete API.** Only `deevnet-log-user`
calls it, with a key generated on the host that never leaves it.

## Alerting

**A tenant's alert rules go through the Deevnet API, never to vmalert directly.** The API validates a
rule group, has vmalert dry-run it on the store, and sends it to `deevnet-log-user`, which checks it
again and writes the tenant's rule file. A rule may not set the labels Alertmanager routes on
(`tenant`, `deevnet_topic`), so it cannot page another tenant.

**Each tenant's vmalert reads with the tenant's read token, so it sees only what the tenant can.** It
queries vmauth on loopback and stamps every alert with `tenant=<tenant>`. It has no remote write, so
recording rules are refused: alerts only.

**Alertmanager sends each alert to the ntfy topic `<tenant>-<topic>`.** Its configuration, one route
and one receiver per tenant and topic, is rendered by `deevnet-log-user` from the tenants' rule
groups. It publishes to ntfy with a password generated on the host.

**Each tenant's ntfy login reads only its own topics and publishes to none.** The login is made when
the tenant is created. ntfy keeps messages for 12 hours and is reachable on site only: phones
subscribe at `https://ntfy.<site>` while they are on a site network.

## How it is rebuilt

**Nothing here is the source of truth.** A rebuilt VM gets its rule files, Alertmanager routes and
ntfy logins back from a [reconcile](/docs/runbook/substrate/recovery/), which the API answers from
its registry. Stored metrics are lost.
