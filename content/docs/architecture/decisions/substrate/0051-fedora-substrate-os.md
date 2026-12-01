---
title: "ADR-0051: Fedora as the Substrate OS"
weight: -51
---

# ADR-0051: The Builder and the Service VMs Run Fedora, for Its Install Tooling and the Red Hat Family

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made before the site's records began; the owner gave its reasons on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | The operating system of the Builder, the standby builder and every substrate service VM. Not the hypervisors ([ADR-0048](/docs/architecture/decisions/substrate/0048-proxmox-ve-hypervisor/)), the core router ([ADR-0049](/docs/architecture/decisions/substrate/0049-opnsense-core-router/)), the Pi lab or the take-home images ([ADR-0044](/docs/architecture/decisions/tenant-model/0044-take-home-media/)) |
| **Related** | [Builder](/docs/architecture/builder/), [Substrate Service VMs](/docs/platforms/management-plane/substrate-service-vms/), [Image Factories](/docs/platforms/deevnet-software/image-factories/) |

---

## Context

**Every role in `deevnet.mgmt` and `deevnet.builder` assumes Fedora** (dnf, systemd, SELinux,
Podman), and no record chose it. This record writes the reason down, after the fact.

## Options considered

The alternatives are named for the record. **None was evaluated at the time.**

| Option | For | Against |
|---|---|---|
| **Fedora** | Kickstart and a mirrorable install tree; the Red Hat family | A release about every six months, each supported for about thirteen |
| RHEL, AlmaLinux, Rocky Linux | The same family, longer support | Not weighed |
| Debian, Ubuntu | Common, long support | Not weighed |

## Decision

**The Builder runs Fedora Workstation, and the standby builder and every service VM run Fedora
Server.** The owner's reasons:

- **Kickstart and image builds.** The Builder serves a mirrored Fedora install tree and kickstart
  files over PXE, and the image factory builds the service VM template from them.
- **It is the Red Hat family**: dnf, SELinux and the tooling and habits that carry across it.

## Consequences

- **The site moves Fedora releases as a planned change, about once a year or more**, before a
  release's support ends: the builders' move to 44 was
  [CHG-0091](/docs/changes/2026/0091-temporary-builder-f44/) and
  [CHG-0092](/docs/changes/2026/0092-builder-repave-f44/).
- **The roles assume Fedora**, so another OS would mean rewriting them.
- **Packages come from a mirrored release tree at install and from Fedora's mirrors after**
  ([Patching](/docs/runbook/substrate/lifecycle/patching/)).
