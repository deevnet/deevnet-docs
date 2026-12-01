---
title: "ADR-0052: Ansible Configures the Substrate"
weight: -52
---

# ADR-0052: The Substrate Is Configured by Ansible, Not Terraform, Because Its Hardware Is Configured, Never Created

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made before the site's records began; the owner gave its reasons on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | The tool that builds and configures the substrate: hosts, service VMs, network devices and the services on them. Not the tenant interface, which is Terraform ([ADR-0006](/docs/architecture/decisions/tenant-model/0006-tenant-code-boundary/), [ADR-0012](/docs/architecture/decisions/tenant-model/0012-iot-platform-api/)) |
| **Related** | [ADR-0007](/docs/architecture/decisions/tenant-model/0007-terraform-state-custody/) (Terraform state is the tenant's), [ADR-0033](/docs/architecture/decisions/tenant-model/0033-code-is-the-state/) (code is the state), [Builder](/docs/architecture/builder/) |

---

## Context

**The site uses two infrastructure-as-code tools, and no record says why the line between them is
where it is.** Tenants declare themselves in Terraform; the substrate is built by three Ansible
collections, `deevnet.builder`, `deevnet.mgmt` and `deevnet.net`. This record writes the reason
down, after the fact.

## Options considered

| Option | For | Against |
|---|---|---|
| **Ansible for the substrate** | Configures hosts natively; agentless over SSH and HTTP APIs; needs no state | Its runs are not plans: drift shows only when a play is run |
| Terraform for the substrate too | One tool for both | Models resources that are requested and created, and needs a state store, which is itself a substrate service |

## Decision

**Ansible builds and configures the substrate; Terraform is only the tenant interface.** The owner's
reasons:

- **Bare metal is a resource the site already has.** Terraform is centred on requesting and creating
  resources; the substrate's hardware is never created, only configured.
- **The substrate stays as stateless as possible, with all of its configuration in code.** Ansible
  keeps no state of its own, so the site builds from nothing with no state store to bootstrap first.
- **Ansible configures hosts, not just resources**: packages, files, containers and systemd units,
  which are most of the substrate.
- **It is agentless**, over SSH and the devices' own APIs, from the Builder, air-gapped.
- **Terraform is the tenant contract**, and keeping the substrate on another tool keeps that
  boundary visible.

**One part of the substrate is Terraform: the tenant fabric's base.** The OpenFabric underlay, each
node's VTEP identity and the EVPN controller are Proxmox SDN objects, created rather than configured,
and `deevnet-tenant-fabric` declares them with the `bpg/proxmox` provider, keeping its state beside
its code ([ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/)).
Everything per tenant on the fabric is the Deevnet API's
([ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/)).

## Consequences

- **Every substrate change but the fabric base's is a role run from the Builder**, against inventory as the source of truth.
- **The substrate has no plan to diff against.** Drift is found by running plays, discovery and the
  verification checks, not by a `terraform plan`.
- **Tenants never see Ansible.** The state store the substrate offers them is a service, run by
  Ansible like any other; whether a tenant uses it is the tenant's choice (ADR-0007).
