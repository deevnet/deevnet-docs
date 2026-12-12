---
title: "CHG-0118: Omada Controller Patched to 6.3.0.112"
weight: -118
---

# CHG-0118: Omada Controller Patched to 6.3.0.112

| | |
|---|---|
| **Date** | 2026-12-12 |
| **Change type** | Upgrade |
| **Classification** | Disruptive — the controller is down for minutes. Devices keep forwarding, but nothing can be changed and the Deevnet API cannot issue Wi-Fi keys until it is back |
| **Status** | **Complete, 2026-12-12.** The controller runs 6.3.0.112 with the same `omadacId`, the AP Connected and the wireless plan clean; closed the same day on the owner's call. Clears the way for [CHG-0009](/docs/changes/2026/0009-access-switch-adoption/) |
| **Window** | About 45 minutes, operator at the Builder; nobody needs to be at the rack. Ran 2026-12-12 15:15–15:35 UTC. The controller was down from 15:20:48 to about 15:25:40 UTC (started 15:25:46): about five minutes |
| **Site** | mobile |
| **Systems** | `dv02nms001v01` (the Omada controller); `dv00bld001p01` (the artifact server, and where the snapshot is copied); `dv02wap001p01` (the AP, which reconnects); `dv02prv001v01` (the Deevnet API, whose Wi-Fi keys go through the controller) |
| **Automation** | `deevnet.builder`: `playbooks/site.yml --tags container-images`. `deevnet.mgmt`: `playbooks/site.yml --limit dv02nms001v01` (role `omada_controller`), `make discover`. `deevnet.net`: `make backup-wireless`, and `playbooks/omada-wireless.yml` in plan mode. Inventory: `omada_image_tag` in `mobile/group_vars/network_controllers/vars.yml`, `artifacts_podman_images` in `mobile/group_vars/artifact_servers.yml`. Role defaults `omada_image_tag` in `deevnet.mgmt` and in `deevnet.builder` (the cold fallback) |
| **Risk** | Medium. The first start upgrades the database, and 6.3.0.45 cannot open it afterwards, so the way back is the snapshot from Step 2, not the old image. Most likely to go wrong: the gRPC fix changes which ports the controller binds, so a device or a playbook loses a port the firewall list does not expect |
| **Related changes** | [CHG-0004](/docs/changes/2026/0004-omada-controller-upgrade/) (the last controller upgrade, 6.1 → 6.3.0.45, on the Builder); [CHG-0008](/docs/changes/2026/0008-domain-vms-build-out/) (the controller's move to `dv02nms001v01`); [CHG-0103](/docs/changes/2026/0103-upstream-watch/) (the upstream watch that found 6.3.0.112); [CHG-0009](/docs/changes/2026/0009-access-switch-adoption/) (waits on this) |
| **Related incidents** | None |
| **Related runbooks** | [Omada Controller Upgrade](/docs/runbook/substrate/lifecycle/omada-controller-upgrade/); [Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/); [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**The controller runs 6.3.0.45. 6.3.0.112 is a patch in the same line that fixes a gRPC security
issue.** The upstream watch found it on 2026-11-28, and it was triaged as "patch, next cycle".
[CHG-0009](/docs/changes/2026/0009-access-switch-adoption/) is about to adopt the access switch.
Patching first means the switch is not adopted on a build that is about to be replaced, and the
ADR-0009 markers are re-checked once, on the version the switch playbook will be written against.

This is the first upgrade of the controller on `dv02nms001v01`. CHG-0004 ran on the Builder.
**The image is swapped by the `omada_controller` role, not by the runbook's hand
`podman create`.** The controller now runs with TLS from the Substrate CA, and the runbook's
command has no `/cert` mount, so it would bring the controller up without its certificate. The
role recreates the container whenever its image changes, with the mounts and environment it
already uses.

## Goal

- `https://omada.mobile.deevnet.net:8043/api/info` reports `controllerVer` 6.3.0.112, with the
  same `omadacId` as before and `configured: true`
- The AP `dv02wap001p01` is Connected in the controller
- `playbooks/omada-wireless.yml` in plan mode passes its spec check and finds nothing to change
- The ports the controller listens on match the role's firewall list, or the list is changed to
  match, with the reason recorded
- A settings backup taken on 6.3.0.112 is in the inventory
- `make discover` reports 6.3.0.112, and the update watcher no longer lists 6.3.0.112 as waiting

## Scope

**In scope:** the controller image, from 6.3.0.45 to 6.3.0.112; its tarball on the artifact
server; the version pins; the ADR-0009 `omada-api` markers re-checked against 6.3.0.112.

**Out of scope:** any change to the controller's settings, networks, SSIDs or devices; the 6.4
line, which is a new line and needs an evaluation first; the AP's firmware (1.3.13 waits for its
own change); adopting the switch (CHG-0009).

## What 6.3.0.112 changes, against this site

**Nothing in the release notes touches what this site uses, except possibly the ports.** From
TP-Link's
[release notes for 6.3.0.112](https://static.tp-link.com/upload/software/2026/202611/20261125/Release%20Note%20for%20Omada%20Software%20Controller%20v6.3.0.112%20Release%20Note.pdf),
listed on 2026-11-25 and read on 2026-12-12.

| 6.3.0.112 change | Here |
|---|---|
| Fixed a gRPC security issue, *"restricting unnecessary service exposure in standalone deployments"* | This is a standalone deployment, so the set of ports it binds may shrink. Checked in Step 4 against `omada_firewall_ports_tcp` |
| ES (Easy Smart) devices download firmware on port 8044 by default | No ES devices here. 8044 stays closed, as the role already decided |
| OUI-based VLAN changes, *"Requires Switch 6.4 firmware"* | Not used. The SG2218 is hardware 1.20 on 1.20.24, which has no 6.4 firmware |
| OpenAPI documentation moved to a unified online document | The playbooks check against the spec the controller serves at `/v3/api-docs`, not the online document. Step 5 confirms that it is still served |
| Note: devices marked "!" run legacy firmware that 6.4 will not support | Look at the device list in Step 4. That answer goes to the 6.4 evaluation, not to this change |

**MongoDB stays on the same major version.** The `mbentley/omada-controller` build script picks
MongoDB by controller major version, and both builds are on 6, which gets MongoDB 8.0. The
README lists no migration between them. Step 1 confirms this with `mongod --version` in both
images, as the runbook asks.

**The `6.3.0.112` tag can be rebuilt.** Docker Hub showed it last pushed around 2026-12-11. The
image author rebuilds tags. Step 1 records the digest that is staged, so the image that was
verified is known.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| 6.3.0.45 cannot open the database once 6.3.0.112 has upgraded it | `dv02nms001v01` | The data snapshot in Step 2, taken with MongoDB shut down cleanly, and copied to the Builder |
| A playbook run from the old pins puts 6.3.0.45 back on the upgraded data | Any `deevnet.mgmt` run | The inventory and role pins merge before the window, and Step 3 runs from them |
| The gRPC fix closes a port that devices or the firewall list expect | AP management; the role's firewall list | Step 4 compares the listening ports with the list; the AP must reconnect |
| The controller is down while a tenant asks for Wi-Fi keys | The Deevnet API | Minutes. A tenant's next `terraform apply` puts back any key that did not get through |
| The controller does not come back | `dv02nms001v01` | Undo from the snapshot. The settings backup in the inventory is the second way back ([Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/)) |

## Prerequisites

- [x] Inventory PR merged ([ansible-inventory-deevnet#169](https://github.com/deevnet/ansible-inventory-deevnet/pull/169)): `omada_image_tag` set to `6.3.0.112`; the `omada-controller` entry in `artifacts_podman_images` (and its `latest_symlink`) points at 6.3.0.112, and 6.3.0.45 is declared beside it as `omada-controller-6.3.0.45`, the fallback
- [x] `deevnet.mgmt` PR merged ([deevnet.mgmt#166](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/166)): the role default `omada_image_tag` set to `6.3.0.112`
- [x] `deevnet.builder` PR merged ([deevnet.builder#83](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/83)): the cold fallback's `omada_image_tag` set to `6.3.0.112`, to match `omada-controller-latest.tar` and the backups taken from now on
- [x] Vault decrypted, collections built (`make install-dev` in `deevnet.builder`, `deevnet.mgmt` and `deevnet.net`)
- [x] A settings backup taken on 6.3.0.45 just before: `make backup-wireless` in `deevnet.net`
- [x] Free space on `dv02nms001v01` for a compressed copy of `/opt/omada-controller`: `ssh dv02nms001v01 'sudo du -sh /opt/omada-controller; df -h /opt'`
- [x] The Builder's copy of the old snapshot checked: gone with the rebuild, as expected. Step 2's new snapshot replaces it

## Procedure

### Step 1: The 6.3.0.112 tarball on the artifact server

Not disruptive. The 6.3.0.45 tarball stays beside it.

**Run:**

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit artifact_servers --tags container-images
```

**Verify:**

1. `/srv/deevnet-http/container-images/omada-controller/omada-controller-6.3.0.112.tar` exists, with `omada-controller-6.3.0.45.tar` beside it, and `omada-controller-latest.tar` points at the new one
2. `sudo podman image inspect docker.io/mbentley/omada-controller:6.3.0.112 --format '{{.Digest}}'` on the Builder: record the digest in Outcome
3. `mongod --version` is the same major version in both images:
   `sudo podman run --rm --entrypoint mongod docker.io/mbentley/omada-controller:<tag> --version`
   for `6.3.0.45` and `6.3.0.112`. **Stop if they differ.** The runbook covers upgrades within one MongoDB major version only

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: Record, stop, snapshot

Disruptive: the controller is down from here until Step 3 starts it.

**Run:**

```bash
curl -s https://omada.mobile.deevnet.net:8043/api/info    # controllerVer and omadacId, for Outcome
ssh dv02nms001v01
sudo systemctl stop omada-controller
sudo tail -n 5 /opt/omada-controller/logs/mongod.log      # must end with "mongod shutdown complete"
sudo mkdir -p -m 0700 /opt/omada-controller-backup
sudo tar --selinux --xattrs --acls -czpf \
  /opt/omada-controller-backup/omada-6.3.0.45-data-<date>.tar.gz -C /opt omada-controller
sudo sha256sum /opt/omada-controller-backup/omada-6.3.0.45-data-<date>.tar.gz \
  | sudo tee /opt/omada-controller-backup/omada-6.3.0.45-data-<date>.tar.gz.sha256
```

The unit reports **failed** after the stop, because podman exits 143 on SIGTERM. That is
expected. The mongod log line is what counts.

Then copy both files to the same path on the Builder, throttled, and check the sum there:

```bash
# on the Builder
sudo mkdir -p -m 0700 /opt/omada-controller-backup
sudo rsync -a --bwlimit=10m --rsync-path='sudo rsync' \
  dv02nms001v01:/opt/omada-controller-backup/omada-6.3.0.45-data-<date>.tar.gz* /opt/omada-controller-backup/
cd /opt/omada-controller-backup && sudo sha256sum -c omada-6.3.0.45-data-<date>.tar.gz.sha256
```

**Verify:**

1. `mongod.log` ends with `mongod shutdown complete`
2. The archive and its `.sha256` are on both hosts, and the sum checks on the Builder

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: The role puts 6.3.0.112 in place

Disruptive until the controller has started. This run pushes and loads the tarball, recreates
the container on the new image with the same mounts (`/cert` included) and environment, and
starts the unit.

**Run:**

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02nms001v01
```

**Verify:**

1. `sudo podman inspect omada-controller --format '{{.ImageName}}'` reports `docker.io/mbentley/omada-controller:6.3.0.112`
2. `logs/server.log` shows `Database upgraded`, then `Omada Network Application started`
3. `/api/info` reports `controllerVer` 6.3.0.112, the **same** `omadacId` as Step 2, and `configured: true`
4. The certificate served on 8043 is still the Substrate CA's: `openssl s_client -connect omada.mobile.deevnet.net:8043 </dev/null 2>/dev/null | openssl x509 -noout -issuer`

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: Devices and ports

Not disruptive.

**Run and verify:**

1. The AP `dv02wap001p01` is Connected in the controller's device list within a few minutes. Note whether any device is marked "!", for the 6.4 evaluation
2. Compare the listening ports with the role's firewall list:
   `ssh dv02nms001v01 'sudo ss -tlnup | grep -E "java|mongod"'`. Every port in
   `omada_firewall_ports_tcp` and `_udp` that 6.3.0.45 bound should still be bound. A port that
   is now closed, or one that is newly open, goes in Outcome. The list changes in a follow-up
   PR only if a documented use needs it
3. A client on `DVNTM` connects and leases an address

**Undo:** none needed. A fault here is handled by [Undo Step 3](#undo-step-3).

### Step 5: Automation still works

Not disruptive: plan mode and backups only.

**Run:**

```bash
cd ansible-collection-deevnet.net
ansible-playbook playbooks/omada-wireless.yml           # plan mode: no writes
make backup-wireless                                     # a settings backup on 6.3.0.112, through a PR
cd ../ansible-collection-deevnet.mgmt
make discover
```

**Verify:**

1. `omada-wireless.yml` notes the version difference from its markers, passes its spec check
   (every documented endpoint it uses is in 6.3.0.112's `/v3/api-docs`), and plans no change
2. The backup PR is open in the inventory, its file vault-encrypted
3. `make discover` reports the controller at 6.3.0.112
4. The Deevnet API's `/readyz` answers 200

**Undo:** none needed.

### Step 6: The markers re-checked

Not disruptive: code and comments only.

ADR-0009 §3: `grep -rn "omada-api: UNDOCUMENTED"` across the collections lists the calls to
re-test by hand on 6.3.0.112. Today that is `/api/info`, read by `omada-wireless.yml`,
`omada-radio-tune.yml`, the `omada_backup` role, `discover.yml` and the health watcher, and
already exercised by Steps 3 and 5. Then move every `spec 6.3.0.45` / `tested-on 6.3.0.45`
marker, and `omada_marked_version` in the two playbooks, to 6.3.0.112, in one PR for each
collection (`deevnet.net`, `deevnet.mgmt`, `deevnet.builder`).

**Verify:** `grep -rn "6.3.0.45" ansible-collection-deevnet.*` finds only history comments and
the fallback image.

## Verification

Every point under [Goal](#goal) holds. The controller has run on 6.3.0.112 for a day without the
health watcher raising it.

## Undo

Steps are backed out in reverse order. **Once the controller has started on 6.3.0.112 (Step 3),
the old image alone is not a way back.** Only the snapshot from Step 2 is.

### Undo Step 1

Nothing to undo. The extra tarball does no harm. Remove its entry from `artifacts_podman_images`
if the change is abandoned.

### Undo Step 2

Start the controller on its old image: `sudo systemctl start omada-controller`. Nothing was
upgraded yet.

### Undo Step 3

1. Set `omada_image_tag` back to `6.3.0.45` in a branch of the inventory (and of `deevnet.mgmt`)
2. `sudo systemctl stop omada-controller` on `dv02nms001v01`
3. Move the upgraded data aside and restore the snapshot:
   `sudo mv /opt/omada-controller /opt/omada-controller.6.3.0.112-failed && sudo tar --selinux --xattrs --acls -xzpf /opt/omada-controller-backup/omada-6.3.0.45-data-<date>.tar.gz -C /opt`
4. `ansible-playbook playbooks/site.yml --limit dv02nms001v01` from those branches. The 6.3.0.45 image is still loaded on the VM
5. Check `/api/info` reports 6.3.0.45 with the same `omadacId`, and the AP reconnects

If the snapshot will not open, follow [Restore the settings backup](/docs/runbook/substrate/recovery/omada-controller-recovery/#restore-the-settings-backup)
with the backup from the prerequisites.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the 6.3.0.112 tarball staged, its digest recorded, MongoDB major the same
- [x] Step 2: the controller stopped cleanly and the snapshot on `dv02nms001v01` and the Builder
- [x] Step 3: 6.3.0.112 running with the same `omadacId`, `configured: true`, and the Substrate CA certificate
- [x] Step 4: the AP Connected, and the listening ports checked against the firewall list
- [x] Step 5: the wireless plan run clean, a backup on 6.3.0.112 merged, `make discover` at 6.3.0.112
- [x] Step 6: the `omada-api` markers moved to 6.3.0.112 in all three collections
- [x] Verification: a day on 6.3.0.112 with no health alert
- [x] For an Upgrade: `make discover` (`deevnet.mgmt`) run after it, and the Software Catalog updated from its report
- [x] Runbook: [Omada Controller Upgrade](/docs/runbook/substrate/lifecycle/omada-controller-upgrade/) rewritten for `dv02nms001v01`, with the role run in place of the hand `podman create`

## Outcome

**The controller runs 6.3.0.112 with its data, its identity and its certificate.** Run on
2026-12-12 from the Builder, every step from merged branches: inventory
[#169](https://github.com/deevnet/ansible-inventory-deevnet/pull/169), deevnet.mgmt
[#166](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/166), deevnet.builder
[#83](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/83).

| Step | Time (UTC) | Result |
|---|---|---|
| Prerequisites | before 15:16 | Settings backup on 6.3.0.45 taken 09:58 EST, sealed, [inventory#170](https://github.com/deevnet/ansible-inventory-deevnet/pull/170). `/opt/omada-controller` 600 MB, 23 GB free. The 2026-10-06 snapshot was still on the VM; none on the Builder |
| 1 | 15:18 | `omada-controller-6.3.0.112.tar` on both artifact servers, `latest` pointing at it. Digest `sha256:71ec52a72fe8d13e0a0a4a1087b07734ea60e86512399f90b71a315765139057`, built 2026-12-11 08:31 UTC. MongoDB 8.0.34 in 6.3.0.45, 8.0.40 in 6.3.0.112: same major |
| 2 | 15:20:02–15:23 | Before: `controllerVer` 6.3.0.45, `omadacId` `ddaddfd8ce39022838ef3151d7f2774e`. Stopped 15:20:48; `mongod shutdown complete`, exit 0; the unit `failed`, as expected. Snapshot `omada-6.3.0.45-data-2026-12-12.tar.gz`, 284 MB, sha256 `a7b89d02d9b913924fad60042a34947ea827e053c15a6a951a23302f889400d6`; copied to the Builder in 27 s at 10 MB/s, the sum checked |
| 3 | 15:23:13–15:25:40 | The role loaded the tarball, replaced the container and started it. `Omada Controller started` 15:25:46. `/api/info`: 6.3.0.112, the same `omadacId`, `configured: true`. 8043 serves the Substrate CA certificate |
| 4 | 15:27 | The AP `connected`. Ports exactly as on 6.3.0.45: TCP 8043, 8088, 8843, 29811–29817 open and bound; 8044 and UDP 19810 bound and left closed, as the role intends; MongoDB on 127.0.0.1:27217. The gRPC fix opened or closed nothing |
| 5 | 15:28–15:32 | `omada-wireless.yml` plan: the endpoint check passed, nothing to create, differ or recreate. Settings backup on 6.3.0.112 staged 10:29 EST, sealed, [inventory#171](https://github.com/deevnet/ansible-inventory-deevnet/pull/171). `make discover`: 6.3.0.112. The API's `/readyz` 503 only for OpenBao `sealed`, as between sessions; the controller is not one of its checks |
| 6 | 15:35 | `/api/info`, the one UNDOCUMENTED call, re-tested: same fields. Markers moved in [deevnet.net#62](https://github.com/deevnet/ansible-collection-deevnet.net/pull/62), [deevnet.mgmt#167](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/167), [deevnet.builder#84](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/84) |

**Departures.**

- **The snapshot copy did not use `rsync`.** `dv02nms001v01` has none. It was read over SSH as the
  automation account with `sudo cat`, limited to 10 MB/s by a pipe, then moved into place as root,
  `0600`.
- **The role run reported two changes outside the controller**, both benign. `proxmox_vm`'s
  configure task reports a change on every run, because `proxmox_kvm` with `update: true` does. A
  check-mode run straight after found nothing to change. `update_check` installed the watchers'
  check from `deevnet.builder` main (the ADR-0046 hardware-profile check), not yet applied to this VM.
- **Step 4's `DVNTM` client lease was not checked by hand.** The AP is Connected and the plan found
  every SSID as declared.
- **The Builder has no cold fallback controller.** It went with the Builder's rebuild; the
  recovery runbook now says so.
- **Closed the same day, without the day's watch**, on the owner's call. By then the controller had
  carried the AP's firmware upgrade ([CHG-0119](/docs/changes/2026/0119-ap-firmware-1-3-13/)) and
  the core router's reboot ([CHG-0120](/docs/changes/2026/0120-core-router-26-7-11/)), and the
  health watcher had raised nothing for it.
