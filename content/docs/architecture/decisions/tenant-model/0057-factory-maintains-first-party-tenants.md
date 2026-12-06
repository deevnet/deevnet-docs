---
title: "ADR-0057: The Factory Maintains Its Owner's Own Tenants"
weight: -57
---

# ADR-0057: The Factory May Maintain a Tenant Its Owner Owns, When the Tenant Opts In

|  |  |
|--|--|
| **Status** | Accepted (2026-12-06): the owner chose the scope, the key and the record while recording a production Pi's card in the [Hardware Register](/docs/platforms/hardware/register/) |
| **Date** | 2026-12-06 |
| **Scope** | Whether, and how, the factory works on the machines of a tenant that its owner also owns, at any site: what it may do, with what credential, and how it is recorded. Not delivering a tenant's code, which stays the tenant's ([ADR-0034](/docs/architecture/decisions/tenant-model/0034-tenants-deliver-their-own-code/)); not a tenant its owner does not own |
| **Answers** | [ADR-0018](/docs/architecture/decisions/tenant-networking/0018-operator-access-to-tenants/), open question 1: whether operator access should depend on whose tenants they are |
| **Related** | [ADR-0028](/docs/architecture/decisions/tenant-model/0028-tenant-workload-login/) §4 (the operator gets in only with a key the tenant adds), [ADR-0037](/docs/architecture/decisions/substrate/0037-tenant-service-certificates/) §5 (nothing renews a tenant's certificate for it), [ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/) (the link from mobile to home) |

---

## Context

**The tenant boundary is written for tenants that are someone else's, but today every tenant is
the owner's.** The factory never logs into a tenant's machines unless the tenant adds a key
([ADR-0028](/docs/architecture/decisions/tenant-model/0028-tenant-workload-login/) §4), and never
renews a tenant's certificates
([ADR-0037](/docs/architecture/decisions/substrate/0037-tenant-service-certificates/) §5). That is
right for a tenant run by someone else. But `eds` and `tdemo` are the owner's own, and their
machines need the same upkeep as the factory's: their hardware recorded and checked, their
certificates renewed before they expire, their operating system patched. EdS's backend Pi at home,
for example, runs on a new microSD card that the
[Hardware Register](/docs/platforms/hardware/register/) should track, and the factory has no way to
read it.

**Doing that by hand, outside the records, is what the boundary was meant to prevent.** Work done
on a tenant's machine without a decision behind it erodes the line quietly, as
[ADR-0018](/docs/architecture/decisions/tenant-networking/0018-operator-access-to-tenants/) warns.
Making it a decision keeps the line where it was, for every tenant that is not the owner's.

## Options considered

| Option | For | Against |
|---|---|---|
| **The owner's tenants, each opting in, with a key of their own** | Deliberate for each tenant, removable by it, and never possible for a tenant that is not the owner's | One more key to keep, and a step for each tenant |
| Every tenant of the owner's, standing | Nothing to do per tenant | Access a tenant never chose; the line moves by default |
| Nothing: the owner does it by hand, as the tenant | The boundary is untouched | The work happens anyway, outside the factory's records and automation |

## Decision

**1. A first-party tenant is one the factory's owner also owns, and the docs say which.** The
tenants list on [Tenants](/docs/architecture/tenant/) marks each first-party tenant. Today both
`eds` and `tdemo` are. A tenant that is not the owner's is never first-party, and nothing in this
record applies to it.

**2. A first-party tenant opts in by adding the factory's maintenance key.** It adds the key's
public half to the machines it wants maintained, as any key is added under
[ADR-0028](/docs/architecture/decisions/tenant-model/0028-tenant-workload-login/) §4, and can
remove it at any time. Without the key the factory has no access, first-party or not.

**3. The maintenance key is the factory's, and is used for nothing else.** One key pair, its
private half in the factory's vault. It is never `a_autoprov`, which stays off tenant machines
(ADR-0028 §3), and never the operator's own key.

**4. The factory may read, renew certificates and patch the operating system, and nothing more.**

| Allowed | Examples |
|---|---|
| Read and inspect | Hardware and its wear, health, logs, discovery |
| Renew certificates | A tenant's service or device certificates, on its behalf: an exception to ADR-0037 §5 for a first-party tenant that opted in |
| Patch the operating system | Package and firmware updates, and the reboots they need |

Delivering the tenant's code stays the tenant's
([ADR-0034](/docs/architecture/decisions/tenant-model/0034-tenants-deliver-their-own-code/)), and so
does its configuration and data.

**5. Anything that changes a tenant's machine is a factory change record that names the tenant.**
Reading needs none, as discovery reads the substrate today. The tenant keeps its own records as
well, as it chooses.

**6. It applies at any site the factory reaches.** A first-party tenant at home is maintained from
the Builder at mobile, over the site link
([ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/)).

## Consequences

- **ADR-0018's open question 1 is answered:** whose tenants they are decides whether the factory
  may work on them, not the route.
- **A first-party tenant's machines can be in the Hardware Register and in discovery**, once the
  tenant has added the key.
- **The maintenance key reaches every first-party machine that opted in.** Losing it is a
  compromise of each; it is removed from each machine and replaced. Its blast radius is the reason
  it is used for nothing else.
- **Making a tenant first-party, or no longer, is the owner's call, recorded on the Tenants page.**
  A tenant that changes hands stops being first-party, and its machines remove the key.

