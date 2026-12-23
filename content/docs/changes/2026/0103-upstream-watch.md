---
title: "CHG-0103: The Upstream Watch"
weight: -103
---

# CHG-0103: The Upstream Watch

| | |
|---|---|
| **Date** | 2026-11-28 |
| **Change type** | Deployment |
| **Classification** | Structural |
| **Status** | **In Progress.** Steps 1 to 5 done 2026-11-28, every source answering with the watcher's own GitHub token, and the first run's findings triaged. The daily run has since worked on its own: it found the advisories behind [CHG-0125](/docs/changes/2026/0125-openbao-2-7-4/) and [CHG-0126](/docs/changes/2026/0126-victoriametrics-1-158-0/). Waiting on three of the four hand checks, the BIOSes; the access switch's was done 2026-12-12 |
| **Window** | No outage. Half an hour, operator at the Builder, then the triage |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the update watcher, and the patch tools for Claude) |
| **Automation** | `deevnet.builder`: role `update_watch` (`make update-watch`), role `patch_mcp` (`make patch-mcp`), `make update-watch-triage`. `deevnet.mgmt`: `make discover`. Inventory: `update_watch_hand_checked` in `mobile/group_vars/update_watchers.yml` |
| **Risk** | Low. Nothing changes on any host the watcher asks. Most likely to go wrong: GitHub's unauthenticated rate limit refuses the advisory requests, shown as `not checked` on the scoreboard |
| **Related changes** | [CHG-0082](/docs/changes/2026/0082-update-watcher/) (the watcher this extends), [CHG-0089](/docs/changes/2026/0089-patch-tools-for-claude/) (the patch tools) |
| **Related incidents** | None |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/), [Patch Tools for Claude](/docs/runbook/substrate/lifecycle/patch-tools-for-claude/) |

---

## Summary

**The operator is to be told when upstream moves on for what can't report its own updates**
([Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/) v3). The update
watcher already hears from every host's package manager, the Omada controller and OPNsense's
releases. The container images, the Omada controller's own version, Deevnet's own releases, the
switch firmware and the BIOSes say nothing, and no end of life is watched but the hosts' Fedora.

This change deploys the watcher's upstream checks. Once a day, against the version the newest
discovery report saw on each system:

- **Releases** from each item's source: its git tags (`git ls-remote`, which no rate limit counts),
  Docker Hub's tags for the Omada controller image, endoflife.date for PostgreSQL.
- **Security advisories** from GitHub, for the version in use, one request a repository.
- **End of life** of each line in use, from endoflife.date or the vendor's own statement
  (PowerDNS), reported once within six months of it, or past it.
- **A hand-checked list** for what publishes no feed: the latest version found and the day it was
  looked, with a reminder when a look is more than 30 days old.

Each finding is triaged once (`make update-watch-triage`), and the outcome kept on the Builder in
`/srv/updates/triage.json`. The patch tools for Claude gain `upstream_releases`. No credential is
added: every source is public.

## Goal

- Every upstream source answers: no `not checked` row on the scoreboard.
- The first run's findings are reported once; a second run reports nothing new.
- Every finding of the first run is triaged.
- The timer runs the next day on its own.

## Scope

**In scope:** the watcher, its configuration and the patch tools on the Builder; the hand-checked
list in the inventory.
**Out of scope:** applying any update the watch finds (Patch Management v4's cycle, or a change of
its own); the Pi, take-home and tooling items, which have no sources recorded yet.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| GitHub refuses advisory requests past 60 an hour | the Builder's address | About ten a run, each repository once; a refused source shows as `not checked`, once per outage, and its earlier findings are kept |
| A finding is wrong because discovery is old | the report | It compares with the newest discovery report; Step 1 makes one; the report names its date |
| An advisory's version range is read wrongly | the report | A patched version in the running line overrides the range; an unreadable range is reported for 180 days, marked unclear; triage settles it |
| The watcher reaches out further than before | the Builder | Public HTTPS and git only, as the OPNsense check already does; no credential is sent |

## Prerequisites

- [ ] The pull requests for `deevnet.builder`, the inventory and this record merged
- [ ] GitHub's rate limit not spent from the Builder: `curl -s https://api.github.com/rate_limit` shows `remaining` above 20

## Procedure

### Step 1: A fresh discovery report

**Run** (in `ansible-collection-deevnet.mgmt`): `make discover`

**Verify:** `/srv/discovery/` holds today's report, and every system answered.

### Step 2: The watcher

No outage.

**Run** (in `ansible-collection-deevnet.builder`): `make update-watch`

**Verify:** `/etc/deevnet/update-watch.json` holds `upstreams` and `hand_checked`;
`systemctl list-timers deevnet-update-watch.timer` still lists the timer.

### Step 3: The patch tools

**Run:** `make patch-mcp`

**Verify:** `deevnet-patch-mcp --self-test` lists `upstream_releases` as read-only, and every call
passes.

### Step 4: A dry run

**Run:** `make update-watch-dry-run`

**Verify:** the scoreboard has an `Upstream` group with no `not checked` row; `latest.txt`'s end of
life section lists every line in use.

### Step 5: The first real run

**Run:** `make update-watch-now`, then again.

