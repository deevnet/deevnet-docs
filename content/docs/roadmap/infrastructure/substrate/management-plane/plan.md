---
title: "Extended Management Plane: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/management-plane/
  - /projects/management-plane/
weight: 3
tasks_completed: 8
tasks_in_progress: 5
tasks_planned: 3
---

# Extended Management Plane: Project Plan

Extended management services for the mobile site. Builds on the core substrate once it is operational. Its logging, telemetry and alerting are in the [Observability plan](/docs/roadmap/infrastructure/substrate/observability/plan/), and its secrets and identity in the [Secrets and Identity plan](/docs/roadmap/infrastructure/substrate/secrets-identity/plan/).

- **GitHub:** https://github.com/deevnet/ansible-collection-deevnet.mgmt
- **Documentation:** https://deevnet.github.io/deevnet-docs/

**Roadmap item:** [Extended Management Plane](/docs/roadmap/infrastructure/substrate/management-plane/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

Deploy a unified management plane providing observability, security, and identity services for all substrate components, running as substrate service VMs on the management hypervisor.

**In Scope**
- Service selection, retention and alerting requirements
- Recovery copies of the network's configuration
- Build verification
- Ansible automation via `deevnet.mgmt` collection

**Out of Scope**
- Multi-site federation

---

## Requirements 🔄

- ✅ Define service selection criteria: each service's choice is its own ADR, weighing alternatives
  against the site's constraints (offline operation, memory, tenancy)
  ([ADR-0016](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/) to
  [ADR-0027](/docs/architecture/decisions/platform-services/0027-tenant-log-store/)) {{< added "2026-09-26" >}}
- ✅ Define retention policies (logs, metrics): logs have one retention period and a disk cap for
  the whole store ([ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/) §6), 30 days and
  80% of the data disk ([Log Store → Retention](/docs/platforms/management-plane/log-store/#retention)); tenant
  metrics are kept 90 days ([ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/) §1,
  [Metrics and Alerting](/docs/platforms/management-plane/metrics-and-alerting/)) {{< added "2026-09-26" >}}. The
  substrate's own metrics don't exist yet; their retention is
  [Observability](/docs/roadmap/infrastructure/substrate/observability/plan/)'s *Define metrics retention*
- 🔄 Define alerting channels and escalation: decided for tenants in
  [ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/) (one Alertmanager to ntfy on
  Platform). Open: who watches the watcher, and reaching an off-site phone ([Management Plane → How the plane is watched](/docs/architecture/substrate/management-plane/#how-the-plane-is-watched)) {{< added "2026-09-26" >}}
- ✅ Define secrets access policies: every OpenBao client is an AppRole whose policy names exactly
  its paths ([ADR-0016](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/)); the image
  factory's is read-only ([CHG-0026](/docs/changes/2026/0026-build-secrets/)) {{< added "2026-09-26" >}}
- 🔄 Define identity/RBAC model: proposed in
  [ADR-0025](/docs/architecture/decisions/platform-services/0025-identity-directory/) {{< added "2026-09-26" >}}

---

## Network Management ✅

Recovery copies of the network's own configuration. The core router and the Omada controller (on
`dv02nms001v01` since [CHG-0008](/docs/changes/2026/0008-domain-vms-build-out/)) are each backed up,
vault-encrypted, into the inventory at the end of every run that changes them, and on demand.

- ✅ Give the live controller a recovery path. Its settings are backed up after every change
  (`make wireless APPLY=1`, `make backup-wireless`), and a restore onto the Builder's cold controller
  was rehearsed in [CHG-0062](/docs/changes/2026/0062-device-backups-after-change/). The site is mostly
  built, so a backup follows each change rather than a timer {{< added "2026-11-11" >}}
- ✅ Keep the core router's saved configurations somewhere that survives the Builder: they are what
  [Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/) restores from,
  and they hold the router's secrets, so the copy is vault-encrypted. `make backup-router` seals it
  into the inventory with the vault password, where the ciphertext is public like every other vault
  file. A restore from the first backup was rehearsed in
  [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/) {{< added "2026-09-27" >}}

---

## Build Verification 🔄

Automated verification that the site was built according to inventory and is fully functional. Produces a single report proving build correctness.

- 🔄 Inventory conformance checks (running state matches inventory definitions): `make discover` reports DHCP, DNS and boot files that inventory does not declare, and the health watcher any VM off its hardware profile. The rest is not covered {{< added "2026-01-23" >}}
- 🔄 Network connectivity matrix (verify all expected paths work): `segment-check.sh` proves what
  each SSID profile reaches and is refused, from a real client
  ([Segment Check](/docs/runbook/substrate/network/segment-check/)). Segments with no SSID aren't
  covered {{< added "2026-01-23" >}}
- 🔄 Service health checks (DNS, DHCP, PXE, Proxmox API): the health watcher checks each host, its units, the Deevnet API and the Omada controller every five minutes ([CHG-0086](/docs/changes/2026/0086-health-watcher/)). DNS, DHCP, PXE and the Proxmox API are not checked {{< added "2026-01-23" >}}
- ⏳ Hardware validation (MAC addresses, IP assignments match inventory) {{< added "2026-01-23" >}}
- ⏳ Build report generation (consolidated pass/fail with evidence) {{< added "2026-01-23" >}}
- ⏳ Include the discovery report (`make discover`,
  [Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/) v1): what runs, against
  the Software Catalog and the pins {{< added "2026-11-23" >}}

---

## Documentation ✅

- ✅ Management plane architecture overview, with how the layers depend on each other and how the
  plane is watched: [Management Plane](/docs/architecture/substrate/management-plane/) {{< added "2026-11-11" >}}
- ✅ Service deployment runbook:
  [Build a Management-Hypervisor VM](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/),
  with the domains and packaging in [Substrate Service VMs](/docs/platforms/management-plane/substrate-service-vms/) {{< added "2026-11-11" >}}
- ✅ Operations and troubleshooting guide:
  [Troubleshoot a Service VM](/docs/runbook/substrate/recovery/service-vm-troubleshooting/) {{< added "2026-11-11" >}}
