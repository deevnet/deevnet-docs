---
title: "Security Controls"
weight: 2
---

# Security Controls

The controls that bound what a mistake or a compromise can reach. Each is summarized here with the
record that decided or built it; the design itself lives in those records.

---

## Network segmentation

The site network is split into zones by trust — management, trusted, platform, storage, tenant
transit, IoT, IoT vendor and guest
([Network Segmentation](/docs/architecture/network-segmentation/)).

- **Default deny between zones.** The core router allows only the inter-zone flows that are
  declared in inventory, and removes anything it did not declare
  ([CHG-0007](/docs/changes/2026/0007-core-router-zone-policy/))
- **Joining a network is not authorization.** A device on the IoT network still needs a credential
  for every service it uses
  ([ADR-0020](/docs/architecture/decisions/edge-devices/0020-direct-device-access-to-tenant-services/))
- **Guest is internet-only**; IoT reaches the broker and the internet, not tenant workloads or
  management

## Tenant isolation

- **A routing domain per tenant.** Tenants are separated by VRF, not by a firewall rule — there is
  no route between them to filter ([ADR-0001](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/))
- **Every tenant-facing service is partitioned by the platform, not by the tenant.** DNS updates are
  bound to the tenant's own zone by server-side key metadata; MQTT topics are prefixed by the API;
  log partitions are selected by the proxy from routes the API wrote. A tenant cannot claim another
  tenant's identity in a payload
- **Tenants hold no substrate credential** — one API token, nothing else
  ([ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/))

## Encryption

| | In transit | At rest |
|---|---|---|
| The Deevnet API | TLS, site CA | registry secrets in OpenBao |
| MQTT broker | TLS only; no plaintext listener | — |
| Log store | TLS through an authenticating proxy | on the observability VM's disk |
| Substrate secrets | — | ansible-vault in the inventory; OpenBao for runtime secrets ([ADR-0016](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/)) |
| Build secrets (the Proxmox token for Packer and the fabric) | TLS to OpenBao | OpenBao's runtime copy; the inventory vault is authoritative. Never on disk on the Builder |
| Terraform state store | TLS, site CA ([CHG-0030](/docs/changes/2026/0030-state-store-tls/)) | on one disk |
| Wi-Fi | WPA2 with a per-tenant key (PPSK) on the IoT SSID | — |

The site runs its own certificate authority; clients trust the Deevnet Root CA rather than a public
CA, because nothing Deevnet serves is public. The Root CA and each Site CA are kept offline; the
Substrate CA, whose key is in the inventory vault, issues every substrate certificate through Ansible,
and the Tenant Device CA and the Tenant Service CA live in OpenBao
([ADR-0031](/docs/architecture/decisions/substrate/0031-deevnet-pki/),
[ADR-0037](/docs/architecture/decisions/substrate/0037-tenant-service-certificates/)). The Tenant
Service CA certifies names in tenants' own zones: the Deevnet API builds each name inside the
caller's zone, and the secret store's signing role refuses a name outside tenant space.

## Credentials

- **Automation uses one account, by key.** `a_autoprov`, SSH key only, passwordless sudo, provisioned
  by the image factory. One more account only reads: `deevnet-watch`, the update and health watchers' on
  the Builder, with no sudo. Its one key is pinned on each host to one program,
  `deevnet-watch-check` (`command=`, `restrict`, `from=` the Builder), which answers `updates` or
  `health` and refuses any other request; the request is only compared with those words, never run
  ([CHG-0082](/docs/changes/2026/0082-update-watcher/), [CHG-0086](/docs/changes/2026/0086-health-watcher/)). One key per holder, not per
  purpose: a new question is a new check in that program, not a new key. No password is written in a playbook; the passwords some devices and services
need (Omada, the switch, the AP, Grafana, MinIO) are in the inventory's vault, encrypted
- **Secrets are encrypted before they are committed**, and a pre-commit hook refuses a plaintext
  vault
- **A credential a change generates is encrypted, committed and pushed before its source is
  deleted.** A credential that exists only once cannot be recovered, and losing it means a rebuild
- **Build and deploy secrets are fetched per run, never rendered to a file.** Packer and the
  substrate's Terraform get their credentials from the inventory's vault, never from OpenBao
  ([CHG-0037](/docs/changes/2026/0037-builds-off-openbao/)). They go into the build's own process environment, never onto a command line
  ([Build-Time Secrets](/docs/runbook/substrate/building-recovery/build-secrets/),
  [CHG-0026](/docs/changes/2026/0026-build-secrets/))
- **An exposed credential is rotated**, at once if a copy may have left Deevnet
  ([Exposed Credentials](/docs/policies/risk-management/exposed-credentials/))
- **Tenant credentials are issued, not chosen**, and the tenant's own state is their authoritative
  copy; the API keeps hashes where it can
- The long-term direction — short-lived credentials, identity held by the client — is the
  [Secure Identity Standard](/docs/standards/secure-identity/)
