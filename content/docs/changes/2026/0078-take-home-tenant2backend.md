---
title: "CHG-0078: The Take-Home Tool Renamed tenant2backend"
weight: -78
---

# CHG-0078: The Take-Home Tool Renamed tenant2backend

| | |
|---|---|
| **Date** | 2026-11-19 |
| **Change type** | Deployment |
| **Classification** | Structural |
| **Status** | **Complete, 2026-12-13.** Every take-home image carries `tenant2backend`, passed its self-test, and is in the tenant downloads with its sha256 matching; the Pi image last, after it ran on the EdS Pi |
| **Window** | 2026-11-19 onward. Built and proven on the Builder and a Pi of the Pi lab; the publish crosses the core router throttled, with the owner present |
| **Site** | mobile |
| **Systems** | The artifact server on the Builder; every take-home image (Pi, virtual machine for amd64 and arm64, OVA, VHDX, ISO); the tenant downloads on `dv02obs001v01` |
| **Automation** | `deevnet-provisioning-api`, `deevnet-image-factory`, and EdS's backend image build |
| **Risk** | Medium. Nothing changes on Deevnet's hosts but the artifact server and the tenant downloads, but every published image is replaced. Most likely to go wrong: a unit or path missed by the rename, caught by the self-test; and the push, which is throttled |
| **Related changes** | [CHG-0074](/docs/changes/2026/0074-take-home-vm-image/), [CHG-0075](/docs/changes/2026/0075-take-home-installer-iso/), [CHG-0076](/docs/changes/2026/0076-take-home-virtualbox-hyper-v/), [CHG-0077](/docs/changes/2026/0077-take-home-utm/) (the images rebuilt), [CHG-0025](/docs/changes/2026/0025-tenant-downloads/) (tenant downloads) |
| **Related runbooks** | [Take Your Tenant Home](/docs/runbook/tenant/take-it-home/) |

---

## Summary

The take-home backend's management tool, `deevnet-kit`, becomes `tenant2backend`, and its files,
units and group take the noun `backend`, as
[ADR-0045](/docs/architecture/decisions/tenant-model/0045-take-home-tool-owners-name/) proposes.
The app contract keeps Deevnet's names. Every take-home image is rebuilt with the new name and
published again. This is the fifth version of
[Take-Home Media](/docs/roadmap/infrastructure/tenant-services/take-home-media/).

## Goal

- `tenant2backend` released, with its `backend` files, and `deevnet-kit` kept as an alias that
  says the new name.
- Every image rebuilt with it, each passing the self-test.
- EdS's backend image builds on the new Pi image.
- Every image in the tenant downloads with its sha256, and the docs naming `tenant2backend`.

## Scope

**In scope:**
- **The tool:** the command, `/etc/backend`, `/opt/backend`, the `backend-*` units, the `backend`
  group, `backend.txt` on a Pi card (an old `deevnet-kit.txt` still read), and `backend-ca.pem`.
- **The images:** the Pi image, the virtual machine for amd64 and arm64, the OVA, the VHDX and the
  ISO.
- **EdS:** its backend build accepts the new names.
- **Publish and docs:** every image under `tenant/`, the tenant guide, Deevnet Software and the
  Software Catalog.

**Out of scope:**
- The app contract: `DEEVNET_TENANT`, `X-Deevnet-Partition`, the data source UIDs.
- The log bridge's and the PKI tools' names.
- Backends already flashed: there is no upgrade in place, so they keep `deevnet-kit`.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| A path, unit or group still under the old name | Every image | The self-test on every rebuilt image, and a search of the play and the kit for the old name |
| An owner's card set up by the old instructions | A Pi card | `deevnet-kit.txt` is still read, and the alias still works |
| EdS's build checks for the old unit and help | EdS | EdS accepts both names before the new Pi image is published |
| The push hangs the core router | Network | Throttled and detached, with the owner present |

## Prerequisites

- [x] Take-Home Media v1 to v4 (CHG-0074 to CHG-0077)
- [x] ADR-0045, Proposed

## Procedure

