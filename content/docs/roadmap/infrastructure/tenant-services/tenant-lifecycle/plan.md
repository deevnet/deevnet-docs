---
title: "Tenant Lifecycle: Project Plan"
linkTitle: "Project Plan"
weight: 1
tasks_completed: 14
tasks_in_progress: 1
tasks_planned: 1
---

# Tenant Lifecycle: Project Plan

A repeatable, code-defined tenant lifecycle: each tenant is an isolated workload that supplies its own IaC/CaC to rebuild from scratch against the substrate, one of three plans for the tenant platform with [Tenant Fabric](/docs/roadmap/infrastructure/tenant-services/tenant-fabric/plan/) and [Tenant Platform Services](/docs/roadmap/infrastructure/tenant-services/platform-services/plan/).

**Roadmap item:** [Tenant Lifecycle](/docs/roadmap/infrastructure/tenant-services/tenant-lifecycle/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Define tenant contracts ✅

The contract is the Deevnet API and its Terraform provider
([ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/), deployed by
[CHG-0010](/docs/changes/2026/0010-tenant-api-cutover/)), and it is specified in one place:
[Substrate and Tenant](/docs/architecture/tenant/boundary/). Its terms are
[ADR-0043](/docs/architecture/decisions/tenant-model/0043-tenant-contract-terms/).

- ✅ The boundary written as one specification: what every tenant gets, what it may declare, what
  makes it conforming, and how far each promise is enforced. {{< added "2026-11-01" >}}
- ✅ `tdemo` and the device-only `mabell` checked against the conformance rules on 2026-11-01, by
  reading their repositories. Both conform. `mabell`'s backend still names the state store's old
  port, `:9000`, which still answers. {{< added "2026-11-01" >}}

---

## Tenant provisioning tooling 🔄

A repeatable, code-defined tenant lifecycle.

- ✅ Reusable Terraform (`bpg/proxmox`) module implementing the network and compute halves of the
  tenant contract: VRF + VNet(s) + subnet + VMs from template, addressed by cloud-init. {{< added "2026-08-30" >}}
- ✅ One tenant = one instantiation, **in its own repository** (`deevnet-tenant-<name>`), consuming
  the module by git tag and a fabric attachment the substrate issues at onboarding (ADR-0006).
  Create, rebuild and destroy from code, with every identifier derived from one allocated index. {{< added "2026-09-03" >}}
- ✅ A reference implementation new tenants are copied from, which **cannot itself be applied** —
  it ships with an index the module rejects, so the guard does not depend on being read. {{< added "2026-09-03" >}}
- ✅ DNS publication over RFC 2136 with a per-zone TSIG key (ADR-0004), and a state store tenants
  may use or decline (ADR-0007). {{< added "2026-09-03" >}}
- ✅ Record the Deevnet API's Proxmox access: `DeevnetTenantBuilder`, `DeevnetNodeAudit`, the user
  and ACLs are declared in inventory and recreated by `deevnet.builder`'s `proxmox_node_access` role
  (2026-09-27) {{< added "2026-09-27" >}}
- ✅ Remove the unused `TerraformProv` role on `dv02hyp002p02`, left from the retired tenant-module
  flow (2026-11-13, [CHG-0037](/docs/changes/2026/0037-builds-off-openbao/) step 4) {{< added "2026-09-27" >}}
- ✅ Exercise tenant credential recovery end to end: a tenant that has lost its state-store keys gets
  back in with a new key the operator reissues
  ([Lost State or Credentials](/docs/runbook/tenant/recovery/lost-credentials/)), proven on `tdemo`
  ([CHG-0060](/docs/changes/2026/0060-state-secret-reissue/), 2026-11-09) {{< added "2026-09-27" >}}
- ✅ Bring the Deevnet API's README up to date: its route table (Wi-Fi keys, devices and broker
  accounts are live, not `501`) and its OpenBao field list (`broker_writer_key`, `log_writer_key`,
  `grafana_admin_password`) {{< added "2026-09-27" >}}. Overtaken by the API's own docs site: the
  README carries no route table now, and links to the
  [API Reference](https://deevnet.github.io/deevnet-provisioning-api/docs/reference/), rendered from
  `api/openapi.yaml`, and the
  [Configuration](https://deevnet.github.io/deevnet-provisioning-api/docs/configuration/) page,
  which lists all three OpenBao fields. Found so on 2026-12-02

---

## First tenant — end-to-end 🔄

Prove the whole path with a real tenant.

- ✅ Provisioned from code: `tdemo` (index 1, `10.20.129.0/24`), cloud-init addressed. {{< added "2026-09-01" >}}
- ✅ Egress via the perimeter, verified from inside the workload rather than from a NAT counter —
  and verified *not* to reach the management segment on-link. {{< added "2026-09-01" >}}
- ✅ DNS publication end to end: `dig @10.20.99.1 tdemo-1.tdemo.mobile.deevnet.net` answers
  `10.20.129.10`, and the reverse answers the name — records written by the tenant's own Terraform
  over TSIG-signed RFC 2136, served by substrate-run PowerDNS, reached through the resolver's
  forward. {{< added "2026-09-03" >}}
- ✅ Moved to its own repository with an empty plan as the acceptance gate: same state, same
  resource addresses, same running VM, same records, zero API mutations. {{< added "2026-09-03" >}}
- 🔄 Inter-tenant isolation. There are now three tenants (`tdemo`, `eds`, `mabell`), and every
  platform service's isolation is **measured**: state (a credential is refused for another tenant's
  prefix), devices (`404` for another tenant's,
  [CHG-0014](/docs/changes/2026/0014-tenant-device-registry/)), broker topics
  ([CHG-0016](/docs/changes/2026/0016-broker-accounts/)), logs in both directions
  ([CHG-0020](/docs/changes/2026/0020-tenant-log-tokens/)) and dashboards
  ([CHG-0024](/docs/changes/2026/0024-tenant-dashboards/)). Still untested: network isolation
  between two tenants' workloads. {{< added "2026-09-26" >}}
- ⏳ Rebuild-from-scratch drill — now re-scoped to the reference implementation: create a throwaway
  tenant repository from the reference tenant, `deevnet-tenant-tdemo`, apply, verify, destroy. Run at each module MAJOR tag. {{< added "2026-09-03" >}}
