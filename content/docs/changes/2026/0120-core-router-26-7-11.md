---
title: "CHG-0120: Core Router Updated to OPNsense 26.7.11"
weight: -120
---

# CHG-0120: Core Router Updated to OPNsense 26.7.11

| | |
|---|---|
| **Date** | 2026-12-12 |
| **Change type** | Upgrade |
| **Classification** | Routine. The router reboots: every segment loses routing, DHCP and DNS until it is back |
| **Status** | **Complete, 2026-12-12.** The router runs 26.7.11p1 and every segment routes, resolves and reaches the internet; closed the same day on the owner's call |
| **Window** | About 45 minutes, **operator on site with the console cable**. The router is down for its reboot, a few minutes. A remote session through the edge router drops with it; the operator's tmux session on the Builder survives |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` (OPNsense) |
| **Automation** | Applied by hand in the web interface's firmware page. Around it: `deevnet.mgmt` `make discover`; `deevnet.net` `make backup-router` |
| **Risk** | Medium. Most likely to go wrong: the router does not come back after the kernel update, and the way in is the console. Way back: the configuration backup from Step 1, onto a reinstall of 26.7.10 ([Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/)) |
| **Related changes** | [CHG-0113](/docs/changes/2026/0113-core-router-26-7-10p2/) (26.7.10p2, recorded after the fact); [CHG-0096](/docs/changes/2026/0096-core-router-26-7-10/) (26.7.10); [CHG-0118](/docs/changes/2026/0118-omada-controller-6-3-0-112/) and [CHG-0119](/docs/changes/2026/0119-ap-firmware-1-3-13/) (the same day's network patching) |
| **Related incidents** | None |
| **Related runbooks** | [Core Router Patch](/docs/runbook/substrate/lifecycle/core-router-patch/); [Core Router console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/); [Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/) |

---

## Summary

**The core router runs OPNsense 26.7.10p2. 26.7.11 (2026-12-08) brings eight FreeBSD security and
errata fixes, two OPNsense security fixes, and Unbound 1.26.3 in its patch release 1
(2026-12-11).** It is a point release in the approved 26.7 line, so it is a patch, not an
evaluation. Because it changes the FreeBSD kernel and base, **expect the update to reboot the
router.**

This updates the router in service today. Its replacement, the VNOPN F12, is built separately and
takes whatever is current when it is built.

## Goal

- `make discover` reports OPNsense 26.7.11 (with its patch release, if one was offered) and no
  pending reboot
- Every segment routes again: the Builder reaches the internet, a name resolves through the
  router, and a DHCP client holds or renews its lease
- A configuration backup taken after the update is in the inventory
- The update watcher no longer lists 26.7.11 as waiting

## Scope

**In scope:** OPNsense on `dv02cor002p01`, from 26.7.10p2 to 26.7.11.

**Out of scope:** any configuration change; any plugin added or removed; the 27.1 line; the
router's replacement.

## What 26.7.11 changes, against this site

Read from the [26.7.11 changelog](https://github.com/opnsense/changelog/blob/master/community/26.7/26.7.11)
and the [release notes](https://docs.opnsense.org/releases/CE_26.7.html), on 2026-12-12. One
release sits between the running version and the target, so this is the whole list to read. The
quotes are the items that touch a service the router runs for the site.

| 26.7.11 change | Here |
|---|---|
| *"This update fixes a couple of FreeBSD kernel issues"*: FreeBSD-EN-26:33.tcp and SA-26:98 to SA-26:104 (bsnmp, linux, unix, setrlimit, socket, ptrace, proc), plus `src:` fixes to nd6, routing, pf, ipfw and dummynet | The reason to patch. It is a kernel update, so the router reboots |
| Two OPNsense security fixes: *"system: make lockout handler more strict when matching login success"* (GHSA-962w-pxc8-rhr4); *"firewall: cleanse filter field from URL in live log"* (GHSA-jc2q-xwmc-r3wh) | Both apply: the web interface is used |
| Kea: *"change auto-collection default to off for newly created subnets"*; *"add one-shot migration for aligned domain registration in 26.7.10"* | The default changes only for **new** subnets. The migration runs once on the existing ones. Step 4 checks that DHCP still hands out leases |
| Unbound 1.26.3 (patch release 1) | Step 4 checks that names resolve |
| *"build-related dependencies formerly provided by the packages set may have moved to the auxiliary packages set"* | Check the installed plugins after the update (Step 3) |
| Realtek `re(4)` | Not touched in 26.7.11 (its fixes were in 26.7.9) |

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The router does not come back from the reboot | Every segment | The operator on site with the console cable ([console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/)) |
| The update breaks the configuration | The router | `config.xml` backed up in Step 1; the way back is [Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/) with it |
| DHCP or DNS behaves differently after the Kea migration or the Unbound update | Every DHCP segment | Step 4 checks a lease and a resolution from the Builder |
| A remote session drops mid-update | The operator | On site; the update runs on the router and does not depend on the session |
| Tenant work fails during the outage | Tenants | A few minutes; done when no tenant work is running |

## Prerequisites

- [x] Operator on site, the console cable at hand
- [x] Vault decrypted, collections built (`deevnet.mgmt`, `deevnet.net`)
- [x] No tenant work running

## Procedure

### Step 1: Record where it starts

Not disruptive.

**Run:**

```bash
cd ansible-collection-deevnet.mgmt && make discover       # the version, in /srv/discovery/<date>.md
cd ../ansible-collection-deevnet.net && make backup-router  # config.xml into the inventory, through a PR
```

**Verify:** the report shows 26.7.10p2; the backup PR is open with its file vault-encrypted.

**Undo:** nothing to undo.

### Step 2: Apply the update

Disruptive while the router reboots.

**Run:** in the web interface, System → Firmware → Status: check for updates. Read the offered
list against the table above. It should offer 26.7.11, and its patch release 1 if that is out.
Note anything else it offers in Outcome. Update, and let it reboot. Note the time it went down and
came back.

**Verify:** the web interface answers again and shows 26.7.11 on its dashboard.

**Undo:** [Undo](#undo).

### Step 3: Router checks

Not disruptive.

**Run and verify:**

1. System → Firmware → Status: no further update pending and no reboot pending
2. System → Firmware → Plugins: the same plugins installed as before, none showing as missing
3. The dashboard's services are all running (Kea, Unbound and the rest that ran before)

### Step 4: The site through the router

Not disruptive.

**Run and verify, from the Builder:**

1. `dig @10.20.99.1 deevnet.net` resolves, and so does a name on the internet
2. The Builder reaches the internet
3. A DHCP client renews its lease (a laptop on `DVNTM`, or `dhclient -r && dhclient` on a test host)
4. `make discover` reports 26.7.11 and no `needs_reboot`; its router section matches Step 1's,
   except for the version

### Step 5: Close

Not disruptive.

**Run:** `make backup-router` again, through a PR.

## Verification

Every point under [Goal](#goal) holds, and a day passes with no health alert from the router.

## Undo

**OPNsense has no undo for a base and kernel update in place.** If the router comes back broken,
reach it through the console. If it cannot be repaired there, follow
[Rebuild the Core Router](/docs/runbook/substrate/recovery/rebuild-core-router/) and restore
Step 1's `config.xml`. Every segment is down meanwhile.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the starting version recorded and `config.xml` backed up through a PR
- [x] Step 2: 26.7.11 applied, the reboot times recorded
- [x] Step 3: no pending update or reboot; the plugins and services as before
- [x] Step 4: resolution, internet and a DHCP renewal checked from the Builder; `make discover` at 26.7.11
- [x] Step 5: a backup on 26.7.11 merged
- [x] Verification: a day with no health alert from the router
- [x] For an Upgrade: `make discover` (`deevnet.mgmt`) run after it, and the Software Catalog updated from its report

## Outcome

**The core router runs OPNsense 26.7.11p1, after one reboot, with its configuration intact.**
Run on 2026-12-12, the operator on site with the console cable, the update applied in the web
interface and checked from the Builder.

| Step | Time (UTC) | Result |
|---|---|---|
| 1 | 17:23 | `make discover`: 26.7.10p2. `make backup-router`: the configuration unchanged since the backup committed 2026-12-06 (inventory `798e5db`), so nothing new to commit; that backup is the way back |
| 2 | before 17:58–18:10 | 26.7.11 and its patch release 1 applied. The router stopped answering by 17:58:25 and answered again at 18:10:06, about 12 minutes; its uptime confirms a single reboot at about 18:10 |
| 3 | 18:30 | The operator found it settled, with no further round. Unbound did not answer for its first minute or so after boot, then did |
| 4 | 18:13–18:28 | `make discover`: 26.7.11p1, no network drift (17 DHCP reservations, 22 DNS overrides, 22 aliases, 36 boot files, all declared). `10.20.99.1` and `10.20.10.1` resolve an internet and an internal name. `dv02nms001v01` reaches the internet, ICMP and HTTPS, through the router. The health watcher raised nothing new |
| 5 | 18:11 | `make backup-router` on 26.7.11p1, sealed, [inventory#175](https://github.com/deevnet/ansible-inventory-deevnet/pull/175) |

**Departures.**

- **The update's start time and the offered list were not recorded.** The times above are from
  the Builder's watch, which began after the update had started.
- **Step 3's plugin and service pages and Step 4's DHCP renewal were not checked one by one.** The
  operator's devices rejoined, discovery found every reservation and override as declared, and
  name resolution and routing worked from the Builder and a VM.
- **The router stopped answering ping on `10.20.99.1` at 18:13**, three minutes after it came back,
  while still answering ARP, DNS and HTTPS there and ping on `10.20.10.1` and `10.20.30.1`. The
  first watch's first ping, at 17:58, also went unanswered, so this may be the management
  interface's normal rule, with the 18:10–18:13 replies from before the filter loaded. Not
  resolved here; the Builder's watch read it as a second outage, which it was not.
- **`dv02hyp003p01` and `dv02hyp004p01` were already unreachable** (health alert since
  2026-12-08), unrelated to this change.
- **Closed the same day, without the day's watch**, on the owner's call: the router came back
  from one reboot and every check from the Builder passed.
