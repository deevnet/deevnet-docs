---
title: "Log Store"
weight: 5
---

# Log Store

Fills the [tenant log store](/docs/architecture/tenant/management/#logs) role: each tenant's own log
partitions, written and read only with its own tokens. It is **VictoriaLogs behind vmauth**, on the
observability VM `dv02obs001v01`
([ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/), narrowed to
tenants by [ADR-0027](/docs/architecture/decisions/platform-services/0027-tenant-log-store/)). The
same vmauth also fronts the [metrics store](/docs/platforms/management-plane/metrics-and-alerting/).

---

## What runs where

| | |
|---|---|
| **Store** | VictoriaLogs, container `victorialogs`, on `127.0.0.1:9428` only |
| **Authenticating proxy** | vmauth, container `vmauth`, on `127.0.0.1:8427` for requests and `127.0.0.1:8426` for its internal routes |
| **In front of both** | The host's [service proxy](/docs/platforms/management-plane/substrate-service-vms/#the-service-proxy), which holds the certificate for `logs.<site>` and `metrics.<site>` and passes every request to vmauth |
| **User writer** | `deevnet-log-user`, a program from the Deevnet API repository, run by the API over a forced SSH command |
| **Data** | `/srv/victorialogs` on the VM's data disk; the role refuses to run if `/srv` is not a mount |
| **Provisioned by** | `deevnet.mgmt`, role `victorialogs`; host group `observability_store` |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**VictoriaLogs authorizes nothing, so nothing but vmauth may reach it.** Its HTTP API writes and
reads any partition for whoever names it in a header. It listens on loopback only, and both
containers run with host networking, so "loopback" means the host's own.

**The service proxy decides nothing about who is calling.** It terminates TLS and passes the
`Authorization` header through; vmauth checks every bearer token itself
([ADR-0036](/docs/architecture/decisions/platform-services/0036-service-proxy/)).

## Partitions and users

**A partition is a VictoriaLogs `(AccountID, ProjectID)` pair, and a tenant's account is its
index.** Each tenant has three log partitions:

| Partition | Holds | Written by |
|---|---|---|
| `(index, 0)` | The tenant's workload logs | The tenant, with its ingest token |
| `(index, 1)` | What the Deevnet API did for the tenant | The API |
| `(index, 2)` | The tenant's devices' logs, arriving over MQTT | The [log bridge](/docs/platforms/deevnet-software/log-bridge/) |

`(0, 0)` is the old substrate partition. Nothing writes to it since ADR-0027; the operator can
still read it.

**vmauth maps each bearer token to the partitions it may use, and overwrites the partition on every
request.** A request cannot name a partition of its own: vmauth sets `AccountID` and `ProjectID` and
clears any selector the caller sent.

| vmauth user | Token | May |
|---|---|---|
| `ingest-<tenant>` | The tenant's ingest token | Write logs to `(index, 0)`; write metrics |
| `read-<tenant>` | The tenant's read token | Read logs from `(index, 0..2)` and metrics from `(index, 0..1)`, choosing with `X-Deevnet-Partition` |
| `mqtt-bridge` | One token for the bridge | Write logs to each tenant's `(index, 2)`, choosing the tenant with `X-Deevnet-Tenant` |
| `operator-read` | The operator's read token | Read any partition, one at a time, choosing with `X-Deevnet-Partition` |

**Metrics routes are a fixed list of Prometheus API paths, never a pattern over the store's own
paths.** The metrics store's cross-tenant `multitenant` paths and its delete API can't be named by
any tenant request. No tenant is routed to `/delete/` on either store.

## How users are written

**`auth.yml` has two inputs and is never templated by Ansible.** The role owns `base.json` (the
backend, the operator's and the bridge's tokens, the metrics store's addresses, the ingest cap); the writer owns one
`users.d/<tenant>.json` per tenant. `deevnet-log-user` renders `auth.yml` from both, writes it under a
temporary name and renames it, then asks vmauth to reload. vmauth also re-reads it every 30 seconds,
in case a reload was missed.

**The Deevnet API is the only caller of the writer.** It connects as `deevnet-logwriter` with its own
SSH key, allowed only from the provisioning VM's address and only to run the writer. Creating a
tenant writes its users; a [reconcile](/docs/runbook/substrate/recovery/) writes them again; a
delete removes its alerting and users, then purges its logs and metrics.

**The rendered file is mounted as a directory, not as a file.** A rename makes a new inode, and a
container that bind-mounted the file itself would go on reading the old one.

The writer is pinned in the inventory (`victorialogs_writer_binary`) and staged from the API
repository; the [catalog](/docs/platforms/software-catalog/#substrate-service-vms) has its version.

## Limits per tenant

**Each tenant's ingest user may hold eight requests open at once** ([ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/) §6,
[CHG-0107](/docs/changes/2026/0107-ingest-concurrency-cap/)). The cap is vmauth's
`max_concurrent_requests`, rendered by the writer from `ingest_max_concurrent_requests` in
`base.json`, and set in the inventory (`victorialogs_vmauth_ingest_max_concurrent_requests`). It
covers the tenant's log and metrics writes together. A request over it waits up to 10 seconds, then
is answered `429`, so one tenant shipping hard is slowed and the others are not. Readers, the
operator and the bridge keep vmauth's default of 100.

**vmauth reads the first 32 KB of a request's body before it forwards it**, and drops a client too
slow to send that, so a slow upload never holds one of the tenant's eight.

## Retention

**One retention period and one disk cap apply to the whole store: 30 days, and 80% of the data
disk.** VictoriaLogs has no per-tenant retention or quota. Past the disk cap it drops the oldest
data, so a full disk shortens history instead of stopping ingest.

## Who calls it

| Caller | Reaches it at | With |
|---|---|---|
| Tenant workloads | `https://logs.<site>` | The tenant's ingest token |
| Tenants' Grafana data sources | `https://logs.<site>`, `https://metrics.<site>` | The tenant's read token ([Dashboards](/docs/platforms/management-plane/dashboards/)) |
| Each tenant's vmalert | `http://127.0.0.1:8427`, on the same host | The tenant's read token ([Metrics and Alerting](/docs/platforms/management-plane/metrics-and-alerting/)) |
| The log bridge, on `dv02msg001v01` | `https://logs.<site>` | The bridge token |
| The operator | `https://logs.<site>` | The operator's read token |

The operator's token is `vault_victorialogs_operator_read_token` in the observability store's vault;
the bridge's is `vault_victorialogs_bridge_token` in the site-wide vault.
