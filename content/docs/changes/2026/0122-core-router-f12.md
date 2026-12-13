---
title: "CHG-0122: Core Router Moved to the VNOPN F12"
weight: -122
---

# CHG-0122: Core Router Moved to the VNOPN F12

| | |
|---|---|
| **Date** | 2026-12-13 (bench build); the swap on a date the owner picks |
| **Change type** | Deployment · Migration |
| **Classification** | Disruptive. Steps 1–6 build the new box off the network and touch nothing in service. The swap, Step 8, takes routing, DHCP and DNS away from every segment for a few minutes |
| **Status** | **Planned.** Step 2 done 2026-12-13: the installer stick is written and verified |
| **Window** | The bench build: an hour or so, the F12 on the bench with a monitor and keyboard. The swap: about 30 minutes, **operator on site**, no tenant work running. A remote session through the edge router drops with the router; the operator's tmux session on the Builder survives |
| **Site** | mobile |
| **Systems** | `dv02cor002p01`: the ZimaBoard 832 out, the VNOPN F12 in |
| **Automation** | `deevnet.net` `make backup-router`, `make router-spare-config`, `make router-spare-wipe`, `make opnsense`, `playbooks/wol.yml`; `deevnet.mgmt` `make discover`. The install and the swap are by hand |
| **Risk** | Medium. Most likely to go wrong: the F12 comes up with LAN or WAN on the wrong port, or not at all. Way back: power it off, move the two cables back to the ZimaBoard, which this change does not touch |
| **Related changes** | [CHG-0061](/docs/changes/2026/0061-core-router-restore-rehearsal/) (the vaulted backup restored); [CHG-0120](/docs/changes/2026/0120-core-router-26-7-11/) (the version the F12 is brought to) |
| **Related incidents** | [INC-0004](/docs/incidents/2026/0004-core-router-lost/), [INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/) |
| **Related runbooks** | [Rebuild the Core Router → Build a spare on the bench](/docs/runbook/substrate/recovery/rebuild-core-router/#build-a-spare-on-the-bench); [Core Router console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/) |

---

## Summary

The VNOPN F12 that replaces the ZimaBoard ([Core Router Uplift](/docs/roadmap/site-work/mobile/core-router-uplift/plan/))
arrived with pfSense installed, and it cannot boot from the network. **It is built on the bench as
`dv02cor002p01` itself**: OPNsense is installed from one USB stick, and the installer's
configuration importer reads the router's vaulted `config.xml` from a second. The F12's Intel ports
are `igc0`–`igc3`, not the ZimaBoard's `re0` and `re1`, so the configuration's port names are
renamed on the way (`re0` → `igc0`, `re1` → `igc1`).

The F12 then holds every VLAN, DHCP and DNS setting, firewall rule, certificate and the API key
automation uses. It is brought to the version in service while cabled only to the edge router. **The
swap is a cable move**, and the way back is the same move in reverse.

The load test that decides whether the F12 is kept (by 2027-01-31) follows under its own record.

## Goal

- The F12 routes the site as `dv02cor002p01`: every segment reaches the internet, resolves through
  `10.20.99.1`, and gets DHCP leases
- The firewall role's plan shows no drift, and the tenants' zones resolve
- `make discover` reports the F12 on the same OPNsense version the ZimaBoard ran, with no pending
  reboot
- The inventory carries the F12's MAC addresses; the hardware is in the Hardware Register
- The ZimaBoard is powered off, unchanged, ready to put back

## Scope

**In scope:** installing OPNsense on the F12, importing the router's configuration with its ports
renamed, bringing the F12 to the version and plugins in service, the swap, reconciliation, and the
inventory and hardware records.

**Out of scope:** any configuration change beyond the port names; the load test; closing
INC-0004; the ZimaBoard's reuse.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The F12 on the site's network while the ZimaBoard runs: two routers on `10.20.99.1` | Every segment | Until Step 8, the F12's LAN port is never cabled. In Step 5 only its WAN port is, to the edge router |
| A port name in the configuration is missed and the F12 boots into the interface assignment prompt | The F12, on the bench | `make router-spare-config` refuses if a mapped name is left over, and prints the assignments it writes. Step 4 checks the console banner before anything is cabled |
| LAN and WAN on the wrong physical ports at the swap | Every segment | Step 6 labels them on the case, worked out with a cable on the bench |
| The configuration changed after the backup the F12 imported (a tenant admitted, a DNS or DHCP change) | The F12 | Step 9 reconciles to inventory, and each tenant through the API, as after a restore |
| The decrypted configuration outlives the build. It holds the router's private keys | The configuration stick | `make router-spare-config` writes the plaintext only to the stick; Step 4 zeroes it |
| The installer download hangs the ZimaBoard ([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/)) | Every segment | Downloaded in 40 MB chunks at 4 MB/s, the router checked after each (Step 2) |
| The edge router or a host depends on the old router's MAC addresses or WAN address | The edge router, ARP caches | Prerequisite: the edge router has no reservation, port forward or route tied to the old WAN. ARP caches relearn within a minute or two; `ip neigh flush` on a host that does not |
| An early i226 port drops its link | The F12 | That is what the load test is for. The ZimaBoard stays ready to put back until it passes |

## Prerequisites

- [ ] Two USB sticks, a monitor and a USB keyboard for the F12 (check which video port it has)
- [ ] The plugins installed on the ZimaBoard, listed (System → Firmware → Plugins, or
      `pkg info | grep ^os-` at its console): `os-wol` at least
- [ ] The edge router checked for anything tied to the core router's WAN address or MAC: a DHCP
      reservation, a port forward, a static route. Note what it finds
- [ ] For the swap: operator on site, no tenant work running, vault decrypted, collections built
      (`deevnet.mgmt`, `deevnet.net`)

## Procedure

### Step 1: Fresh backup

Not disruptive.

**Run:** `cd ansible-collection-deevnet.net && make backup-router`, then merge the inventory pull
request it names. Step 3 reads the inventory's `origin/main`.

**Verify:** the PR is merged, and its file is vault-encrypted.

**Undo:** nothing to undo.

### Step 2: The installer stick

Not disruptive.

**Run:** on the Builder, `OPNsense-26.7-vga-amd64.img.bz2` from
[pkg.opnsense.org](https://pkg.opnsense.org/releases/26.7/), in 40 MB chunks at 4 MB/s with the
router checked after each. Checked against `OPNsense-26.7-checksums-amd64.sha256` and the image's
`.sig`, with `OPNsense-26.7.pub`. Decompressed and written to the stick with `dd`, then read back
and compared.

**Verify:** the checksum and the signature match; the stick reads back identical to the image.

**Undo:** nothing to undo.

**Done 2026-12-13.** Twelve chunks, 21:56–22:02 UTC, the router answering after every one. The
checksum file's signature verified with `OPNsense-26.7.pub`, and the file is identical on a second
mirror (dotsrc). The image matches its checksum, and its `.sig` verifies against the
**decompressed** `.img` (it does not verify against the `.bz2`). Written to the Builder's stick
(28.9 GB) with `dd`, and all 2,642,520,064 bytes read back identical. The stick held only a copy of
the 26.7 nano image, which was overwritten.

### Step 3: The configuration stick

Not disruptive.

**Run:** with the second stick in the Builder:

```bash
cd ansible-collection-deevnet.net
make router-spare-config DEV=/dev/sdX      # IFMAP='re0=igc0 re1=igc1' is the default
```

**Verify:**

1. It reports `re0 -> igc0` and `re1 -> igc1` each renamed at least once, and nothing left over
2. The assignments it prints: WAN on `igc1`, LAN (management) on `igc0_vlan99`, each client
   segment on an `igc0_vlan<tag>`
3. It reports the file written and read back

**Undo:** `make router-spare-wipe DEV=/dev/sdX`.

### Step 4: Install on the F12

Not disruptive: the F12 is on the bench, no network cable.

**Run:**

1. Both sticks in the F12; monitor and keyboard. Boot from the installer stick (the firmware's
   boot menu, or set USB first in its setup)
2. At *"Press any key to start the configuration importer"*, press a key and pick the
   configuration stick's disk
3. Let the live system boot. Log in as `installer` / `opnsense`; if refused, as `root` with the
   router's password, then `opnsense-installer`. Install to the internal SSD (UFS or ZFS, as the
   installer suggests for one disk). This erases pfSense
4. Remove both sticks, reboot from the SSD
5. Back in the Builder: `make router-spare-wipe DEV=/dev/sdX` for the configuration stick

**Verify:**

1. The console banner names the host `dv02cor002p01`, with WAN on `igc1` and LAN on `igc0_vlan99`
   at `10.20.99.1`. No interface assignment prompt
2. The configuration stick is zeroed

**Undo:** reinstall; nothing in service is touched.

### Step 5: Bring the F12 level

Not disruptive: only the F12's WAN port is cabled, to a LAN port on the edge router.

**Run:** at the F12's console:

1. Option 12, update. It takes the version the ZimaBoard runs (26.7.11p1 at CHG-0120), or newer if
   one has come out since; then note it here, and plan the ZimaBoard's own update separately
2. Option 8 (shell): `pkg install -y` each plugin on the prerequisite list
3. Reboot

**Verify:** `opnsense-version` and `pkg info | grep ^os-` match the ZimaBoard's; no update or
reboot pending.

**Undo:** nothing to undo.

### Step 6: Label the ports

Not disruptive.

**Run:** with the F12 running, plug a cable from the edge router into one port at a time and run
`ifconfig igc0` … `igc3`. Note which physical port reports `status: active`.

**Verify:** the ports for `igc0` (LAN trunk) and `igc1` (WAN) are labelled on the case, and the
F12's MAC addresses for both are noted here (`ifconfig igc0 | grep ether`).

**Undo:** nothing to undo.

### Step 7: Baseline

Not disruptive. The day of the swap.

**Run, from the Builder:** the web interface at `https://10.20.99.1` answers; `dig @10.20.99.1`
resolves a site name, a tenant name and an internet name; the Builder reaches the internet;
`make discover`. Note anything already failing.

### Step 8: Swap

Disruptive: the site has no routing, DHCP or DNS until the F12 is up.

**Run:**

1. Shut the ZimaBoard down (console option 6, or Power → Power off in the web interface). Note the
   time
2. Move its WAN cable to the F12's `igc1` port and its LAN trunk cable to `igc0`
3. Power the F12 on, or reboot it if it was left running from Step 6, so it starts with both links.
   Note the time it answers

**Verify:** the web interface at `https://10.20.99.1` answers from the Builder, with the router's
certificate.

**Undo:** [Undo](#undo).

### Step 9: Reconcile and check

Not disruptive.

**Run:**

```bash
cd ansible-collection-deevnet.net
make opnsense                                                   # reports firewall drift, writes the rest
ansible-playbook playbooks/opnsense.yml -e firewall_apply=true  # only if the report shows drift
ansible-playbook playbooks/wol.yml
```

Then reconcile each tenant through the API
([Tenant Admission → Operator-only calls](/docs/runbook/substrate/tenant-admission/#operator-only-calls)),
and `make discover` in `deevnet.mgmt`.

**Verify:**

1. Every check from Step 7 passes again
2. The firewall plan shows no drift
3. [Segment Check](/docs/runbook/substrate/network/segment-check/) passes from each client segment
4. A DHCP client renews its lease
5. `make discover` reports the same version as Step 5, and no `needs_reboot`

### Step 10: Records

Not disruptive.

**Run:**

1. Inventory: the F12's MAC addresses into `mobile/host_vars/dv02cor002p01.yml` (`eth0` LAN on
   `igc0`, `eth1` WAN on `igc1`), and `opnsense_vlan_parent: "igc0"` in
   `mobile/group_vars/routers/vars.yml`, through a PR
2. `make backup-router`, through a PR
3. The Hardware Register row and a hardware page for the F12; the core router's platform page
4. Core Router Uplift plan: the build-and-swap item ✅
5. The ZimaBoard labelled and kept, powered off, until the load test passes

**Verify:** the PRs are merged.

## Verification

Every point under [Goal](#goal) holds, and a day passes with no health alert from the router and
no `igc` link drop in its log (System → Log Files → General).

## Undo

1. Power the F12 off
2. Move the two cables back to the ZimaBoard's `re1` (WAN) and `re0` (LAN trunk), power it on
3. If anything was written to the F12 after the swap (Step 9, a tenant admitted), reconcile the
   ZimaBoard the same way

The ZimaBoard's own disk and configuration are not changed by this record.

## To close

**This change closes when every item below is done.** One line each: the steps and the check.

- [ ] Step 1: Fresh backup merged
- [x] Step 2: The installer stick written and verified
- [ ] Step 3: The configuration stick written
- [ ] Step 4: OPNsense installed on the F12 with the router's configuration; configuration stick zeroed
- [ ] Step 5: The F12 on the version and plugins in service
- [ ] Step 6: Ports labelled, MAC addresses noted
- [ ] Step 7: Baseline taken
- [ ] Step 8: Swap
- [ ] Step 9: Reconciled and checked
- [ ] Step 10: Inventory, hardware records and plan updated
- [ ] Verification: a day with no health alert and no `igc` link drop

## Outcome

*To be filled in.*