### Step 1: The tool ✅

`tenant2backend` in `deevnet-provisioning-api`: the command, its files and the alias, released and
staged on the artifact server.

**Done 2026-11-19.** `deevnet-provisioning-api` #83 renamed the command and its files, kept
`deevnet-kit` working for one release, and reads a card's `deevnet-kit.txt` when `backend.txt` holds
no setting. Released as **v0.28.0** (#84), and staged for arm64 and amd64.

### Step 2: The images and EdS ✅

The configuration play installs `tenant2backend`, its units, paths and group, and the alias; every
image target pins the new release. EdS's backend build accepts the new names.

**Built 2026-11-19, from a test build of the tool** (`v0.27.0-1-g06d5e2c`), before its release: the
virtual machine for amd64 and arm64, the ISO, the OVA and the VHDX, by
`deevnet-image-factory` #50, with no ping to the core router missed during the builds. The Pi image
is building. EdS's build
takes either name (EdS #123): it finds which the base carries, and its scripts on the card choose
at run time.

**The Pi image, 2026-12-08:** rebuilt on the take-home base with `tenant2backend` **v0.32.0**,
whose self-test and restarts leave a turned-off service alone; sha256 `ddcd023c…fa66`. EdS #123
merged on 2026-12-10, and EdS's backend image built on this base on 2026-12-08 and again from EdS
`61e11f8` on 2026-12-12 (sha256 `44697d58…63d8`, EdS CHG-0050 Step 1).

### Step 3: Prove them ✅

Every image rebuilt: the virtual machines and the ISO in qemu on the Builder, the Pi image on a Pi
of the Pi lab. Setup, the self-test every check, and the alias.

**Five of six proven on 2026-11-19**, each booted as its hypervisor boots it, through a throwaway
24 GB overlay:

| Image | Firmware | First boot | Self-test | `deevnet-kit status` |
|---|---|---|---|---|
| Virtual machine, amd64 | SeaBIOS | setup on the console; root grown to 24 GB | 27 of 27, and again by hand | works, and says the new name |
| ISO, installed to a 24 GB disk | OVMF with Secure Boot on | the same | 27 of 27, and again by hand | the same |
| OVA | SeaBIOS, AHCI, e1000 | the same | 27 of 27, and again by hand | the same |
| VHDX | OVMF with Secure Boot, SCSI | the same | 27 of 27, and again by hand | the same |
| Virtual machine, arm64 | edk2, emulated | the same | 27 of 27, and again by hand | the same |

On each, every `backend-*` unit is present, `/etc/backend` and the `backend` group exist, and
`/etc/deevnet-kit` does not.

**The same five, rebuilt from v0.28.0** by `deevnet-image-factory` #50 as merged, passed again the
same way: the ISO installed and checked what it wrote, and every image's self-test passed 27 of 27
at first boot and by hand, with `deevnet-kit` a link that says the new name. **The Pi image is proven on the new production EdS Pi**, the owner's
choice, and is published then.

**The Pi image, proven 2026-12-13** on the EdS Pi `dv01rpi001p01` (a Pi with 7.8 GB), carrying
EdS's backend image built on it, by EdS CHG-0050:

| When (UTC) | What happened |
|---|---|
| 14:51 | First boot with no one at it: the card's `backend.txt` read (not `deevnet-kit.txt`), the login made, then the CA and the broker accounts. `tenant2backend status` shows the six services EdS turns off as `off (disabled)`; 510 MB used with the rest up |
| 14:52 | `tenant2backend cert request` asks for `mqtt`, `logs`, `grafana`, `metrics`, `ntfy` and `s3` |
| 15:11 | `cert install` refused a certificate naming only `mqtt`, `logs`, `grafana` and `console`, and said which names were missing. The tenant's Terraform named the other three, and the owner applied it |
| 15:15 | Installed. `status` trusts the Deevnet Root and names every endpoint `*.eds.deevnet.net` |
| 15:15–15:21 | Three devices made for the old card, trusting the Deevnet Root, reconnected with no cable once `account rm` then `account add --password-file -` put back their passwords: the first seven seconds after `cert install` |
| ~15:35 | `sudo tenant2backend selftest`: **all 15 checks passed; 12 off with their services** (vmstorage, vminsert, vmselect, Alertmanager, ntfy and the alerting, and the checks that need them) |

Then `sudo deevnet-kit status`: the note that `deevnet-kit` is now `tenant2backend` and goes in
the next release, then the tenant, the Deevnet Root and the `*.eds.deevnet.net` endpoints.

**Found, for follow-up:** a Deevnet certificate must name all six services even on a card that
turns some off (intended, so a service turned on later needs no new certificate), but `cert
install`'s refusal reads like a chain failure when a name is missing; and `account add`'s help does
not say that an account must be removed first, that names and topic patterns are given without the
tenant's prefix, or that a pattern is required; and `status` without `sudo` stops at "open
/etc/backend/kit.json: permission denied" instead of saying to use `sudo`.

### Step 4: Publish ✅

Every image under `tenant/` with its sha256, pushed throttled and detached; the tenant guide,
Deevnet Software and the Software Catalog name `tenant2backend`.

**Five of six published 2026-11-19.** The previous images were kept on the Builder first, outside
the web root. `make vm-backend-publish`, `vm-backend-arm64-publish`, `vm-formats-publish` and
`iso-backend-publish` staged the five on the artifact server, and a detached `rsync` at 1 MB/s
carried `tenant/vm` and `tenant/iso` to `dv02obs001v01`, 09:04 to 09:48 EST, over one SSH
connection, with a watchdog pinging the core router every second: 2,599 pings, none missed. Only
2.7 GB of the 6.7 GB crossed, since much of each image matched the one it replaced. `sha256sum -c`
passed on the observability store for all five, and `downloads.mobile.deevnet.net` serves each at
its full size with the sha256 built. The tenant guide and Deevnet Software went in with docs #467,
and the Software Catalog with this step. **The Pi image is published once the new production EdS
Pi has run it.**

**The Pi image published 2026-12-13**, the build of 2026-12-08 (`tenant2backend` v0.32.0, sha256
`ddcd023c…fa66`) that ran on the EdS Pi. The image it replaced (2026-11-16, `deevnet-kit` v0.26.0)
was kept on the Builder first, outside the web root, with its sha256 checked.

| When (UTC) | What happened |
|---|---|
| 17:25 | `make pi-backend-publish`: the image and its sha256 in the Builder's tree, the sha256 the build's |
| 17:26–17:28 | `site.yml --tags tenant-downloads --limit dv02obs001v01`, detached, rsync at `--bwlimit=10m`: `ok=34 changed=1 failed=0`. A watchdog pinged the core router every second from 17:26:11 to 17:28:07: 114 pings, none missed |
| ~17:28–17:33 | A check that downloaded the whole image back from the tenant downloads, across the core router at up to 10 MB/s, hung the router about 460 MB in. The check was stopped, and the owner restarted the router ([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/#recurrences)). The push had already finished |
| 18:21 | On `dv02obs001v01`, `sha256sum -c` passes, 1,059,672,956 bytes. `downloads.mobile.deevnet.net` serves the image at that length, and its `.sha256` is the build's |

The Software Catalog's `pi-backend` row names `tenant2backend` v0.32.0 with this step.

## Verification

- On every rebuilt image, first boot runs `tenant2backend`, every `backend-*` unit is active, and
  `sudo tenant2backend selftest` passes every check.
- `deevnet-kit status` works and says the tool is now `tenant2backend`; a card with only
  `deevnet-kit.txt` takes its settings.
- EdS's backend image builds on the new Pi image.
- The published files' sha256s match the ones built.

## Undo

Publish the previous images again: each is kept on the artifact server until this change closes.
The tool's release is additive.

## To close

**This change closes when every item below is done.**

- [x] Step 1: `tenant2backend` released, with its alias
- [x] Step 2: the images and EdS take the new names
- [x] Step 3: every image proven
- [x] Step 4: published, and the docs name `tenant2backend`
