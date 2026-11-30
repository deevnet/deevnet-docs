---
title: "CHG-0105: Log Store Upgraded, VictoriaLogs v1.55.0 and vmauth v1.156.0"
weight: -105
---

# CHG-0105: Log Store Upgraded, VictoriaLogs v1.55.0 and vmauth v1.156.0

| | |
|---|---|
| **Date** | 2026-11-30 |
| **Change type** | Upgrade |
| **Classification** | Disruptive, briefly |
| **Status** | **Planned** |
| **Window** | About half an hour, operator at the Builder. Ingest and queries are refused for about a minute while the data is copied (step 2), then for seconds at each container's restart (steps 3 and 4) |
| **Site** | mobile |
| **Systems** | `dv02obs001v01` (the observability store: VictoriaLogs, vmauth); `dv00bld001p01` and `dv02bld001v01` (the artifact servers) |
| **Automation** | `deevnet.builder`: `playbooks/site.yml --tags container-images`. `deevnet.mgmt`: `playbooks/site.yml --tags log-store`, `make discover`. Inventory: `artifacts_podman_images` in `mobile/group_vars/artifact_servers.yml` |
| **Risk** | Low to medium. vmauth holds no state, so swapping its image back undoes it. VictoriaLogs' changelog doesn't say whether v1.52.0 can open a store that v1.55.0 has written, so the way back for it is a copy of the data directory taken in step 2. The most likely problem is a tenant query that worked before now hitting v1.55.0's new memory limit or `-search.maxQueryLen` on `extra_filters` |
| **Related changes** | [CHG-0103](/docs/changes/2026/0103-upstream-watch/) (the upstream watch that found the advisories), [CHG-0018](/docs/changes/2026/0018-central-log-store/) (the log store), [CHG-0065](/docs/changes/2026/0065-tenant-removal-leftovers/) (the delete API), [CHG-0070](/docs/changes/2026/0070-tenant-metrics-store/) (the metrics store behind the same vmauth), [CHG-0104](/docs/changes/2026/0104-openbao-2-7-3/) (the same shape of undo) |
| **Related incidents** | None |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**vmauth runs v1.152.0, which has three published security advisories, all medium.** The update
watcher (CHG-0103) found them, and they were triaged as an advisory on 2026-11-28:

| Advisory | What | Fixed in |
|---|---|---|
| [GHSA-8g4f-32hw-vqf8](https://github.com/VictoriaMetrics/VictoriaMetrics/security/advisories/GHSA-8g4f-32hw-vqf8) | Denial of service through unbounded ZSTD decompression in the native import API | v1.153.0 |
| [GHSA-m2x2-9xpq-mmq5](https://github.com/VictoriaMetrics/VictoriaMetrics/security/advisories/GHSA-m2x2-9xpq-mmq5) | DOM XSS through a URL-controlled server URL | v1.154.0 |
| [GHSA-rpfx-hrcp-f73x](https://github.com/VictoriaMetrics/VictoriaMetrics/security/advisories/GHSA-rpfx-hrcp-f73x) | The brute-force slowdown is skipped when requests fall back to `unauthorized_user` | v1.154.0 |

This site has no `unauthorized_user`, so the third one cannot be reached here. The first two can.

**VictoriaLogs, behind it, runs v1.52.0, three minor releases behind v1.55.0.** The releases in
between carry security fixes of their own:

- the web UI sanitises rendered HTML and Markdown, against XSS
- `hidden_fields_filters` can no longer be overridden from the request body
- `/delete/run_task` takes POST only
- two Go toolchain updates

Both containers are deployed by the same `victorialogs` role on the same host, so they go in one
change and one window. Each is still restarted and checked on its own: VictoriaLogs first, then
vmauth.

**vmauth goes to v1.156.0, not v1.157.0.** It fixes all three advisories and is the release the
metrics store and vmalert already run (`metrics_store_version`), which puts every VictoriaMetrics
component on the host on one release. v1.157.0 adds only a `url_map` matching option this site
doesn't use. It can follow with the metrics store's next upgrade.

## Goal

- `dv02obs001v01` runs `docker.io/victoriametrics/victoria-logs:v1.55.0` and
  `docker.io/victoriametrics/vmauth:v1.156.0`
- The log store's play runs to the end, with the role's own checks passing: vmauth healthy, the
  second render of `auth.yml` matching the first, and a request with no token refused
- The operator's read token queries the store through `logs.mobile.deevnet.net`, and logs from
  before the upgrade are still there
- The log bridge keeps writing, tenants' Grafana logs and metrics panels load, and vmalert queries
  without errors
- The update watcher reports no advisory for vmauth

## Scope

**In scope:** the VictoriaLogs image, v1.52.0 to v1.55.0; the vmauth image, v1.152.0 to v1.156.0;
their tarballs on the artifact servers.

**Out of scope:**

- any change to either container's flags or to `auth.yml`
- the metrics store and vmalert (already on v1.156.0)
- Grafana (13.2), nginx (1.29, past end of life), Alertmanager and ntfy, which are on the same host
  but are separate items

## What changes upstream, against this site

**None of the changes from v1.52.0 to v1.55.0 (VictoriaLogs) or from v1.152.0 to v1.156.0 (vmauth)
touches anything this site uses.** Sources: the
[VictoriaMetrics changelog](https://docs.victoriametrics.com/victoriametrics/changelog/) and the
[VictoriaLogs changelog](https://docs.victoriametrics.com/victorialogs/changelog/), read 2026-11-30.

| Change | Here |
|---|---|
| vmauth v1.154.0: requests with an invalid token are slowed by 2–3 s, even when `unauthorized_user` has URLs (the GHSA-rpfx fix). v1.154.1: not when no `users` are configured | No `unauthorized_user`; `deevnet-log-user` writes only `users` with `url_map`. Valid tokens are not delayed. The role's no-token check may take a few seconds longer |
| vmauth v1.153.0: OIDC single sign-on, `access_log.headers` | Not used; additive |
| v1.155.0 (both): a `-healthcheck` command-line flag | Not used. `/health` on vmauth's internal listener is unchanged, and the role still waits on it |
| VictoriaLogs v1.52.1, v1.53.0: `/delete/run_task` POST only | `deevnet-log-user` already POSTs to it (`cmd/deevnet-log-user/main.go`, `runDeleteTask`). `GET /delete/active_tasks` is unchanged |
| VictoriaLogs v1.53.0: `/internal/*` POST only; `/select/vmalert/*` `config` and `reload` need `-httpAuth.*` | Neither is called. vmauth routes only `/select` and `/insert` |
| VictoriaLogs v1.53.0: a `-deleteAuthKey` flag for `/delete/*` | Left unset. `/delete/*` stays on the loopback listener, which vmauth never routes a tenant to |
| VictoriaLogs v1.53.0: metric `vl_udp_reqests_total` renamed `vl_udp_requests_total`. v1.55.0: the slow-query log's `totalDuration` renamed `executionDuration` | Neither is used by any dashboard or alert rule here |
| VictoriaLogs v1.54.0: with `VL-Msg-Field`, OpenTelemetry bodies go to `body`; `sort_direction` added to `/select/logsql/query` | No OpenTelemetry ingest. Additive |
| VictoriaLogs v1.52.2, v1.54.0: `-search.maxQueryLen` now covers `extra_filters`; `limit=N` returns the right logs | Tenant partitions are selected by vmauth's headers, not by long `extra_filters`. A changed result for `limit=N` is a fix |
| VictoriaLogs v1.55.0: a query that cannot get memory under a new limit fails with an error instead of risking a crash | Accepted. Tenant dashboards are checked in step 4 |
| VictoriaLogs on-disk format and downgrade | **Not mentioned either way.** Not assumed: the data directory is copied before the upgrade |

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| v1.52.0 cannot open the store after v1.55.0 has written it | `dv02obs001v01` | The data directory copied with VictoriaLogs stopped (step 2) |
| Logs sent while a container is down are refused | Senders: the log bridge, substrate hosts, tenants | Each outage is seconds, apart from step 2's copy; the bridge and agents retry |
| A tenant query that worked under v1.52.0 is refused under v1.55.0 | Tenant dashboards and vmalert's log rules | Checked in step 4. The way back is the undo below |
| vmauth v1.156.0 reads `auth.yml` differently | Every caller of the store | No config syntax changed in the range. The role refuses a request with no token and re-renders `auth.yml` after start. The undo is an image swap |

## Prerequisites

- [ ] The inventory's and the collection's branches merged: the new tags in the role defaults and the artifact list
- [ ] Vault decrypted, collections built (`make install-dev` in `deevnet.builder` and `deevnet.mgmt`)
- [ ] Free space on `/srv` on the observability store for a second copy of the data: `ssh dv02obs001v01 'sudo du -sh /srv/victorialogs/data; df -h /srv'`. If it does not fit, the undo for VictoriaLogs is forward only, and this record says so before step 3

## Procedure

### Step 1: The tarballs on the artifact servers

Not disruptive. The old tarballs stay beside the new ones.

**Run:**

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit artifact_servers --tags container-images
```

**Verify:**

1. `/srv/deevnet-http/container-images/victoria-logs/victoria-logs-v1.55.0.tar` exists, with `victoria-logs-v1.52.0.tar` beside it
2. `/srv/deevnet-http/container-images/vmauth/vmauth-v1.156.0.tar` exists, with `vmauth-v1.152.0.tar` beside it
3. `victoria-logs-latest.tar` and `vmauth-latest.tar` point to the new tarballs

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: The store copied

Disruptive for about a minute: VictoriaLogs is stopped while its data is copied.

**Run:**

```bash
ssh dv02obs001v01
sudo systemctl stop victorialogs
sudo cp -a /srv/victorialogs/data /srv/victorialogs/data-v1.52.0
sudo systemctl start victorialogs
```

**Verify:**

1. `sudo du -s /srv/victorialogs/data /srv/victorialogs/data-v1.52.0` gives the same size for both
2. `sudo systemctl is-active victorialogs vmauth` reports both active

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: VictoriaLogs v1.55.0

Disruptive for seconds: VictoriaLogs is recreated. vmauth is pinned to its running release, so
it is left alone.

**Run:**

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store \
  -e victorialogs_vmauth_version=v1.152.0
```

**Verify:**

1. The play ends with no failure, the role's vmauth health and no-token checks passing
2. `ssh dv02obs001v01 'sudo podman inspect -f "{{.ImageName}}" victorialogs'` shows `v1.55.0`
3. `ssh dv02obs001v01 'sudo podman logs --since 10m victorialogs' | grep -iE 'error|panic'` shows nothing about opening partitions
4. The operator's read token queries `https://logs.mobile.deevnet.net/select/logsql/query` and gets
   200, with logs from before step 2 and logs from after step 3

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: vmauth v1.156.0, and the store checked through

Disruptive for seconds: vmauth is recreated.

**Run:**

```bash
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store
```

**Verify:**

1. The play ends with no failure; only vmauth's container changes
2. `sudo podman inspect -f "{{.ImageName}}" vmauth` shows `v1.156.0`
3. The operator's read query through `logs.mobile.deevnet.net` answers 200; one with no token is refused
4. The log bridge's partition has entries from the last few minutes
5. A tenant's Grafana organisation loads its logs and metrics panels
6. `ssh dv02obs001v01 'sudo journalctl -u "vmalert@*" --since "-15min"' | grep -i error` shows nothing new

**Undo:** [Undo Step 4](#undo-step-4)

### Step 5: The site read

**Run:**

```bash
make discover
# then, on the Builder: make update-watch-now (deevnet.builder)
```

**Verify:**

1. The discovery report lists VictoriaLogs v1.55.0 and vmauth v1.156.0 on `dv02obs001v01`
2. The update watcher lists no advisory for vmauth. v1.157.0 may still show as a newer release

**Undo:** None needed.

## Verification

Each point of the [Goal](#goal) is checked by the step that names it:

- the versions: steps 3, 4 and 5
- the play and its own checks: steps 3 and 4
- the operator's query and the history from before the upgrade: step 3
- the bridge, Grafana and vmalert: step 4
- the watcher clear: step 5

## Undo

Steps are undone in reverse order. **For VictoriaLogs, undo stops being practical once the logs
written since step 2 matter:** restoring the copy loses them. After that, the way back is forward.

### Undo Step 4

Back to vmauth v1.152.0. It holds no state, and its image is still in the VM's podman storage:

```bash
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store \
  -e victorialogs_vmauth_version=v1.152.0
```

Then set `victorialogs_vmauth_version` back in the role default.

### Undo Step 3

Back to VictoriaLogs v1.52.0 on the store as it was at step 2:

```bash
ssh dv02obs001v01
sudo systemctl stop vmauth victorialogs
sudo mv /srv/victorialogs/data /srv/victorialogs/data-v1.55.0-failed
sudo cp -a /srv/victorialogs/data-v1.52.0 /srv/victorialogs/data
```

Then run the play with `-e victorialogs_version=v1.52.0`, and set the role default back. Verify
that the operator's query answers 200 with the history from before step 2.

### Undo Step 2

`sudo rm -rf /srv/victorialogs/data-v1.52.0` on the observability store. Only once the change is
complete or abandoned.

### Undo Step 1

Restore the inventory's two artifact entries. The new tarballs can stay.

## To close

**This change closes when every item below is done.**

- [ ] Step 1: both tarballs on the artifact servers
- [ ] Step 2: the store copied, the copy the same size
- [ ] Step 3: VictoriaLogs v1.55.0, the history from before step 2 readable
- [ ] Step 4: vmauth v1.156.0; bridge, Grafana and vmalert working
- [ ] Step 5: `make discover` run, and the Software Catalog updated from its report
- [ ] The update watcher clear of vmauth advisories
- [ ] The copy `/srv/victorialogs/data-v1.52.0` deleted

## Outcome

To be written when the change is run.