**Verify:** the first run reports the upstream findings as new and the banner counts them to triage;
the second logs `0 new`.

### Step 6: Triage, and the first hand checks

**Run:** `make update-watch-triage` to list the findings, then one `make update-watch-triage
ITEM=… VERSION=… OUTCOME=… NOTE=…` each. An advisory that the operator judges urgent opens its own
change. Then look up the access switch's firmware and the three BIOSes, and set each entry's `latest`
and `checked` in the inventory; `make update-watch`.

**Verify:** `make update-watch-triage` lists nothing left; the next run says no hand check is due.

## Verification

The four points under Goal, the last the next day: `systemctl list-timers` shows the timer ran, and
`journalctl -u deevnet-update-watch` logs `0 new` and `0 to triage`.

## Undo

Revert the `deevnet.builder` pull request and `make update-watch` and `make patch-mcp`: the v2
watcher ignores the new configuration. Remove `/srv/updates/triage.json` and
`/var/lib/deevnet-watch/http-cache.json`.

## To close

**This change closes when every item below is done.**

- [x] Step 1: a discovery report from the day of the change
- [x] Step 2: the watcher deployed with its upstream sources and the hand-checked list
- [x] Step 3: the patch tools deployed, `upstream_releases` passing its self-test
- [x] Step 4: a dry run with every upstream source answering
- [x] Step 5: the first run's findings reported once; a second run finds nothing new
- [x] A run with every advisory source answering: a GitHub token for the watcher, or an allowance not spent by others
- [ ] Step 6: every finding of the first run triaged, and the four hand checks done
- [ ] Verification: the timer's first run on its own, nothing new and nothing to triage
- [ ] Patch Management v3's tasks marked done, and its milestone waypoint dated

## Outcome

**Steps 1 to 5 ran on 2026-11-28 from the Builder, the operator's session supplying the vault.**
The pull requests were open, not merged: the plays ran from their branches. Times are to the
minute from the session, except Step 5's, which are the watcher's journal.

| When | Steps | What happened |
|---|---|---|
| 14:04 | Step 1 | `make discover`: every system answered. One mismatch: the Deevnet API runs v0.30.0, deployed by [CHG-0101](/docs/changes/2026/0101-vm-profile-verified-and-watched/) on 2026-11-27, while its catalog row said v0.28.1. The row is corrected with this change |
| 14:05 | Step 2 | `make update-watch`: the watcher, its configuration (20 upstream entries, 4 hand checks) and its unit. No failure |
| 14:06 | Step 3 | `make patch-mcp`. The self-test lists `upstream_releases` as read-only; it failed only on the v2 report still in place, and passed after Step 5 |
| 14:07 | | The access switch's firmware page has moved to Omada's support site; the hand-checked list points there now |
| 14:09 | Step 4 | The dry run: every source answered, advisories included. The scoreboard's `Upstream` group listed 12 items behind |
| 14:10 | Step 5 | The first run: `34 new; 34 pending in the notice; 18 to triage`. Every advisory request was refused, `403: rate limit exceeded`: the unauthenticated allowance, reset two minutes before, was spent again. Nothing on the Builder but the watcher asks GitHub's API; `code_search`, which the watcher never calls, was spent too |
| 14:11 | Step 5 | The second run: `0 new; 34 pending in the notice; 18 to triage` |
| 15:20 | | The watcher's own GitHub token in the vault; `make update-watch`, `make update-watch-now`: every source answered, and the advisories arrived: OpenBao 20 (1 critical, 8 high, all fixed in 2.6.6), vmauth 3 (medium, fixed in 1.154.0), Grafana 2. 21 to triage |
| 15:35 | Step 6 | All 21 triaged by the operator's decision: 15 `patch`, 3 `end-of-life` (OpenBao 2.6, nginx 1.29, PowerDNS 4.9), 3 `new-line` (nginx, Grafana 13.3, PostgreSQL 19), 2 `advisory` (OpenBao, vmauth) and 1 `nothing`: Grafana's two advisories date from 2022 and 2023 and record no fixed version, so their open ranges match every later release. The triage list still showed them until the next run; it now reads `triage.json` too |
| 15:42 | | A run: `0 new; 37 pending in the notice; 0 to triage` |

What the first run reported: the AP's firmware 1.3.13 (as v2 found); newer releases for eleven
upstream items, five of them in a newer line; OpenBao 2.6 and nginx 1.29 past end of life, and
Grafana 13.2 within six months of it; the four hand checks due, never done.

### Departures from the plan

- **The plays ran from the pull requests' branches**, not merged `main`.
- **An optional GitHub token was added.** The site's public address is shared, and GitHub's
  unauthenticated allowance cannot be counted on. `update_watch_github_token`
  (`vault_update_watch_github_token`), a fine-grained token with no permissions for the watcher
  alone, gives it its own; without one the watcher asks unauthenticated, as before.
- **OpenBao's advisories are urgent.** One critical (remote code execution) and eight high are fixed
  in 2.6.6, and the 2.6 line is past end of life: a change of its own, not the monthly cycle.
- **The hand checks could not be done from the session.** Dell's and TP-Link's download pages need a
  browser, and AOOSTAR's refused the request; the operator looks them up.

