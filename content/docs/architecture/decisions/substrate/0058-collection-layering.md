---
title: "ADR-0058: Collection Layering"
weight: -58
---

# ADR-0058: The Ansible Collections Are Layered: mgmt at the Bottom, net Above It, builder on Top

|  |  |
|--|--|
| **Status** | Proposed |
| **Date** | 2026-12-15 |
| **Scope** | Which of the substrate's three Ansible collections may use another's roles, filters and playbooks, and where a role used by more than one goes. Not what the substrate is built with ([ADR-0052](/docs/architecture/decisions/substrate/0052-ansible-configures-the-substrate/)) |
| **Related** | [ADR-0052](/docs/architecture/decisions/substrate/0052-ansible-configures-the-substrate/) (Ansible configures the substrate); [CHG-0123](/docs/changes/2026/0123-ntp-from-core-router/) (where the problem showed) |

---

## Context

**The three collections use one another's roles in every direction, and nothing records which
way is allowed.** `deevnet.builder` builds the Builder; `deevnet.net` builds the network;
`deevnet.mgmt` builds the management plane. Roles that every kind of host needs were written in
builder because it came first, and mgmt and net reached up into it for them. mgmt also reaches
into net, and net into builder for one old migration playbook.

**It showed when CHG-0123 added a role.** Its `time_sync` role went into builder, and the
mgmt pull request that applied it failed CI until builder's was merged, because mgmt's CI
installs builder from its main branch. On the Builder, the same dependency means a playbook
silently runs whichever copy of the other collection was last published.

The uses that exist on 2026-12-15:

| From | Uses | For |
|---|---|---|
| mgmt | builder `site_trust`, `update_check`, `time_sync` | Every management-plane VM's baseline |
| mgmt | builder `substrate_cert` | Signing its services' certificates (`site_cert`) |
| mgmt | builder `proxmox_node_cert`, net `opnsense_cert` | Site-wide certificate renewal (`certs.yml`) |
| mgmt | net `opnsense_dhcp`, `opnsense_dns` | The network-drift part of discovery (`discover.yml`) |
| net | builder `substrate_cert` | The router's certificate (`opnsense_cert`) |
| net | builder `base` | A one-off network migration playbook from 2026-03 |
| builder | net | Comments only; no code |

## Options considered

| Option | For | Against |
|---|---|---|
| **Layer them: mgmt ← net ← builder** | Each collection has one direction to look; the shared roles land in a collection whose purpose they already fit | Roles move, and site-wide playbooks change repository |
| A fourth collection for what is shared (`deevnet.common`) | No existing collection changes purpose | A collection defined only as "shared" has no rule for what does not belong, and becomes where anything awkward goes |
| Leave the roles where they are and list the exceptions | Nothing moves | The list grows with each shared role, and CI order keeps biting |

## Decision

**1. The collections are layered: mgmt at the bottom, net above it, builder on top.** A
collection may use the roles, filters and playbooks of the collections below it, never above.

- **mgmt** holds the roles that manage hosts and devices: what many kinds of host have in common.
  It uses neither of the others.
- **net** builds the network: the router, the switch, the access points, and the hypervisors'
  network. It may use mgmt.
- **builder** builds one kind of server, the Builder, and orchestrates the site from it. It may
  use net and mgmt. For now it also holds the hypervisor roles; where they belong is left for
  another record.

**2. A role goes into mgmt only if more than one kind of host uses it and it is a management
concern:** trust, certificates, time, update and health checks, discovery. A role for one kind
of device lives with that device: network gear in net, the Builder in builder. This is the test
that keeps mgmt from becoming a shared library.

**3. A playbook that spans collections lives in the highest collection it uses**, and runs each
lower collection's own playbook rather than reaching into its roles. Site-wide certificate
renewal and discovery are builder's, composed from mgmt's and net's.

**4. Each collection's CI installs only the collections below it**, and its `make check` fails on
a reference upward, so the layering is enforced, not remembered.

## Consequences

- **Four roles and a filter move from builder to mgmt:** `site_trust`, `update_check`,
  `time_sync`, `substrate_cert`, and `vlan_gateway`. Their variables and their effect on hosts
  do not change; their names do (`deevnet.mgmt.*`).
- **`certs.yml` and the network-drift part of `discover.yml` leave mgmt.** The router's
  certificate play and the drift report go to net; the site-wide `make certs` and `make discover`
  become builder's.
- **net's 2026-03 migration playbook that uses builder's `base` role is deleted.**
- **The update watchers stay in builder**, since they run on the Builder; they meet mgmt's
  `update_check` through the key file it publishes, not a role call.
- **The order of merging follows the layers.** A change that spans collections merges bottom
  first: mgmt, then net, then builder.
- **The Builder runs what was last published.** After each merge, the collection is republished
  there (`make publish`) before a playbook above it is run.

## To accept

**This record is accepted when every item below is done.** The move runs after CHG-0123 closes,
under a change record of its own.

- [ ] Change record opened for the move
- [ ] mgmt holds `site_trust`, `update_check`, `time_sync`, `substrate_cert` and `vlan_gateway`, and uses them by its own names
- [ ] net uses `deevnet.mgmt.substrate_cert`; its 2026-03 migration playbook is gone; it has its own certificate and network-drift playbooks
- [ ] builder uses the mgmt roles, holds no copies, and runs the site-wide `make certs` and `make discover`
- [ ] mgmt references neither net nor builder
- [ ] Each collection's CI installs only those below it, and `make check` fails on an upward reference
- [ ] Check-mode runs of the moved roles change nothing on any host
