---
title: "Substrate Job Runner"
---

# Proposal: A Substrate Job Runner

| | |
|---|---|
| **Status** | Proposal, not decided and not built |
| **Date** | 2026-12-02 |
| **Where** | A `scheduled_job` role in `ansible-collection-deevnet.builder`, running on the Builder; alerts through ntfy on the observability store |
| **Would extend** | [Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/), [Reconciliation](/docs/roadmap/infrastructure/substrate/reconciliation/), [ADR-0046](/docs/architecture/decisions/substrate/0046-vm-hardware-profile/), [ADR-0052](/docs/architecture/decisions/substrate/0052-ansible-configures-the-substrate/), [CHG-0089](/docs/changes/2026/0089-patch-tools-for-claude/), [CHG-0071](/docs/changes/2026/0071-tenant-alerting/) |

The substrate's checks (discovery, drift, patches, health) each grew their own way of running. This
proposal gives them one: a **Substrate Job Runner**, which is a standard way to run a job on a timer
on the Builder, record what it found, and push an alert through ntfy when the job fails, stops
running or finds something new. Its customer is the operator, who today learns about trouble only by
logging in or by asking. v1 runs checks only, but every job declares what kind of job it is, so safe
fixes and then deploys can follow without starting again.

## Why

**Drift and failures go unseen until someone looks.**

- **Discovery runs only by hand.** `make discover` finds catalog, pin and network drift, but it
  needs the vault, so it runs only when someone remembers. The patch-management plan asks for it
  after every upgrade change record. Nothing runs it between those.
- **A failed job stays silent.** No unit has an `OnFailure=` hook. A failure shows only on the
  Builder's login banner, and only after the health watcher notices it.
- **A job that stops running is never noticed.** If the update watcher's timer is disabled, or the
  health watcher itself breaks, nothing reports it.
- **Each watcher is built differently.** The update watcher, the health watcher, the VM hardware
  report and the backup each have their own unit, state file and banner logic. A new check means
  building all of that again.
- **GitHub Actions can't help.** Its hosted runners only run `make check`. They cannot reach the
  site and run nothing on a schedule.

## What it is

**One Ansible role that turns a script into a watched, scheduled job.**

- **A job is a script plus a few declared values.** Its name, schedule, the user it runs as, its
  class and how long it may go without a run. The role installs a systemd service and timer for it,
  running as a dedicated low-privilege user.
- **Every job writes the same result file.** `/var/lib/deevnet-jobs/<job>/last.json` holds the
  status, `checked_at`, the duration and a list of findings. Reports such as `/srv/discovery/` stay
  where they are; the result file points to them.
- **A failure, a missed run or a new finding pushes to ntfy.** An `OnFailure=` unit and an overdue
  check send the alert. A finding is pushed when it is new or gone, not on every run, so a drift
  that is known and waiting does not page every night.
- **The runner reports to someone else.** It pushes a heartbeat to the observability store, and
  vmalert there raises an ntfy alert when the heartbeat stops, so a dead Builder or a dead runner is
  still heard.
- **Claude and the banner read the same results.** A `job_status` tool on the `deevnet-patch` MCP
  server and a line on the login banner both read the result files.
- **Every job declares its class: `check`, `fix` or `deploy`.** A `check` only reads and reports.
  The role refuses to install a `fix` or `deploy` job until a later version builds the guardrails
  for it.

## What it is not

**It runs jobs. It does not decide what to change, or own what the jobs check.**

- **It is not a new engine.** It adds no AWX, Rundeck, Jenkins or self-hosted CI service to run,
  upgrade and back up. It is systemd, Ansible and the alerting already in place.
- **v1 changes nothing.** Any change still goes through a change record and a person running it by
  hand.
- **It does not replace the checks.** Discovery, the watchers and their reports stay as they are.
  The runner schedules them and reports on them.
- **It does not replace GitHub Actions.** Pull-request checks stay there.
- **It is not tenant alerting.** Tenants keep their own vmalert and ntfy. The substrate gets its own
  topic.

## The MVP

**Discovery runs every night by itself, and you hear when it fails or finds new drift.**

- The `scheduled_job` role, with the result file, the `OnFailure=` and overdue alerts, and the
  heartbeat to the observability store.
- `make discover` runs nightly as a `check` job. Hosts are reached with a scoped, read-only SSH key
  that runs only allowed commands, as the update watcher already does. The network devices get
  read-only logins of their own, so no vault is needed.
- A substrate ntfy topic that gets pushes for a failed run, a missed run, a dead runner, and drift
  that is new or gone.
- `job_status` on the MCP server.

On the first day, the owner subscribes to the topic. The next morning they find that discovery ran,
or they get a push saying what drifted overnight.

## Versions

**Each version widens who the runner serves, one step at a time.**

- **v1, the MVP:** the role, nightly unattended discovery, and ntfy for failures, missed runs, a
  dead runner and new drift.
- **v1.x:** move the update watcher, health watcher, VM hardware report and backup onto the role,
  so they all get the same alerts and result file.
- **v2, safe fixes:** a short allowlist of `fix` jobs, such as reconciling after drift. Each runs
  only with an open change record that allows it, has a kill switch, and writes its run into that
  record.
- **v3, deploys:** `deploy` jobs that apply merged changes to the site, perhaps triggered by a
  self-hosted runner on the Builder, with a rollback for each.
- **Later:** a page on the Builder showing every job's last result; letting Claude start a job on
  demand as `refresh_updates` already does; certificate renewal as a job (the timer option in [ADR-0030](/docs/architecture/decisions/substrate/0030-site-certificate-hierarchy/)).

## Open questions

- **Which read-only logins do the network devices need?** `discover.yml` reads the router's API, the
  switch's CLI and the Omada Open API with vault secrets. Find out whether each offers a read-only
  role, and where those logins live on the Builder. The update watcher's Omada client may already be
  one. Found out before v1 is planned.
- **Where does the heartbeat land, and who alerts on it?** The observability store's alerting is
  built per tenant today. Is a substrate vmalert one more instance, or its own role? An ADR when v1
  is planned.
- **What counts as a new finding?** Discovery's report must be compared run to run. Is that done
  with stable IDs in its findings, or by comparing reports? Decided when v1 is designed.
- **How do v2 fixes tie to change records?** Through the API, a file, or a field in the record.
  Decided with v2.
- **How are v3 deploys triggered, and what may the runner hold?** A runner that deploys needs write
  secrets on the Builder. An ADR with v3.
