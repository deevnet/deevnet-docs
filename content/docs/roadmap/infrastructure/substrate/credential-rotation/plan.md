---
title: "Credential Rotation: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/credential-rotation/
  - /projects/credential-rotation/
weight: 8
tasks_completed: 10
tasks_in_progress: 0
tasks_planned: 2
---

# Credential Rotation: Project Plan

Define how a credential gets replaced. The [Secure Identity Standard](/docs/standards/secure-identity/) already says credentials should be short-lived; nothing says how to make one short-lived, or what to do when a specific one is exposed.

**Roadmap item:** [Credential Rotation](/docs/roadmap/infrastructure/substrate/credential-rotation/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

The standard's §1.1 is unambiguous about intent:

> Clients MAY hold long-lived **identity** material (e.g., SSH private keys). Everything else should trend short-lived … If compromise of a single laptop exposes long-lived secrets, the design is incorrect.

But the word *rotation* does not appear anywhere in it. The substrate today runs on static, long-lived credentials — API tokens, vault passphrases, TSIG keys, the automation SSH key — with no defined lifetime, no inventory of where each is used, and no procedure for replacing one. The standard describes the destination; there is no route.

This is **not** an urgent security posture item. mobile is a lab on hardware that is treated as ephemeral, the blast radius is a home network, and nothing here is internet-facing. It is on the roadmap because the *process* is missing, and because the first time a credential genuinely needs replacing is the worst time to design the procedure.

**In Scope**

- An inventory of every long-lived credential, what it authenticates, and what consumes it
- A written rotation procedure per credential class, including the consumers that must be updated in the same operation
- Wherever practical, shortening lifetimes so rotation is routine rather than exceptional

**Out of Scope**

- Tenant-held credentials. Under [ADR-0007](/docs/architecture/decisions/tenant-model/0007-terraform-state-custody/) a tenant's per-tenant MinIO credential is the tenant's own; the substrate issues it and does not manage its lifecycle.
- Building a secrets manager. §4.3 says IaC must reference secret *locations* rather than values; choosing and deploying the thing those locations point at is a separate, larger project.

---

## Credential Inventory ✅

- ✅ Enumerate every long-lived credential in the substrate and record, for each, what it authenticates, which repos and roles consume it, and whether a copy exists outside the vault {{< added "2026-09-04" >}}
- ✅ Identify which are **derivable or reissuable without coordination** (a Proxmox API token) versus which require simultaneous updates on both sides (a TSIG key shared with a tenant's Terraform) {{< added "2026-09-04" >}}

**The list is in the runbook**, where each credential has what it reaches, what uses it and its procedure:
[Credentials](/docs/runbook/substrate/credentials/).

**Rotation is written as each change touches a credential.** A change that adds, narrows or replaces
a credential documents how to rotate it
([2026-10 review, A8](/docs/architecture/reviews/2026-10-rebuild-and-access/#a8-rotation)). The three
at the top needed their own, and on 2026-12-23 the rest were written together:

- ✅ Rekey the ansible-vault password (`ansible-vault rekey`), and what has to be updated with it: [Vault Operations](/docs/runbook/substrate/building-recovery/vault-operations/#changing-the-vault-password), run on 2026-11-12 (CHG-0064) {{< added "2026-10-06" >}}
- ✅ Replace the `a_autoprov` SSH key on every host, from the artifact server's published copy onward: [the procedure](/docs/runbook/substrate/credentials/access/#the-automation-ssh-key) is written, and has not been run {{< added "2026-10-06" >}}
- ✅ Rotate OpenBao's unseal shares: `make bao-rotate-shares`, run on 2026-11-08 (CHG-0053) {{< added "2026-11-08" >}}

## Rotation Procedures ✅

- ✅ Write a procedure per credential class, each naming every consumer that must change in the same operation. A rotation that updates the issuer and misses a consumer is an outage, and for anything the substrate does not prune, it is a silent one {{< added "2026-09-04" >}}
- ✅ Decide whether rotation is scheduled, event-driven (exposure, operator change, hardware disposal), or both: event-driven ([Exposed Credentials](/docs/policies/risk-management/exposed-credentials/#when-a-credential-is-rotated)) {{< added "2026-09-04" >}}
- ✅ Cover the awkward case explicitly: a credential shared with a tenant repo cannot be rotated unilaterally, so the procedure needs a handshake or a dual-key overlap window: [Tenant Credentials](/docs/runbook/substrate/credentials/tenant/) {{< added "2026-09-04" >}}

## Reducing Lifetime ⏳

- ⏳ Assess which static credentials can become short-lived without a secrets manager — Proxmox API tokens support expiry dates, which would make rotation forced rather than optional {{< added "2026-09-04" >}}
- ⏳ Record which ones genuinely cannot yet, and why, so the gap is a documented decision rather than an oversight {{< added "2026-09-04" >}}

## Handling Exposure ✅

- ✅ Write down what "exposed" means here and what follows from it. A credential printed to a terminal, a log, a chat transcript or a CI job output is exposed even if the audience was trusted; the question is what the response is, not whether it felt risky at the time {{< added "2026-09-04" >}}
- ✅ Establish the default: in a lab with an ephemeral substrate, "reissue at the next convenient rebuild" is a legitimate answer — but it should be a stated policy rather than an implicit one {{< added "2026-09-04" >}}

Both are in the [Exposed Credentials](/docs/policies/risk-management/exposed-credentials/) policy.
