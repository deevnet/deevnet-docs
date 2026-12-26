---
title: "Patching"
weight: 1
aliases:
  - /docs/runbook/lifecycle/patching/
  - /docs/runbook/patching/
---

# Patching

Day 2 maintenance and security updates for substrate hosts.

---

## How patching is done today

No role or playbook applies updates. A patch is a change, and goes through
[Change Management](/docs/policies/change-management/) like any other: a change record, the
update applied to the host, and verification afterwards. How a patch is chosen is
[Vulnerability Management](/docs/policies/risk-management/vulnerability-management/).

| What | Where it comes from | Procedure |
|------|---------------------|-----------|
| OS packages, at install | The staged install tree on the artifact server — no internet needed | [Build a Management-Hypervisor VM](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/) |
| OS packages, after install | Public Fedora mirrors — the host needs internet access | Per change record. The two builders one at a time, the [standby builder](/docs/runbook/substrate/lifecycle/standby-builder/#one-builder-at-a-time) first |
| Proxmox VE (every hypervisor) | Proxmox's Debian repositories, in place. A major version is only reached through the one before it, following Proxmox's upgrade path (`pve8to9` before 8 → 9). On a node that boots the network first (`proxmox_node_pxe_first`), an upgrade of its shim or GRUB puts the disk's UEFI entry first again: run `deevnet.builder` `site.yml --limit <node> --tags boot-order` before rebooting it ([CHG-0111](/docs/changes/2026/0111-test-bench-proxmox-9-3/)) | Per change record; the 8 → 9 move was the [Hypervisor Uplift](/docs/roadmap/site-work/mobile/hypervisor-uplift/plan/) |
| OPNsense (core router) | OPNsense's firmware updates, in place, one major release after another in order | [Core Router Patch](/docs/runbook/substrate/lifecycle/core-router-patch/), a change record each time |
| Omada controller | A staged image on the artifact server | [Omada Controller Upgrade](/docs/runbook/substrate/lifecycle/omada-controller-upgrade/) |
| Services in containers on the service VMs (OpenBao, PowerDNS, PostgreSQL, VerneMQ, the log and metrics stores, Alertmanager, ntfy, Grafana, silo, nginx) | A staged image on the artifact server, mirrored or built by `deevnet-container-image-factory` | [Service Container Upgrade](/docs/runbook/substrate/lifecycle/service-container-upgrade/), a change record each time |
| Switch and AP firmware | Firmware staged on the artifact server | Per change record: [CHG-0006](/docs/changes/2026/0006-access-switch-firmware-upgrade/) (switch), [CHG-0005](/docs/changes/2026/0005-wireless-ap-firmware-and-adoption/) (AP) |

---

## Never unattended

**The hypervisors, the core router, switch and AP firmware, and OpenBao are patched only with the
operator present, under a change record.** On each, a failed update can cut the operator off, or
leaves something down that only the operator can bring back.

| What | Why it waits for the operator |
|---|---|
| Hypervisors | A kernel update takes effect only at a reboot, which takes every guest on the node down with it. There is no way back to the old packages, only to the old kernel ([CHG-0127](/docs/changes/2026/0127-hypervisors-debian-point-kernel-7-0-14-35/)) |
| Core router | Every segment and the internet path run through it, so a failed update can cut off the operator who would repair it. Its configuration is backed up before and after ([Core Router Patch](/docs/runbook/substrate/lifecycle/core-router-patch/)) |
| Switch and AP firmware | The switch's reboot drops every wired path, the Builder's included ([CHG-0006](/docs/changes/2026/0006-access-switch-firmware-upgrade/)). AP firmware can be irreversible, and an AP that does not come back needs someone beside it ([CHG-0119](/docs/changes/2026/0119-ap-firmware-1-3-13/)) |
| OpenBao | A restart seals it, and the Deevnet API answers 503 until the operator opens a work session. Once a new release line has opened the store, putting the old image back may not undo it ([CHG-0104](/docs/changes/2026/0104-openbao-2-7-3/)) |

---

## Updates waiting

**The update watcher on the Builder asks every substrate host once a day what updates it has
waiting, and says so at login.** It runs as `deevnet-watch`, whose key each host pins to one
read-only check ([CHG-0082](/docs/changes/2026/0082-update-watcher/)).

| What | Where |
|---|---|
| Everything waiting now | `/srv/updates/latest.txt`, rewritten each run |
| What was new on a day | `/srv/updates/YYYY-MM-DD.txt` |
| The banner | Printed in every interactive login shell on the Builder: the scoreboard below, headed by what is new since the last acknowledgement, or "nothing new" |

**The scoreboard counts what waits on each system**, grouped as service VMs, Builder, hypervisors and
network and firmware, and (v3) upstream, and marks `new` the systems with news not yet acknowledged. `latest.txt` and each day's report
open with it too.

```text
                Major  Minor  Security
Service VMs
  dv02idn001v01     1    139        56  new
  dv02obj001v01     -      -         -
Builder
  dv00bld001p01    17    561       239  new
Network and firmware
  dv02cor002p01     -      1         -  new  OPNsense 26.7.10
Total              ...
```

| Column | Counts |
|---|---|
| Major | updates that change the epoch or the first version field: kernel 6.17 to 7.3. A first field that is a date (linux-firmware, tzdata) does not count; an OPNsense release line does |
| Minor | every other update. Major and Minor together are every update waiting |
| Security | the updates, of either kind, that fix a security advisory |

A system that does not answer, or answers without saying what is waiting, shows as `no answer`.

What counts as new: a security update, a host that had nothing waiting and now has, a new OPNsense
point release or line (from OPNsense's published releases, against the newest discovery report), new
firmware for a device the Omada controller manages, a system that stopped answering, and anything
still waiting after 30 days. The hypervisors are listed but are not news: Proxmox VE notifies its own.

### Upstream releases

**What can't report its own updates is watched at the source, against the version discovery last
saw** ([CHG-0103](/docs/changes/2026/0103-upstream-watch/)). The container images, the Omada
controller and Deevnet's own releases are compared with their upstream tags; their GitHub security
advisories are read for the version in use; and each line in use has its end of life checked,
from endoflife.date or the vendor. The sources are in the
[Software Catalog](/docs/platforms/software-catalog/)'s Release source and Advisory source columns.
Run `make discover` after an upgrade, or the watcher keeps comparing against the old version.

The scoreboard adds an `Upstream` group, a row per item behind its source: Major is a newer release
line, Minor a release in the line in use, Security the advisories affecting it. `latest.txt` adds
the end of life of every line in use, marked when within six months or past, and the hand-checked
list.

What counts as new: a release newer than the running one, an advisory affecting the running version
(all of an item's advisories together, news again when a newer one is published), a line within
six months of its end of life, and a hand check that is due.

**Each finding is triaged once, as the [Discovery](/docs/policies/lifecycle-management/discovery/)
policy defines it.** The banner counts the findings not yet triaged. The outcome is recorded on the
Builder in `/srv/updates/triage.json`; a finding triaged `nothing` is not shown again.

```bash
make update-watch-triage                                   # list what is left to triage
make update-watch-triage ITEM='OpenBao' VERSION=2.6.6 OUTCOME=patch NOTE='next cycle'
make update-watch-triage ITEM='OpenBao' VERSION=advisories OUTCOME=advisory NOTE='fixed by 2.6.6'
```

| Outcome | Goes to |
|---|---|
| `patch` | A patch within the line: the patch cycle, or a change of its own if urgent |
| `new-line` | Evaluation, then an upgrade change |
| `end-of-life` | Plan the upgrade or retirement, with a date |
| `archived` | A risk entry and a replacement decision |
| `advisory` | Vulnerability Management assesses and records it |
| `nothing` | Noted as seen |

**What has no feed is checked by hand**: the access switch's firmware, and the Dell and AOOSTAR
BIOSes. After looking, set the entry's `latest` and `checked` in the inventory's
`mobile/group_vars/update_watchers.yml` (`update_watch_hand_checked`) and run `make update-watch`.
The watcher reports a newer `latest` against what discovery saw, and says when a check is more than
30 days old.

**Claude reads the same report through read-only tools**, and answers "what needs patching?" most
urgent first: [Patch Tools for Claude](/docs/runbook/substrate/lifecycle/patch-tools-for-claude/).

In `ansible-collection-deevnet.builder`:

```bash
make update-watch-show      # print the scoreboard from the last run
make update-watch-ack       # the news is read: the banner stays, saying nothing new
make update-watch-now       # run it now, instead of waiting for the timer
make update-watch-dry-run   # print what it would write, writing nothing
make update-watch-triage    # record how an upstream finding was triaged (above)
```

---

## What is not covered

**Post-install updates need the internet.** There is no local package mirror, so an air-gapped site
cannot patch its hosts. The options (accept internet access, a full local mirror at roughly 200 GB
per Fedora release, or security updates only) are recorded in the
[Substrate package mirror](/docs/platforms/evaluations/software/management-plane/package-mirror/)
candidate.

**There is no patch cycle yet.** A monthly cycle in a fixed order, a procedure and a way back for
each kind of host, unattended security updates where that is safe, and knowing when a patch is
needed are the [Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/)
roadmap project.
