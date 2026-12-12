---
title: "Omada Controller Upgrade"
weight: 3
aliases:
  - /docs/runbook/lifecycle/omada-controller-upgrade/
---

# Omada Controller Upgrade

How the Omada controller on `dv02nms001v01` is upgraded to a new version in place, keeping its
data. Each upgrade is a change: open a [change record](/docs/runbook/substrate/change-management/change-record-template/)
of type **Upgrade**. Its steps are the ones below.

If an upgrade goes wrong, or the controller's data is damaged, see
[Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/).

| | |
|---|---|
| Runs as | `mbentley/omada-controller` under podman, `omada-controller.service`, on `dv02nms001v01` |
| Data | `/opt/omada-controller` (`data`, `work`, `logs`) |
| Snapshots | `/opt/omada-controller-backup/` on `dv02nms001v01`, copied to the same path on the Builder |
| Images | Tarballs on the artifact server, declared in `artifacts_podman_images` (`group_vars/artifact_servers.yml`) |
| Version pin | `omada_image_tag` in `group_vars/network_controllers/vars.yml` |

The steps were first run on the Builder, where the controller ran until
[CHG-0008](/docs/changes/2026/0008-domain-vms-build-out/) ([CHG-0004](/docs/changes/2026/0004-omada-controller-upgrade/)),
and are written here as they ran on `dv02nms001v01` in
[CHG-0118](/docs/changes/2026/0118-omada-controller-6-3-0-112/) (6.3.0.45 to 6.3.0.112). **The
`omada_controller` role swaps the image, not a hand `podman create`**: the role mounts the Substrate
CA certificate at `/cert`, and a container created by hand without it comes up on the image's
self-signed one.

{{< hint danger >}}
**An upgrade is one-way.** The first start on a new version upgrades the database, and an
older controller cannot open it afterwards. The only way back is the snapshot taken in
[step 2](#2-record-stop-snapshot), so that step is not optional.

Do **not** use `playbooks/upgrade-omada.yml` in the builder collection. It hard-codes a fresh
install and deletes the data directories.
{{< /hint >}}

---

## Choosing the version

- **Pin the build, not a tag family.** Use the exact version tag (for example `6.3.0.45`), not
  `6.3` and never `latest`, so a rebuild restores what was verified.
- **Check what the devices need.** Switch and AP release notes name a recommended controller
  version. Read them before choosing a target.
- **A controller major version can bring a MongoDB major upgrade.** Controller 5 to 6 did, and
  the image documents a separate migration for it. This procedure covers upgrades within a
  MongoDB major version only. Compare `mongod --version` in the old and new images first.
- **A new release is a risk of its own.** When the target is only days old, stage the
  previous mature release as a fallback as well, so the way back does not have to be fetched
  on the day.

---

## 1. Pin and stage the image

**The new version is pinned before the window, and staged while the controller still runs**, so the
outage covers only the swap.

1. One pull request each, merged before the window: the inventory (`omada_image_tag`; the
   `omada-controller` entry in `artifacts_podman_images` and its `latest_symlink` moved to the new
   tag, the old tag kept as its own entry), `deevnet.mgmt` (the role default `omada_image_tag`) and
   `deevnet.builder` (the cold fallback's `omada_image_tag`, which must match
   `omada-controller-latest.tar`).
2. Stage the tarball, and check MongoDB's major version has not moved:

   ```bash
   cd ansible-collection-deevnet.builder
   ansible-playbook playbooks/site.yml --limit artifact_servers --tags container-images
   sudo podman image inspect docker.io/mbentley/omada-controller:<tag> --format '{{.Digest}}'
   sudo podman run --rm --network none --entrypoint mongod docker.io/mbentley/omada-controller:<old-tag> --version
   sudo podman run --rm --network none --entrypoint mongod docker.io/mbentley/omada-controller:<tag> --version
   ```

{{< hint warning >}}
**Once the inventory pin merges, any `deevnet.mgmt` run against `dv02nms001v01` recreates the
controller on the new image**, upgrading its data with no snapshot taken. Run step 2 before anything
else touches the VM.
{{< /hint >}}

## 2. Record, stop, snapshot

```bash
curl https://localhost:8043/api/info        # controllerVer and omadacId, to compare after
sudo systemctl stop omada-controller
```

The unit stops with `podman stop -t 120`, giving MongoDB time to shut down cleanly. systemd
then reports the unit as **failed**, because podman exits 143 on SIGTERM. That is expected.
What matters is that `/opt/omada-controller/logs/mongod.log` ends with
`mongod shutdown complete`. Confirm that before archiving:

```bash
sudo mkdir -p -m 0700 /opt/omada-controller-backup
sudo tar --selinux --xattrs --acls -czpf \
  /opt/omada-controller-backup/omada-<current-version>-data-<date>.tar.gz -C /opt omada-controller
cd /opt/omada-controller-backup && sudo sha256sum omada-<current-version>-data-<date>.tar.gz \
  | sudo tee omada-<current-version>-data-<date>.tar.gz.sha256
```

Copy both files to `/opt/omada-controller-backup/` on the Builder (root, `0600`) and check the
sum there. `dv02nms001v01` has no `rsync`, so read them over SSH as the automation account with
`sudo cat`, limited to 10 MB/s, the limit for bulk copies.

## 3. Recreate the container on the new image

The role loads the staged tarball, replaces the container on the new image with the same mounts
and environment, starts the unit, and waits for the controller to answer:

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02nms001v01
```

From 6.3.0.45 to 6.3.0.112 the controller was down about five minutes, stop to answer.

## 4. Verify

`/api/info` should report the new `controllerVer` with the **same** `omadacId` and
`configured: true`, and port 8043 should still serve the Substrate CA's certificate. The first start upgrades the database; from 6.1 to 6.3 that took under a
minute. `logs/server.log` should show `Database upgraded`, then
`Omada Network Application started`.

Then confirm that automation still works. The `a_autoprov` account logging in over
`/{omadacId}/api/v2/login` and listing the site is the path every deevnet playbook takes. The
browser may show blank pages or 404s after an upgrade; force-reload or clear the cache.

## 5. Check the ports and the markers

**The ports it binds are compared with the role's firewall list**
(`ss -tlnup` on the VM against `omada_firewall_ports_tcp` and `_udp`). A port that opens or closes
changes the list only with a documented use. Then, per
[ADR-0009 §3](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/), run
`playbooks/omada-wireless.yml` in plan mode (its endpoint check covers the documented calls),
re-test the `UNDOCUMENTED` ones by hand, and move every `omada-api` marker and
`omada_marked_version` to the new version, one pull request per collection.

## 6. Back up the upgraded controller

A settings backup restores onto its own version or newer, never older, so take one on the new version
and commit it through a pull request:

```bash
cd ansible-collection-deevnet.net
make backup-wireless
```
