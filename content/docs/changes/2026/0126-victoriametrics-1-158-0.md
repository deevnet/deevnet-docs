---
title: "CHG-0126: Metrics Store, vmauth and vmalert Patched to v1.158.0"
weight: -126
---

# CHG-0126: Metrics Store, vmauth and vmalert Patched to v1.158.0

| | |
|---|---|
| **Date** | 2026-12-21 |
| **Change type** | Upgrade |
| **Classification** | Disruptive, briefly |
| **Status** | **Complete.** 2026-12-21: all five on v1.158.0, the pre-upgrade copy deleted |
| **Window** | About half an hour, operator at the Builder. Metrics ingest and queries are refused for seconds while the store is copied (step 2) and at each container's restart (steps 3 and 4); log ingest and queries for seconds at vmauth's restart. Ran 2026-12-21 12:43–12:50 UTC, with no tenant traffic in the window |
| **Site** | mobile |
| **Systems** | `dv02obs001v01` (the observability store: vmstorage, vminsert, vmselect, vmauth, the tenants' vmalert); `dv00bld001p01` and `dv02bld001v01` (the artifact servers) |
| **Automation** | `deevnet.builder`: `playbooks/site.yml --tags container-images`. `deevnet.mgmt`: `playbooks/site.yml --tags metrics-store`, `--tags alerting`, `--tags log-store`, `make discover`. Inventory: `artifacts_podman_images` in `mobile/group_vars/artifact_servers.yml` |
| **Risk** | Low. vmauth and vmalert hold no state, so swapping their images back undoes them. vmstorage v1.158.0 writes only the per-day index, and v1.156.0 cannot search what it writes, so the way back for the store is a copy of its data directory taken in step 2. The store holds under a megabyte |
| **Related changes** | [CHG-0105](/docs/changes/2026/0105-log-store-upgrade/) (vmauth's last upgrade, whose method this follows), [CHG-0070](/docs/changes/2026/0070-tenant-metrics-store/) (the metrics store), [CHG-0107](/docs/changes/2026/0107-ingest-concurrency-cap/) (vmauth's per-tenant ingest cap), [CHG-0125](/docs/changes/2026/0125-openbao-2-7-4/) (the same shape of undo) |
| **Related incidents** | None |
| **Related runbooks** | [Patching](/docs/runbook/substrate/lifecycle/patching/) |

---

## Summary

**The metrics store (vmstorage, vminsert, vmselect) and vmauth run v1.156.0, which has two
published medium advisories, and v1.158.0 fixes both.** The update watcher found them on 2026-12-10
and 2026-12-12. vmalert runs from the same release and moves with them, as its catalog row says it
is kept.

| Advisory | Severity | What it is | Here |
|---|---|---|---|
| GHSA-4rq4-m962-f6vc | medium | vmselect merged several `extra_filters` arguments with `or`, so a client behind a proxy that enforces one could widen it with another | Not reachable: each tenant's partition is in vmauth's `url_prefix` path (`/select/<account>:<project>/`), not in `extra_filters`, and no route here sets `extra_filters` |
| GHSA-pmpp-45mf-4rc3 | medium | `vmbackup`'s server-side copy writes outside its destination for an object key with `../` | Not used: no `vmbackup` here |

Neither is reachable on this site, so this is a patch within the running line, not an urgent fix.
It also brings v1.157.0's and v1.158.0's fixes, among them vmselect returning broken connections to
its pool and vmalert losing results at shutdown.

## Goal

- vmstorage, vminsert and vmselect on `dv02obs001v01` run `v1.158.0-cluster`; vmauth runs `v1.158.0`; every tenant's vmalert runs the v1.158.0 binary
- The metrics written before the change are still found by a query through vmauth, and new samples are written and found
- Log ingest and queries through vmauth answer as before; a request with no token is refused
- No error or panic in the containers' or vmalert's logs
- The update watcher reports no advisory for vmauth or the VictoriaMetrics cluster

## Scope

**In scope:** the images of vmstorage, vminsert, vmselect, vmauth and vmalert, from v1.156.0 to
v1.158.0; their tarballs on the artifact servers.

**Out of scope:** VictoriaLogs (its own release line); Grafana, Alertmanager and ntfy on the same VM;
the take-home backend image in `deevnet-image-factory`, which carries its own vmutils and cluster
pins and moves with its next build.

## What changes upstream, against this site

**Only the index change touches this site, and it changes the undo, not the running store.**
Sources: the [v1.157.0](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.157.0)
and [v1.158.0](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.158.0) release
notes, read 2026-12-21.

| Change | Here |
|---|---|
| v1.158.0: vmstorage writes only one index type, the per-day index unless `-disablePerDayIndex=true`. Existing data stays searchable. **Downgrading makes data written by the new version unsearchable.** From older than v1.133.0, go through v1.148.0 first | The flag is not set, so the store keeps the per-day index. The store is on v1.156.0, past v1.133.0. The way back is the copy from step 2, not the image |
| v1.158.0: state-changing endpoints such as `/api/v1/admin/tsdb/delete_series` refuse `GET` | `deevnet-log-user`'s metrics purge already POSTs to `delete_series` (`cmd/deevnet-log-user/main.go`, `purgeMetrics`). Nothing else here calls them |
| v1.158.0: several `extra_filters` are merged with `and` | No route here sets `extra_filters` |
| v1.157.0: vmauth `url_map` gains `src_headers_match_all` and `src_query_args_match_all` | Not used; additive. Without them, routing is as before |
| v1.157.0: vmalert `-datasource.queryTimeout`; vminsert `-rpc.compressLevel` | Not set; defaults keep the old behaviour |
| v1.157.0: `vmctl` and vmagent's Vultr discovery change | Neither runs here |
| v1.158.0: base image Alpine 3.24.3 to 3.25.0; v1.157.0: Go 1.27.4 | The images still start as before: checked in steps 3 and 4 |

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| v1.158.0 cannot be undone by the image for the store | vmstorage on `dv02obs001v01` | The storage directory copied with vmstorage stopped (step 2) |
| Ingest and queries refused while containers restart | Tenants' metrics and logs: writers retry, dashboards show a gap of seconds | Done in one sitting; each restart is seconds |
| A tenant's vmalert does not start on the new binary | Its alert rules stop being evaluated | Step 3 checks every `vmalert@` unit active; undo by the image |
| The images' copy to the second artifact server hangs the core router | `dv02cor002p01` (INC-0005) | About 100 MB in all; the router checked after step 1 |

## Prerequisites

- [x] The inventory's and the collection's branches merged, or the change run from them: v1.158.0 in the three role defaults and the artifact list (run from the branches)
- [x] Vault decrypted, collections built (`make install-dev` in `deevnet.builder` and `deevnet.mgmt`)
- [x] Free space on `/srv` on `dv02obs001v01` for a second copy of `/srv/victoriametrics/storage`

## Procedure

### Step 1: The tarballs on the artifact servers

Not disruptive. The v1.156.0 tarballs stay beside the new ones.

**Run:**

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit artifact_servers --tags container-images
```

**Verify:**

1. `vmstorage-v1.158.0-cluster.tar`, `vminsert-v1.158.0-cluster.tar`, `vmselect-v1.158.0-cluster.tar`, `vmauth-v1.158.0.tar` and `vmalert-v1.158.0.tar` exist on both servers, the same SHA-256 on each, with the v1.156.0 tarballs beside them
2. The core router answers: `curl -sk -o /dev/null -w '%{http_code}\n' https://10.20.99.1`

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: The store copied

Disruptive for seconds: vmstorage is stopped while its data is copied.

**Run** (as root on `dv02obs001v01`):

```bash
systemctl stop vmstorage
cp -a /srv/victoriametrics/storage /srv/victoriametrics/storage-v1.156.0
systemctl start vmstorage
```

**Verify:**

1. `diff -r /srv/victoriametrics/storage /srv/victoriametrics/storage-v1.156.0` reports nothing, before the start
2. `systemctl is-active vmstorage vminsert vmselect` reports all three active

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: The metrics store and vmalert on v1.158.0

Disruptive for seconds: vmstorage, vminsert and vmselect are recreated, and each tenant's vmalert restarted.

**Run:**

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags metrics-store
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags alerting
```

**Verify:**

1. Both plays end with no failure
2. vmstorage, vminsert and vmselect run `v1.158.0-cluster`; the vmalert binary reports v1.158.0, and every `vmalert@` unit is active
3. The containers' logs since the restart show no error or panic
4. A query to vmselect for a series written before step 2 returns it

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: vmauth on v1.158.0, and the store checked through

Disruptive for seconds: vmauth is recreated.

**Run:**

```bash
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store
```

**Verify:**

1. The play ends with no failure, the role's vmauth health and no-token checks passing
2. vmauth runs `v1.158.0`; its log shows no error
3. A sample written through vminsert after the upgrade is found through vmselect
4. The log store answers through vmauth

**Undo:** [Undo Step 4](#undo-step-4)

### Step 5: The site read

**Run:**

```bash
make discover
# then, on the Builder: make update-watch-now (deevnet.builder)
```

**Verify:**

1. The discovery report lists vmauth v1.158.0 and the cluster v1.158.0 on `dv02obs001v01`
2. The update watcher lists no advisory and no newer release for vmauth or the VictoriaMetrics cluster

**Undo:** None needed.

## Verification

The [Goal](#goal), each point checked by the step that names it: the versions (steps 3, 4 and 5),
the data before and after (steps 3 and 4), logs through vmauth (step 4), no errors (steps 3 and 4),
and the watcher clear (step 5).

## Undo

Steps are backed out in reverse order.

### Undo Step 4

Run the log-store play with `-e victorialogs_vmauth_version=v1.156.0`. vmauth holds no state.

### Undo Step 3

Stop vmstorage, move `/srv/victoriametrics/storage` aside and copy
`/srv/victoriametrics/storage-v1.156.0` back in its place, then run the metrics-store and alerting
plays with `-e metrics_store_version=v1.156.0 -e alerting_vmalert_version=v1.156.0`. **This forgets
every sample written under v1.158.0**; with the image alone, v1.156.0 would keep them but could not
find them.

### Undo Step 2

`rm -rf /srv/victoriametrics/storage-v1.156.0` on `dv02obs001v01`. Only once the change is complete or abandoned.

### Undo Step 1

Restore the inventory's artifact entries to v1.156.0. The v1.158.0 tarballs can stay.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the v1.158.0 tarballs on the artifact servers
- [x] Step 2: the store copied, the copy identical
- [x] Step 3: the metrics store and vmalert on v1.158.0, data from before found
- [x] Step 4: vmauth on v1.158.0, its checks passing, new data written and found
- [x] Step 5: `make discover` run, and the Software Catalog updated from its report
- [x] The update watcher clear of vmauth and VictoriaMetrics cluster advisories
- [x] The copy `/srv/victoriametrics/storage-v1.156.0` deleted

## Outcome

**vmstorage, vminsert, vmselect, vmauth and every tenant's vmalert run v1.158.0 on `dv02obs001v01`.
The samples stored before the change read back identically, a new one is written and found, vmauth
routes a valid token and refuses a wrong one, and the update watcher reports no advisory for vmauth
or the cluster.** The store upgraded in place.

| When (2026-12-21, UTC) | Steps | What happened |
|---|---|---|
| 12:43–12:44 | 1 | The five v1.158.0 tarballs on both artifact servers (`dv00bld001p01`, `dv02bld001v01`), the same SHA-256 on each; the v1.156.0 tarballs kept. The core router answered before and after |
| 12:44 | 2 | Before: an export of every stored sample, 6 series (the check samples of CHG-0070 and CHG-0071, 9 rows), fingerprinted. vmstorage stopped, `/srv/victoriametrics/storage` (312 KB) copied to `/srv/victoriametrics/storage-v1.156.0`; `diff -r` identical; restarted. Stopped for about eight seconds |
| 12:45–12:46 | 3 | `--tags metrics-store`: `failed=0`, vmstorage, vminsert and vmselect recreated on `v1.158.0-cluster`. `--tags alerting`: `failed=0`, `vmalert -version` reports `v1.158.0`, `vmalert@tdemo` active. No error or panic in any of their logs. The export after: the same 6 series and the same fingerprint |
| 12:47 | 4 | `--tags log-store`: `failed=0`, vmauth recreated on `v1.158.0`, its health and no-token (401) checks passing, no error in its log. A `chg0126_check` sample written through vminsert (204) into the substrate partition and read back through vmselect. Through vmauth: the operator's read token answered 200, a wrong token 401 |
| 12:48–12:50 | 5 | `make discover` run. The update watcher run at once: vmauth and the cluster on v1.158.0, gone from the advisories |

**Not checked:** a tenant's own token through vmauth, and logs arriving from the log bridge. No
tenant wrote logs or metrics in the window (the newest log entry was from the day before), and the
tenants' tokens are not held on the substrate. vmauth's config and routing were unchanged, and the
operator's token proves the routing path.

**v1.159.0 was released at 08:56 UTC the same day**, before the change ran but after the watcher's
daily scan. It carries no update notes and no advisory, only a Go 1.27.5 toolchain bump, so this
change stayed on v1.158.0; the watcher now shows v1.159.0 as the next release, for the next cycle.

**The copy `/srv/victoriametrics/storage-v1.156.0` was deleted at 12:53 UTC the same day**, at the owner's word, closing the change. From here the way back for the store is forward; vmauth and vmalert can still go back by the image.

### Departures from the plan

- **Run from the branches, before they merged** ([deevnet.mgmt #174](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/174),
  [inventory #188](https://github.com/deevnet/ansible-inventory-deevnet/pull/188)).
- **Step 2 was run through Ansible as root**, with a fingerprint of the stored samples taken first so
  step 3 could compare them.
- **`make discover` could not reach `dv02hyp003p01`, `dv02hyp004p01` or `dv02rpi001p01`**, none of
  them part of this change; `dv02obs001v01` was read.

## Follow-ups

- [ ] The take-home backend image (`deevnet-image-factory`, `PI_BACKEND_VMUTILS_VERSION` and the cluster pin) still carries v1.156.0: raise it at its next build
