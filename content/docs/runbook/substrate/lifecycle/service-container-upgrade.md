---
title: "Service Container Upgrade"
weight: 3
---

# Service Container Upgrade

How a service that runs as a container on a substrate service VM moves to a new release: OpenBao,
PowerDNS, the Deevnet API's PostgreSQL, VerneMQ and its PostgreSQL, the log store, the metrics store,
Alertmanager, ntfy, Grafana, silo and the service proxy's nginx. **Every such upgrade is a change
record that follows the same shape: stage the image, copy what the service keeps, move the pin, run
the role, verify through the service's callers, and tell discovery.** It was worked out in
[CHG-0104](/docs/changes/2026/0104-openbao-2-7-3/) (OpenBao) and
[CHG-0105](/docs/changes/2026/0105-log-store-upgrade/) (the log store); start a new record from
the one nearest to it. The Omada controller has [its own procedure](/docs/runbook/substrate/lifecycle/omada-controller-upgrade/).

Every command on this page runs on the Builder, with the inventory decrypted.

---

## Before the change

**Read what changes between the running release and the target, against how this site uses the
service.** The record says which release notes were read, and what in them touches this site: a
flag, a config syntax, an on-disk format, an API the roles or the Deevnet API call.

**Decide whether the store can go back.** A service whose new release rewrites its data cannot be
opened by the old one again. OpenBao 2.7 could not be reopened by 2.6, so swapping the image back
did not undo CHG-0104; restoring a copy of the data directory did. Assume the same of any service
that keeps state, unless its release notes say otherwise.

**Pick the release that fixes what drove the change, not always the newest.** CHG-0105 took vmauth
v1.156.0, which fixed its advisories and matched the metrics store's release, over v1.157.0.

| Where the pin is | What it pins |
|---|---|
| The role's defaults, or the inventory where a host overrides them (silo on `dv02obj001v01`) | What the role runs |
| `group_vars/artifact_servers.yml` in the inventory | What the artifact servers mirror from upstream |
| `deevnet-container-image-factory` | VerneMQ and silo, built from source rather than mirrored |
| The Deevnet API repository's `make stage-*` targets | The writers (`deevnet-log-user`, `deevnet-broker-account`), which are binaries rather than images |

## 1. Stage the image

**The VMs never pull; the image reaches them from the Builder.** For a mirrored image, move the pin in
`artifact_servers.yml`, then:

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit artifact_servers --tags container-images
```

**Verify:** the new tarball is in `/srv/deevnet-http/container-images/<name>/`, the old one beside it,
on every artifact server. For a built image, the factory's own build and stage come first.

## 2. Copy what the service keeps

**Stop the service, copy its data directory beside itself, and start it again.** This is the way back
for a store the new release rewrites, and it costs a minute's outage:

```bash
ssh <vm> 'sudo systemctl stop <unit> && sudo cp -a /srv/<service>/data /srv/<service>/data-<old version> && sudo systemctl start <unit>'
```

**Verify:** both directories are the same size, and the unit is active. Check first that the disk has
room for a second copy. A service that keeps nothing (vmauth, the service proxy, Alertmanager's
routes, which the writer renders) needs no copy.

OpenBao is copied sealed, outside a work session.

## 3. Move the pin and run the role

**Move the role's pin, then run only that service's role on only its VM.** Where one role runs two
services, as `victorialogs` runs VictoriaLogs and vmauth, move one at a time by holding the other at
its running release with `-e`:

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit <vm> --tags <role's tag>
```

**Verify:**

1. The play ends with no failure, its own health checks passing
2. `ssh <vm> 'sudo podman inspect -f "{{.ImageName}}" <container>'` names the new release
3. The container's log since the restart shows no error about its data
4. The service answers its row in [Build Verification](/docs/runbook/substrate/building-recovery/build-verification/#management-plane-services)

## 4. Verify through the callers

**A service is upgraded when what depends on it still works, not when its container is up.** Check
it the way its callers use it: the Deevnet API's `/readyz` for OpenBao and PostgreSQL; a tenant
reconcile for anything the API writes to; the operator's query, the bridge's partition, a tenant's
Grafana panels and vmalert's journal for the log and metrics stores. Each platforms page under
[Management Plane](/docs/platforms/management-plane/) names the service's callers.

## 5. Tell discovery

```bash
make discover
# then, in deevnet.builder: make update-watch-now
```

**Verify:** the discovery report lists the new release, and the update watcher no longer lists what
drove the change. Update the [Software Catalog](/docs/platforms/software-catalog/) row in the same
change.

## Going back

**Undo in reverse order, and only while the copy is still a complete undo.** Swap the pin back with
`-e <role>_version=<old>` and run the role; for a store the new release rewrote, stop the service,
move the new data aside, and copy the old back first. Once something the site needs has been written
under the new release — a log line, a secret, a certificate — restoring the copy loses it, and the way
back is forward.

**Delete the copy when the change closes**, and say so in the record.
