---
title: "Dashboards"
weight: 7
---

# Dashboards

Fills the [tenant dashboards](/docs/architecture/tenant/management/#dashboards) role: each tenant's
own place to build dashboards over its logs and metrics, with its data already wired in. It is
**Grafana OSS**, one organization per tenant, on the observability VM `dv02obs001v01`
([ADR-0024](/docs/architecture/decisions/platform-services/0024-dashboards/), built by
[CHG-0024](/docs/changes/2026/0024-tenant-dashboards/)).

---

## What runs where

| | |
|---|---|
| **Service** | Grafana OSS, container `grafana`, on `127.0.0.1:3000` |
| **Reached at** | `https://grafana.<site>`, through the host's [service proxy](/docs/platforms/management-plane/substrate-service-vms/#the-service-proxy) |
| **Plugin** | `victoriametrics-logs-datasource`, installed from the Builder's artifact server; Grafana's own plugin downloads are off |
| **Data** | `/srv/grafana`, on the VM's data disk |
| **Provisioned by** | `deevnet.mgmt`, role `grafana`; organizations, logins and data sources by the Deevnet API |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**Grafana holds no credential of a tenant's own making.** Its data sources carry the tenant's read
token, and its login is made by the Deevnet API. The admin password is `vault_grafana_admin_password` in
the site-wide vault, and the secret key `vault_grafana_secret_key` in the observability store's.

## Organizations and logins

**Each tenant gets one organization named for it, and one login that is an Editor there.** Never an
Admin: an Admin can create a data source, which is a URL Grafana's server would fetch for them.
Sign-up, organization creation and anonymous access are off.

**Grafana's own alerting is off.** Tenants alert through
[Metrics and Alerting](/docs/platforms/management-plane/metrics-and-alerting/), not Grafana.

## Data sources

**Every tenant organization has the same four data sources, with fixed UIDs, so a dashboard works in
any of them.** A dashboard names a data source by UID; changing one breaks every tenant's dashboards.

| UID | Name | Reads |
|---|---|---|
| `deevnet-logs-workloads` | Workload logs | Log partition `(index, 0)` |
| `deevnet-logs-platform` | Platform logs | Log partition `(index, 1)` |
| `deevnet-logs-devices` | Device logs (the default) | Log partition `(index, 2)` |
| `deevnet-metrics-workloads` | Workload metrics | Metrics partition `(index, 0)`, through Grafana's built-in Prometheus type |

The log sources use the VictoriaLogs plugin against `https://logs.<site>`; the metrics source uses
the built-in Prometheus type against `https://metrics.<site>`, because VictoriaMetrics' own plugin is
AGPL and tied to narrow Grafana versions. Each chooses its partition with the `X-Deevnet-Partition`
header, and vmauth lets the tenant's read token choose only its own
([Log Store](/docs/platforms/management-plane/log-store/#partitions-and-users)).

## Behaviour to know

**Grafana 13 cannot delete an organization, so a deleted tenant's is emptied and renamed
`deleted-<tenant>-<id>`.** `DELETE /api/orgs/<id>` answers 500
([grafana/grafana#127386](https://github.com/grafana/grafana/issues/127386)).

**A tenant's saved dashboards are tenant content, and a rebuilt Grafana does not bring them back.** A
[reconcile](/docs/runbook/substrate/recovery/) makes the organization, login and data sources again;
the tenant re-applies its dashboards from its own code
([Shared Tenant Services](/docs/architecture/tenant/shared-services/)).
