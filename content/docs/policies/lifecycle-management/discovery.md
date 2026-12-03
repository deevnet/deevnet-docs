---
title: "Discovery"
weight: 2
---

# Discovery

{{< status-badge "planned" "Planned" >}}

Stage 4 of [Lifecycle Management](/docs/policies/lifecycle-management/): knowing what is actually
running, and learning what upstream has released for it. Discovery doesn't change anything. What it
finds starts another stage: a patch, an evaluation, an upgrade or a retirement.

---

## Validate what is running

The [Software Catalog](/docs/platforms/software-catalog/) is the system of record for versions, but
most of what it holds is **declared**: inventory pins, role defaults, lockfiles. A pin is intent. It
says what the automation deploys, not what is running after a manual upgrade, a failed play or a host
rebuilt by hand. Some entries were never written down at all.

**What must be true:**
- Every catalog entry can be checked against the running system, by a read-only scan.
- A mismatch between the catalog, the pin and what is running is a finding. It is resolved by
  correcting the catalog, or by a change that brings the system back to its pin.
- The scan runs after any change that upgrades something, and as part of site verification.

**Today:** `make discover` reads what every substrate system runs and compares it with the
catalog, in a dated report on the Builder
([Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/) v1). Its **Network
drift** section also lists the router's DHCP and DNS entries and both builders' boot files that no
inventory host declares
([Declarative Reconciliation](/docs/roadmap/infrastructure/substrate/reconciliation/)).

---

## Learn about releases and advisories

Every item in the catalog has an upstream that ships new versions and, sometimes, security fixes.
Deevnet has to hear about both from the place that publishes them, not by chance.

**What must be true:**
- **Each catalog item names its sources:** where its releases are announced, and where its security
  advisories are published. Often these are two different places.
- **Each source is watched**, at a cadence that fits it.
- **Each new release is triaged** into one of these:

| Finding | Goes to |
|---|---|
| A patch within an approved line | [Patch](/docs/policies/lifecycle-management/): read its notes, and re-check a criterion if they touch one |
| A new line | [Evaluation](/docs/policies/lifecycle-management/evaluation/), then an upgrade change |
| End of life announced for a line in use | Plan the upgrade or the retirement, with a date |
| Upstream archived or abandoned | A risk entry, and a replacement decision (as [ADR-0026](/docs/architecture/decisions/platform-services/0026-object-storage/) did for MinIO) |
| A security advisory | [Vulnerability Management](/docs/policies/risk-management/vulnerability-management/), which assesses and records it |
| Nothing relevant | Noted as seen, so it isn't triaged twice |

**Kinds of source**, for when an item's sources are recorded:

| Kind | Examples |
|---|---|
| Project release feed | GitHub or GitLab releases, a project's release notes page or RSS |
| Vendor firmware page | TP-Link's download pages for the SG2218 and EAP650-Outdoor |
| Distribution channel | Fedora updates and errata, OPNsense's firmware updates, Proxmox's repositories |
| Security advisories | Project security pages, GitHub security advisories, distribution errata |
| Registry tags | Container image tags, the Terraform Registry, Ansible Galaxy |

**Today:** each substrate item's release and advisory sources are recorded in the
[Software Catalog](/docs/platforms/software-catalog/), and the update watcher on the Builder reads
them every day, against the version discovery last saw. It reports a newer release, an advisory
affecting what runs, and a line within six months of its end of life, each once, and records how
each was triaged into the table above, so nothing is triaged twice
([Patching](/docs/runbook/substrate/lifecycle/patching/)). What publishes no feed (switch
firmware, BIOS) is checked by hand, and the watcher says when a check is due. Sources with no feed
it can read (PowerDNS's, nginx's and PostgreSQL's advisory pages, TP-Link's) are read when a release is
triaged. The Pi, take-home and tooling items have no sources recorded yet.
