---
title: "ADR-0053: nginx as the Service Proxy"
weight: -53
---

# ADR-0053: The Service Proxy Is nginx, Because It Was Already Running Beside the Services

|  |  |
|--|--|
| **Status** | Accepted (2026-12-01), recorded after the fact. The choice was made with [CHG-0046](/docs/changes/2026/0046-service-proxy/) on 2026-10-10; the owner gave its reason on 2026-12-01 |
| **Date** | 2026-12-01 |
| **Scope** | The product that fills the service proxy [ADR-0036](/docs/architecture/decisions/platform-services/0036-service-proxy/) decided on. Not the pattern, which ADR-0036 settles |
| **Related** | [ADR-0036](/docs/architecture/decisions/platform-services/0036-service-proxy/), [Substrate Service VMs → The service proxy](/docs/platforms/management-plane/substrate-service-vms/#the-service-proxy), [CHG-0025](/docs/changes/2026/0025-tenant-downloads/) (the tenant downloads, served by nginx) |

---

## Context

**ADR-0036 decided that each service VM serving tenants runs one TLS proxy that routes by name, and
compared where to put it, but not what to run.** CHG-0046 built it with nginx. This record writes
down why, after the fact.

## Options considered

The alternatives are named for the record. **None was evaluated at the time.**

| Option | For | Against |
|---|---|---|
| **nginx** | Already running on the observability VM for the tenant downloads, so its image, configuration and patch path were known | — |
| Caddy, Traefik | Built-in certificate automation | Not weighed. The site's certificates come from its own Substrate CA, not ACME |
| HAProxy | A dedicated proxy | Not weighed |

## Decision

**The service proxy is nginx**, in a container under `podman_service` like the services beside it.
The owner's reason: **it was already in use**, serving the tenant downloads, so it added no new
software to run, mirror or patch.

## Consequences

- **One nginx image serves both the downloads and every service proxy**, so one catalog row and one
  upgrade path cover them.
- **Its configuration is rendered from inventory** (`service_proxy_vhosts`), and a name it does not
  serve is refused at the handshake (`ssl_reject_handshake`).
- **Nothing here rules another product out.** The pattern is ADR-0036's; a different proxy would be
  a change to one role.
