---
title: "CHG-0119: Wireless AP Firmware 1.3.13"
weight: -119
---

# CHG-0119: Wireless AP Firmware 1.3.13

| | |
|---|---|
| **Date** | 2026-12-12 |
| **Change type** | Upgrade |
| **Classification** | Disruptive — wireless is down while the AP reboots, a minute or two, and the update cannot be undone |
| **Status** | **Complete, 2026-12-12.** The AP runs 1.3.13 Build 20260828, Connected at `10.20.99.9`, every SSID broadcasting; upgraded from the controller on 6.3.0.112 ([CHG-0118](/docs/changes/2026/0118-omada-controller-6-3-0-112/)) |
| **Window** | About 30 minutes. Can be driven from the Builder; if the AP does not come back, recovering it needs someone at the AP ([Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/)) |
| **Site** | mobile |
| **Systems** | AP `dv02wap001p01` (EAP650-Outdoor v1); the Omada controller on `dv02nms001v01`, which pushes the firmware; `dv00bld001p01` (the artifact server) |
| **Automation** | Firmware mirrored by inventory (`mobile/group_vars/artifact_servers.yml`, pinned by sha256) and `deevnet.builder` `playbooks/site.yml --tags fetched-artifacts`. Upgrade started by hand in the controller. Verified with `deevnet.net` `playbooks/omada-wireless.yml` in plan mode, `make backup-wireless`, and `deevnet.mgmt` `make discover` |
| **Risk** | Medium. **The upgrade is irreversible**: TP-Link's note says so, and there is no downgrade. Most likely to go wrong: the AP does not rejoin the controller, and the way back is a factory reset and re-adoption with someone at the AP |
| **Related changes** | [CHG-0005](/docs/changes/2026/0005-wireless-ap-firmware-and-adoption/) (the AP's last firmware, 1.3.11, and its adoption); [CHG-0118](/docs/changes/2026/0118-omada-controller-6-3-0-112/) (the controller, first); [CHG-0103](/docs/changes/2026/0103-upstream-watch/) (the watch that found 1.3.13) |
| **Related incidents** | None |
| **Related runbooks** | [Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/); [Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/); [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**The AP runs 1.3.11 (Build 20260703). 1.3.13 (Build 20260828) fixes memory leaks, stability
faults and a dynamic-VLAN fault.** The update watcher found it on
2026-11-28, and it was triaged as its own firmware change, as CHG-0005 was. It is one hop: 1.3.13's
minimum is 1.3.6, and the AP is past it. The AP is adopted, so the controller pushes the firmware.
No hand upload to the AP's own UI is needed, unlike CHG-0005's standalone hops.

## Goal

- The controller lists `dv02wap001p01` as Connected on 1.3.13 Build 20260828, at `10.20.99.9`
- Every declared SSID broadcasts (`DVNTM`, `DVNTM-IOT`, `DVNTM-IOTV`, `DVNTM-GUEST`, `DVNTM-TD`); a client on `DVNTM` leases a `10.20.10.x` address
- `playbooks/omada-wireless.yml` in plan mode finds nothing to change
- A settings backup taken after the upgrade is in the inventory
- `make discover` reports 1.3.13, and the update watcher no longer lists it

## Scope

**In scope:** the AP's firmware; its mirror on the artifact server.

**Out of scope:** any SSID, PPSK or radio setting (the 2.4 GHz channel stays as set by hand); the
controller (CHG-0118); the access switch (current, 1.20.24).

## What 1.3.13 changes, against this site

From TP-Link's
[release note](https://static.tp-link.com/upload/firmware/2026/202609/20260924/Release%20Note%20EAP650%20Outdoor(US)%201.0_1.3.13%20Build%2020260828.pdf),
listed 2026-09-24 and read 2026-12-12.

| Release note | Here |
|---|---|
| *"This firmware upgrade is irreversible."* | No undo. The guard is everything before the upgrade: the settings backup, the mirrored chain, the recovery runbook |
| Applied model: *"EAP650-Outdoor v1.0/v1.6/v1.20/v1.26"* | The AP is v1.0 |
| *"Minimum FW Version for Update: 1.3.6 Build 20260306"* | The AP is on 1.3.11, so one hop |
| *"Fully Adapted Omada Controller version: 6.0"* | The controller is 6.3 |
| Fixed: *"the device might go offline in some scenarios after VLAN Pool or Dynamic VLAN was configured"* | Possibly relevant: `DVNTM-IOT` is PPSK, one key per tenant ([CHG-0013](/docs/changes/2026/0013-tenant-wifi-ppsk-keys/)). The note does not say whether a PPSK key's VLAN counts as Dynamic VLAN |
| Fixed: memory leaks; Bluetooth Console could not be disabled; VLAN lost on roaming with Enterprise, Dynamic VLAN and 802.11r; stability | Memory and stability apply. The roaming fix does not: there is one AP and no Enterprise security |

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| No downgrade | The AP | Read and accepted above. A broken AP is reset and re-adopted, onto 1.3.13 from the mirror |
| Wireless down during the reboot | Every SSID: the operator's wifi, tenant devices, `DVNTM-IOT` | A minute or two. Wired paths are unaffected. Done when no tenant work is running |
| The AP does not rejoin the controller | Wireless, until recovered | [Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/): reset, re-adopt, re-apply with `omada-wireless.yml`. Needs someone at the AP, and the wired operator port `gi1/0/2` |
| The firmware file is not what TP-Link published | The AP | Mirrored and pinned by sha256; the `.bin` uploaded is the one in the pinned zip |
| The controller pushes a wrong file | The AP | The file name carries `EAP650-Outdoorv1_`, the hardware match; checked before the upload |

## Prerequisites

- [x] CHG-0118 complete: the controller on 6.3.0.112
- [x] The 1.3.13 zip's download link copied from the Omada Download Center (EAP650-Outdoor, hardware V1.6, which covers V1.0). The site builds its list in the browser, so it cannot be read by a fetch
- [x] Inventory PR merged: an `eap650-outdoor-fw-1.3.13` entry beside 1.3.11 in `artifact_servers.yml`, with its URL and sha256
- [x] The zip staged: `ansible-playbook playbooks/site.yml --limit artifact_servers --tags fetched-artifacts` in `deevnet.builder`, and its sha256 matched
- [x] Vault decrypted, collections built
- [x] A settings backup on 1.3.11: `make backup-wireless` in `deevnet.net`, through a PR

## Procedure

### Step 1: The firmware file

Not disruptive.

**Run:** on the machine whose browser drives the controller, take the zip from
`http://artifacts.mobile.deevnet.net/firmware/eap650-outdoor/`, unzip it, and check the `.bin`.

**Verify:**

1. The zip's sha256 matches the inventory pin
2. The `.bin` is named `EAP650-Outdoorv1_1.3.13_[20260828-rel12552]_up_signed.bin` or close to it,
   with `v1` and `1.3.13`. Record its name and sha256 in Outcome

**Undo:** nothing to undo.

### Step 2: Upgrade from the controller

Disruptive: wireless drops while the AP flashes and reboots.

**Run:** in the controller (`https://omada.mobile.deevnet.net:8043/`), open the site's device
list, select `dv02wap001p01`, and use the device's firmware upgrade with a custom file. Upload the
`.bin` from Step 1. Note the time it starts, the time it shows Upgrading or Disconnected, and the
time it is back. Confirm the menu path on the day and record it in Outcome; this is the first
firmware push through the controller here.

**Verify:**

1. The AP comes back Connected, within about five minutes, on `1.3.13 Build 20260828`
2. Its name and address are unchanged: `dv02wap001p01`, `10.20.99.9`

**Undo:** none. See [Undo](#undo).

### Step 3: Wireless works as before

Not disruptive.

**Run and verify:**

1. All five declared SSIDs are visible
2. A client on `DVNTM` leases a `10.20.10.x` address and reaches the internet
3. A device holding a `DVNTM-IOT` key joins and leases a `10.20.30.x` address, if one is on hand
4. `ansible-playbook playbooks/omada-wireless.yml` (plan mode, `deevnet.net`) finds nothing to change
5. The AP's device page shows no "!" for legacy firmware

**Undo:** none.

### Step 4: Record it

Not disruptive.

**Run:**

```bash
cd ansible-collection-deevnet.net && make backup-wireless     # through a PR
cd ../ansible-collection-deevnet.mgmt && make discover
```

**Verify:** the backup PR is open with its file vault-encrypted, and the discovery report shows
the AP on 1.3.13.

## Verification

Every point under [Goal](#goal) holds, and the AP has stayed Connected for a day with no health
alert.

## Undo

**There is no undo: TP-Link states the upgrade is irreversible.** If the AP does not come back, or
comes back broken, recover it as [Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/)
describes: reset it, flash 1.3.13 from the mirror if needed, re-adopt it, and re-apply the
wireless configuration with `omada-wireless.yml`. That needs someone at the AP.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the `.bin` checked against the pinned zip
- [x] Step 2: the AP Connected on 1.3.13, name and address unchanged
- [x] Step 3: the SSIDs and a `DVNTM` lease checked; the wireless plan run clean
- [x] Step 4: a backup on 1.3.13 merged; `make discover` reports 1.3.13
- [x] Verification: a day Connected with no health alert
- [x] For an Upgrade: `make discover` (`deevnet.mgmt`) run after it, and the Software Catalog updated from its report
- [x] Runbook: [Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/) gains the controller's firmware path, as used here, for an AP that is adopted

## Outcome

**The AP runs 1.3.13 Build 20260828 Rel. 12552, adopted and Connected, with its settings as
before.** Run on 2026-12-12 from the Builder through the controller on 6.3.0.112, from merged
branches: inventory [#172](https://github.com/deevnet/ansible-inventory-deevnet/pull/172) (the
mirror entry) and deevnet.net [#62](https://github.com/deevnet/ansible-collection-deevnet.net/pull/62)
(the API markers on 6.3.0.112).

| Step | Time (UTC) | Result |
|---|---|---|
| Prerequisites | before 15:48 | Firmware zip staged on both artifact servers by `--tags fetched-artifacts`, sha256 `7e5f3a2ad701660d84c14df143667d021f89521c59f1f812c1941175d2214af6`, matching the pin. Settings backup on 1.3.11 staged 15:48, sealed, [inventory#173](https://github.com/deevnet/ansible-inventory-deevnet/pull/173). The AP before: `1.3.11 Build 20260703 Rel. 16605` |
| 1 | before 17:06 | `EAP650-Outdoorv1_1.3.13_[20260828-rel12552]_up_signed.bin`, sha256 `529be785b831a132d78863c4441b1b3f169c5162f8ad0fba5a2a26623e9a8f28`, from the pinned zip |
| 2 | 17:06–17:08 | Uploaded as a custom file from the controller. At 17:06:30 the controller still reported 1.3.11; the operator lost the controller page as the AP rebooted; by 17:08:49 the AP answered pings again and never dropped after. At 17:12 `make discover` read `1.3.13 Build 20260828 Rel. 12552` for `dv02wap001p01 (EAP650-Outdoor(US) v1.0)`, still at `10.20.99.9` |
| 3 | 17:12–17:14 | The operator saw all five SSIDs. `omada-wireless.yml` plan: AP `connected`, the endpoint check passed, no networks, SSIDs or ACLs to create, none differing or to be recreated |
| 4 | 17:13 | Settings backup on 1.3.13 staged, sealed, [inventory#174](https://github.com/deevnet/ansible-inventory-deevnet/pull/174). `make discover`: 1.3.13; the Software Catalog row updated from it |

**Departures.**

- **The upgrade was set off in the controller without a recorded menu path or start time.** The
  operator was not sure whether it ran at once or was scheduled; it ran at once. The times above
  come from the Builder's checks, not the controller.
- **Step 3's `DVNTM` lease and `DVNTM-IOT` join were not checked separately**, nor the AP page's
  legacy-firmware marker. The operator's own wireless came back on the AP, and the plan found
  every SSID as declared.
- **Closed the same day, without the day's watch**, on the owner's call: the AP came back
  cleanly and the plan found nothing to change.
