---
title: "CHG-0116: Setup Bundle v2, a Skeleton Project and Tools on the Card"
weight: -116
---

# CHG-0116: Setup Bundle v2, a Skeleton Project and Tools on the Card

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Change type** | Deployment |
| **Classification** | Routine |
| **Status** | Planned |
| **Window** | Under an hour, operator at the Builder with card 0E, and a laptop to open it on. No outage: a script change on the Builder, and one test admission revoked again |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the admission scripts run here; reads the tdemo checkout and the tenant downloads tree). The Deevnet API takes one test admission and its revocation; nothing else changes |
| **Automation** | `deevnet.mgmt`: `make admit`, `make bundle-copy`, `make bundle-clear`, `make unadmit` ([mgmt#164](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/164)). tdemo's README fix ([tdemo#24](https://github.com/deevnet/deevnet-tenant-tdemo/pull/24)), which every bundle now carries |
| **Risk** | Low. Most likely to go wrong: the install from the card failing on a platform not tried on the Builder (macOS, Windows), which leaves the tenant downloading as before |
| **Related changes** | [CHG-0115](/docs/changes/2026/0115-tenant-setup-bundle/) (the setup bundle, v1) |
| **Related incidents** | None |
| **Related runbooks** | [Tenant Admission](/docs/runbook/substrate/tenant-admission/) |

---

## Summary

**The setup bundle now carries a starting point for the tenant's project, and the card carries the
tools to build it.** [CHG-0115](/docs/changes/2026/0115-tenant-setup-bundle/) put the tenant's
details, first steps and the Root CA on a card. A tenant still had to fetch tdemo and lay out a
repository, and download Terraform and the providers on site. After this change:

- **In the zip**, beside the walkthrough and the root, is `<name>/`: the project layout First Apply
  suggests, `firmware/` and `app/` with a short README each, and `infra/`, the reference tenant
  tdemo made the tenant's as `make new` would (the tenant's name set, the operator's SSH key and
  `backend.tf` gone), with the Root CA beside it.
- **Beside the zip**, `bundle-copy` keeps a `tools/` folder: the Terraform and provider versions the
  tenant downloads serve, for macOS, Linux and Windows on amd64 and arm64 (about 420 MB), laid out
  like the downloads site so the install scripts read it from the card. The tools are not secret,
  so they stay outside the zip, and `bundle-clear` leaves them for the next tenant.

The grafana provider is included because the install script installs it beside the deevnet one,
though tdemo does not use it (164 MB of the 420).

## Goal

- `make admit` writes a bundle whose `<name>/infra/` is tdemo's `main` with `tenant_name` set to the
  tenant, no `backend.tf`, no operator key, and the Root CA beside it
- `make bundle-copy` writes the zip and a checked `tools/` to card 0E, and the card still has room
- On a laptop, the providers install from the card's `tools/` with no download, Terraform runs, and
  `terraform init -backend=false && terraform validate` passes in `<name>/infra/`
- `make bundle-clear` leaves `tools/` and removes the bundle; `make unadmit` revokes the test

## Scope

**In scope:** the skeleton project in the bundle, the tools beside it, the walkthrough, the Tenant
Admission runbook, a line in Before You Start, tdemo's README root fetch.
**Out of scope:** a first apply of the test tenant (it would build a real tenant); Pi Imager,
MicroPython and the take-home images on the card; formatting cards.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The install from the card fails on macOS or Windows | the tenant's laptop | Tried in Step 3; the walkthrough keeps the download as the other way |
| A card too small for the tools | `bundle-copy` | Space checked before copying; `TOOLS=0` copies the bundle alone |
| A stale or broken tdemo checkout | `make admit` | Checked and fetched before the admission is made; the commit is named in the project README |
| A test admission left live | Step 4 | Step 4 ends with `make unadmit` |

## Prerequisites

- [ ] [mgmt#164](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/164) and
  [tdemo#24](https://github.com/deevnet/deevnet-tenant-tdemo/pull/24) merged
- [ ] A work session open for Steps 2 and 4: `ANSIBLE_ASK_VAULT_PASS=true make bao-open`, closed after
- [ ] Card 0E and a card reader for the Builder
- [ ] A laptop to install from the card on: macOS, and Windows if one is at hand

## Procedure

### Step 1: Update the Builder

Pull `deevnet.mgmt` on the Builder. `make admit` fetches tdemo itself. Not disruptive.

**Run:**

```bash
cd /srv/dvnt/ansible-collection-deevnet.mgmt && git switch main && git pull
make help | grep -A2 bundle-copy
```

**Verify:**

1. `make help` shows `bundle-copy` with `TOOLS=0`

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: A test bundle onto card 0E

**Run:**

```bash
make admit NAME=bndltest
make bundle-copy NAME=bndltest            # with 0E in the reader
```

**Verify:**

1. `unzip -l ~/bndltest-setup-bundle.zip` shows `bndltest/infra/` with tdemo's files, and no `backend.tf`
2. `bundle-copy` reports the tools current and checked, and the card unmounted

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: Install from the card on a laptop

Take 0E to a laptop. Unzip the bundle off the card, and follow `tools/README.txt`.

**Verify:**

1. The providers install from the card, with no download, and Terraform runs
2. In `bndltest/infra/`, `terraform init -backend=false` and `terraform validate` succeed

**Undo:** none needed: it changes only the laptop's Terraform plugin folder

### Step 4: Clear the card and revoke the test

**Run:**

```bash
make bundle-clear                         # with 0E back in the reader
make unadmit NAME=bndltest
```

**Verify:**

1. `bundle-clear` deletes the bundle; `tools/` is still on the card
2. `make unadmit` reports the admission revoked

**Undo:** none needed

## Verification

Steps 2 to 4's checks are the acceptance: a real admission's bundle and tools on a site card,
installed from on a laptop, then cleared and revoked.

## Undo

### Undo Step 2

`make unadmit NAME=bndltest` if it did not run, and `make bundle-clear` with 0E in the reader.

### Undo Step 1

Revert mgmt#164 and pull again: the bundle goes back to the walkthrough and the root. A `tools/`
folder already on a card does no harm and can be deleted by hand.

## To close

**This change closes when every item below is done.** One line each: the steps and the check.

- [ ] Step 1: Update the Builder
- [ ] Step 2: A test bundle onto card 0E
- [ ] Step 3: Install from the card on a laptop
- [ ] Step 4: Clear the card and revoke the test
- [ ] Verification: providers installed from the card and `terraform validate` passing on a laptop

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| | | |

### Departures from the plan

-

## Follow-ups

- [ ]
