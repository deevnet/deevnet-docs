---
title: "Home Site: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/home-site/
  - /projects/home-site/
weight: 14
tasks_completed: 0
tasks_in_progress: 0
tasks_planned: 7
---

# Home Site: Project Plan

The Mobile Factory builds sites as well as tenants. The home site (`home.deevnet.net`, site code `01`)
is the next one: a site that hosts several tenants' Deevnet Pis. It is not built. Its site code,
zone and address space are reserved in the [Naming standard](/docs/standards/naming/).

**Roadmap item:** [Home Site](/docs/roadmap/site-work/home-site/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

**Home is built at the factory and deployed at home.** The Builder comes home and runs Ansible
against the home inventory; nothing at home is changed any other way. Tenants at home have no
self-service: a change starts at the factory and arrives as a new image or a configuration change.

**In Scope**
- Home's own PKI, network, DNS and DHCP
- Hosting tenants' Deevnet Pis, which carry their own services ([ADR-0041](/docs/architecture/decisions/tenant-model/0041-take-home-pi-pki-lifecycle/))

**Out of Scope**
- A hypervisor at home, and tenant workloads on it, until a tenant needs them
- A broker, a device registry or a Deevnet API at home: a Pi is its devices' broker and registry
- A VPN between the sites, with home hosting it and the mobile site's router as a client. If one is
  built, revisit how router backups are kept first. Each router's `config.xml` is backed up
  vault-encrypted into its site's inventory, and the mobile site's is public
  ([Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/)), which is
  acceptable today because nothing in it works from outside the network. VPN keys would. The
  options then: a separate vault password for router backups, a private repository for them, or
  rotating the VPN keys whenever the vault password changes

---

## PKI ⏳

- ⏳ **Home Site CA.** Signed by the root in a ceremony (path 2), held offline ([ADR-0039](/docs/architecture/decisions/substrate/0039-factory-tenant-cas-serve-every-site/) §1). {{< added "2026-10-25" >}}
- ⏳ **Home Substrate CA.** Its key in home's vault, signed by the Home Site CA (path 3); home's
  infrastructure certificates issued from it by Ansible. {{< added "2026-10-25" >}}

## Network ⏳

- ⏳ **Home inventory.** Hosts, VLANs and firewall policy, in the home site's own inventory
  repository, `ansible-inventory-deevnet.home` (private). {{< added "2026-10-25" >}}
- ⏳ **DNS and DHCP on the core router**, OPNsense with Unbound, as on the mobile site. {{< added "2026-10-25" >}}
- ⏳ **DNS for hosted Pis.** Each Pi's site-less names (`<service>.<tenant>.deevnet.net`) and the
  site names it carries, from the home inventory ([ADR-0040](/docs/architecture/decisions/naming-and-dns/0040-tenant-names-without-a-site/)). {{< added "2026-10-25" >}}

## Later ⏳

- ⏳ **Kea for DHCP**, for the API support found wanting on the mobile site. {{< added "2026-10-25" >}}
- ⏳ **A hypervisor at home**, when a tenant needs workloads there. {{< added "2026-10-25" >}}

  The hardware is the mobile site's older pair, `dv02hyp001p01` and `dv02hyp002p02`, once their
  guests have moved off them ([Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/plan/)):
  their 2 TB data disks suit the home site's media. Each is rebuilt to the
  [storage standard](/docs/standards/hypervisor-storage/) as a `dv01` host, on a new 1 TB NVMe OS disk.
