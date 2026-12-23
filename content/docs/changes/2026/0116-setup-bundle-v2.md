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
| **Status** | In Progress |
| **Window** | Under an hour, operator at the Builder with card 0E, and a laptop to open it on. No outage: a script change on the Builder, and one test admission revoked again |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the admission scripts run here; reads the tdemo checkout and the tenant downloads tree). The Deevnet API takes one test admission and its revocation; nothing else changes |
| **Automation** | `deevnet.mgmt`: `make admit`, `make bundle-copy`, `make bundle-clear`, `make unadmit` ([mgmt#164](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/164)). `terraform-provider-deevnet`: release v0.13.1 and `make stage` ([provider#40](https://github.com/deevnet/terraform-provider-deevnet/pull/40)). tdemo's README fix ([tdemo#24](https://github.com/deevnet/deevnet-tenant-tdemo/pull/24)), which every bundle now carries |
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
- **Beside the zip**, `bundle-copy` keeps a `tools/` folder: the Terraform and deevnet provider
  versions the tenant downloads serve, for macOS, Linux and Windows on amd64 and arm64 (about
  250 MB), laid out
  like the downloads site so the install scripts read it from the card. The tools are not secret,
  so they stay outside the zip, and `bundle-clear` leaves them for the next tenant.

**The grafana provider is left off the card, by the owner's choice.** It is for dashboards as code,
not a tenant's first apply, and tdemo does not use it. The install scripts installed it beside the
deevnet provider and failed without it, so a script-only provider release, 0.13.1, makes them skip
it when their source lacks it; `terraform init` fetches it from the registry for a configuration
that asks for it.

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
| The install from the card fails on macOS or Windows | the tenant's laptop | Tried in Step 4; the walkthrough keeps the download as the other way |
| A card too small for the tools | `bundle-copy` | Space checked before copying; `TOOLS=0` copies the bundle alone |
| A stale or broken tdemo checkout | `make admit` | Checked and fetched before the admission is made; the commit is named in the project README |
| A test admission left live | Step 5 | Step 5 ends with `make unadmit` |

## Prerequisites

- [x] [provider#40](https://github.com/deevnet/terraform-provider-deevnet/pull/40),
  [mgmt#164](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/164) and
  [tdemo#24](https://github.com/deevnet/deevnet-tenant-tdemo/pull/24) merged
- [ ] A work session open for Steps 3 and 5: `ANSIBLE_ASK_VAULT_PASS=true make bao-open`, closed after
- [ ] Card 0E and a card reader for the Builder
- [ ] A laptop to install from the card on: macOS, and Windows if one is at hand

## Procedure

### Step 1: Release and stage provider 0.13.1

A script-only patch release of the provider
([provider#40](https://github.com/deevnet/terraform-provider-deevnet/pull/40)): the install scripts
skip a missing grafana provider instead of failing. No provider code changes. `make stage` adds
`provider/0.13.1/` and the new scripts to the Builder's tenant downloads tree, which `bundle-copy`
reads; until it runs, `bundle-copy` refuses to write `tools/`. Not disruptive.

**Run:**

```bash
cd /srv/dvnt/terraform-provider-deevnet && git switch main && git pull
# CHANGELOG.md: "## Unreleased" becomes "## 0.13.1 (<date>)"; commit and push that, then:
git tag v0.13.1 && git push origin v0.13.1
make release
make stage
```

**Verify:**

1. `gh release view v0.13.1` lists the six zips, `SHA256SUMS` and the scripts
2. `/srv/deevnet-http/tenant/scripts/install-provider.sh` names 0.13.1 and contains `skipped grafana`

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: Update the Builder

Pull `deevnet.mgmt` on the Builder. `make admit` fetches tdemo itself. Not disruptive.

**Run:**

```bash
cd /srv/dvnt/ansible-collection-deevnet.mgmt && git switch main && git pull
make help | grep -A2 bundle-copy
```

**Verify:**

1. `make help` shows `bundle-copy` with `TOOLS=0`

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: A test bundle onto card 0E

**Run:**

```bash
make admit NAME=bndltest
make bundle-copy NAME=bndltest            # with 0E in the reader
```

**Verify:**

1. `unzip -l ~/bndltest-setup-bundle.zip` shows `bndltest/infra/` with tdemo's files, and no `backend.tf`
2. `bundle-copy` reports the tools current and checked, and the card unmounted

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: Install from the card on a laptop

Take 0E to a laptop. Unzip the bundle off the card, and follow `tools/README.txt`.

**Verify:**

1. The providers install from the card, with no download, and Terraform runs
2. In `bndltest/infra/`, `terraform init -backend=false` and `terraform validate` succeed

**Undo:** none needed: it changes only the laptop's Terraform plugin folder

### Step 5: Clear the card and revoke the test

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

Steps 3 to 5's checks are the acceptance: a real admission's bundle and tools on a site card,
installed from on a laptop, then cleared and revoked.

## Undo

### Undo Step 3

`make unadmit NAME=bndltest` if it did not run, and `make bundle-clear` with 0E in the reader.

### Undo Step 2

Revert mgmt#164 and pull again: the bundle goes back to the walkthrough and the root. A `tools/`
folder already on a card does no harm and can be deleted by hand.

### Undo Step 1

A published release stays. To put the old scripts back in the Builder's tree, check out `v0.13.0`
and `make stage`; `provider/0.13.1/` can stay, unused.

## To close

**This change closes when every item below is done.** One line each: the steps and the check.

- [x] Step 1: Release and stage provider 0.13.1
- [x] Step 2: Update the Builder
- [x] Step 3: A test bundle onto card 0E
- [ ] Step 4: Install from the card on a laptop
- [ ] Step 5: Clear the card and revoke the test
- [ ] Verification: the deevnet provider installed from the card and `terraform validate` passing on a laptop
- [x] The Software Catalog's `terraform-provider-deevnet` row says v0.13.1

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| 2026-12-09 | 1 | provider#41 renamed the changelog section; `v0.13.1` tagged, released on GitHub with the six zips, `SHA256SUMS` and the four scripts, and staged: the Builder's `install-provider.sh` defaults to 0.13.1 and skips a missing grafana |
| 2026-12-09 | 2 | Nothing to pull: the Builder's `deevnet.mgmt` was already at mgmt#164's merge, and `make help` shows `bundle-copy` with `TOOLS=0` |
| 2026-12-09 | 3 | `make admit NAME=bndltest` (OpenBao open); the zip holds `bndltest/infra/` with tdemo's files and no `backend.tf`. `bundle-copy` to 0E: labelled `BNDLTEST`, tools current and checked |
| 2026-12-09 | 3 again | After the Terraform uplift below, `bundle-copy` again: Terraform 1.17.3 and provider 0.13.1, 258 MB, checked; 1.16.4 gone from the card |

### Departures from the plan

- **Terraform 1.16.4 became 1.17.3 in the tenant downloads, at the owner's request.** The laptop for
  Step 4 already had 1.17.3, HashiCorp's current release, and the card's 1.16.4 reported itself out
  of date. [inventory#167](https://github.com/deevnet/ansible-inventory-deevnet/pull/167) moved the
  pins and checksums; `deevnet.builder site.yml --tags fetched-artifacts` fetched 1.17.3 onto both
  artifact servers, checked against HashiCorp's `SHA256SUMS`. tdemo asks for `>= 1.5`, and
  `bundle-copy` takes the newest Terraform in the tree, so nothing else changed. The Software
  Catalog's tenant Terraform rows say 1.17.3

## Follow-ups

- [x] The site's tenant downloads serve the 0.13.1 scripts and Terraform 1.17.3 after the next push of the Builder's tree (the `tenant_downloads` role); until then they serve 0.13.0's scripts, which still install both providers, and Terraform 1.16.4.
  Done by 2026-12-22: [CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/) rebuilt the downloads host from the Builder's tree, and a dry run of the role found nothing left to send.
