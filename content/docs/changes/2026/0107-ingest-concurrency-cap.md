---
title: "CHG-0107: A Concurrency Cap on Each Tenant's Ingest User"
weight: -107
---

# CHG-0107: A Concurrency Cap on Each Tenant's Ingest User

| | |
|---|---|
| **Date** | 2026-12-01 |
| **Change type** | Configuration |
| **Classification** | Routine |
| **Status** | **Complete.** 2026-12-01: `deevnet-log-user` v0.31.0 deployed, every tenant ingest user capped at 8, a `429` seen over the cap |
| **Window** | Under half an hour, operator at the Builder. Nothing is unavailable: vmauth reloads its users without a restart. Ran 2026-12-01 17:51–17:56 UTC |
| **Site** | mobile |
| **Systems** | `dv02obs001v01` (the observability store: vmauth, `deevnet-log-user`) |
| **Automation** | `deevnet-provisioning-api` v0.31.0 ([#90](https://github.com/deevnet/deevnet-provisioning-api/pull/90)), staged with `make stage-log-writer`. `deevnet.mgmt`: role `victorialogs` ([#154](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/154)), `playbooks/site.yml --tags log-store --limit dv02obs001v01`. Inventory: `victorialogs_vmauth_ingest_max_concurrent_requests` in `mobile/group_vars/observability_store/vars.yml` ([#147](https://github.com/deevnet/ansible-inventory-deevnet/pull/147)) |
| **Risk** | Low. A tenant shipping more than eight requests at once waits, then gets `429`; no tenant has sent any ingest through vmauth in the day before the change. The most likely problem is the order: the role run with the new base file before the writer that reads it, which refuses the file and leaves `auth.yml` as it was |
| **Related changes** | [CHG-0018](/docs/changes/2026/0018-central-log-store/) (the log store, which ticked this control without building it), [CHG-0070](/docs/changes/2026/0070-tenant-metrics-store/) (metrics through the same ingest user), [CHG-0105](/docs/changes/2026/0105-log-store-upgrade/) (vmauth v1.156.0) |
| **Related incidents** | None |

---

## Summary

**ADR-0022 §6 caps each tenant's ingest user, and nothing sets the cap.**
[ADR-0022](/docs/architecture/decisions/platform-services/0022-central-logging/) puts vmauth's
`max_concurrent_requests` on every tenant ingest user, ADR-0023 §6 relies on it for metrics and
ADR-0027 for devices, and CHG-0018 ticked it done. `deevnet-log-user` has never rendered it. On
2026-12-01 every user on the store had vmauth's default of 100 concurrent requests, against a global
limit of 1000, on a store with 2 vCPUs: one tenant could take all of it.

**The writer renders the cap, and the inventory sets it to 8.** The base file Ansible writes gains
`ingest_max_concurrent_requests`; the writer puts it on each `ingest-<tenant>` user, which carries the
tenant's log and metrics writes alike. Readers, the operator and the bridge keep vmauth's default. In
vmauth v1.156.0 a request over the cap waits up to `-maxQueueDuration` (10 s) and is then answered
`429`, so a noisy tenant is slowed and the others are not.

## Goal

1. Every `ingest-<tenant>` user on the store carries `max_concurrent_requests: 8`, and no other user does
2. A tenant's ingest request over the cap is answered `429`; one within it is accepted
3. A tenant added after the change gets the cap with no further step

## Scope

**In scope:** `deevnet-log-user`'s rendering; the `victorialogs` role's base file and writer pin; the
mobile inventory's value.

**Out of scope:** the Pi and take-home backends, whose `tenant2backend` writes a base file without the
field and so renders no cap, as before; a cap on bytes or per device, which vmauth does not offer
(ADR-0027, open question 3).

## Risk and impact

| Risk | Where | Mitigation |
|---|---|---|
| The base file reaches a writer older than v0.31.0, which refuses it | `dv02obs001v01` | The role installs the pinned writer before it writes the base file; the release is staged before the role PR merges. A refusal changes nothing in `auth.yml` |
| A tenant's shipper needs more than eight requests at once | Tenants | It waits, then retries on `429`, as shippers do. The cap is one inventory value |
| The cap reaches a user it should not | vmauth | The writer's tests hold it to ingest users; step 3 reads every user's capacity |

## Prerequisites

- [x] The writer's change tested: `go test ./...`; the rendered file loaded in vmauth v1.156.0; with
  a cap of 2 against a slow backend, four concurrent requests gave two `204` and two `429`
- [x] [deevnet-provisioning-api#90](https://github.com/deevnet/deevnet-provisioning-api/pull/90) merged
- [x] SSH with `sudo` to `dv02obs001v01`

## Procedure

### Step 1: The writer released and staged

Not disruptive.

**Run:** tag `v0.31.0` on the API repository's `main`, then `make stage-log-writer`.

**Verify:** `/srv/deevnet-http/binaries/deevnet-log-user/deevnet-log-user-v0.31.0` exists, and the
role (#154) and inventory (#147) pull requests are merged.

**Undo:** None needed: a staged binary is used only once the role is pinned to it.

### Step 2: The role run

Not disruptive: the writer re-renders `auth.yml` and vmauth reloads it.

**Run:**

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store --check --diff
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags log-store
```

**Verify:** the check-mode run changes only the writer, `base.json` and the render that follows them. After the real run, `/srv/victorialogs/auth/auth.yml` has `max_concurrent_requests: 8` under each `ingest-` user.

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: The cap read back

**Run:** on the store, `curl -s http://127.0.0.1:8426/metrics | grep user_concurrent_requests_capacity`.

**Verify:** every `ingest-<tenant>` user shows 8; `read-*`, `operator-read` and `mqtt-bridge` show 100.

**Undo:** None needed.

### Step 4: A 429

**Run:** on the store, with `tdemo`'s ingest token read from its users file into a shell variable and
never printed, twelve concurrent `jsonline` writes to vmauth's loopback listener. Each sends one line
of 40 KB at once, past vmauth's 32 KB request buffer, so the request is forwarded and holds its slot,
then waits 15 s, longer than the 10 s queue, and sends a second line. Every line is marked
`CHG-0107 cap test`.

**Verify:** eight are accepted, four are answered `429`, and
`vmauth_user_concurrent_requests_limit_reached_total{username="ingest-tdemo"}` has risen. A single
write afterwards is accepted. The test lines are in `tdemo`'s partition.

**Undo:** None needed.

## Verification

- Goal 1: step 3
- Goal 2: step 4
- Goal 3: the writer's tests (`TestIngestUserCarriesTheConcurrencyCap`), and step 3 for any tenant
  added later

## Undo

### Undo Step 2

Set `victorialogs_vmauth_ingest_max_concurrent_requests: 0` and run step 2 again: no cap is rendered
and every user is back on vmauth's default. The writer can stay on v0.31.0.

## To close

**This change closes when every item below is done.**

- [x] Step 1: v0.31.0 tagged and staged; #154 and #147 merged
- [x] Step 2: the role run
- [x] Step 3: the cap on every ingest user, and only on them
- [x] Step 4: a `429` over the cap
- [x] The Software Catalog's `deevnet-log-user` row and the Log Store page's "Not built yet" updated

## Outcome

**Every tenant's ingest user carries a cap of eight concurrent requests, and a ninth is refused.**
On 2026-12-01 `deevnet-log-user` v0.31.0 (SHA-256 `e81f6791600aad41…`, the staged file) rendered
`max_concurrent_requests: 8` on `ingest-cdeever`, `ingest-eds`, `ingest-mabell` and `ingest-tdemo`.
vmauth reported a capacity of 8 for each of them and 100 for the four readers, the operator and the
bridge. The role's run changed the writer and `base.json` and nothing else.

Of twelve concurrent writes as `tdemo`, eight were accepted and four were answered `429`;
`vmauth_user_concurrent_requests_limit_reached_total{username="ingest-tdemo"}` went from 0 to 4, and
a single write afterwards was accepted. The test's lines are in `tdemo`'s partition, 16 of them, and
none in the substrate's.

### Departures from the plan

**The first try at step 4 never reached the cap.** It sent each body slowly with a short first line,
as planned. vmauth reads the first 32 KB of a body (`-requestBufferSize`) before it forwards the
request and takes a slot, and it dropped all twelve as slow clients (`408`, `400`;
`reject_slow_client` rose by 9). The procedure above is the second try, which sent 40 KB at once. That
buffer is a protection of its own: a tenant's slow uploads cannot hold its slots.
