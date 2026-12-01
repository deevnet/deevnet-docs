---
title: "CHG-0106: Tenant Downloads Restaged on the Builder, and Guarded"
weight: -106
---

# CHG-0106: Tenant Downloads Restaged on the Builder, and Guarded

| | |
|---|---|
| **Date** | 2026-12-01 |
| **Change type** | Configuration |
| **Classification** | Routine |
| **Status** | **In progress.** 2026-12-01: the Builder's tree restaged and identical to the served one, the guard proven and run, the served tree unchanged. Closes when the role change ([deevnet.mgmt#153](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/153)) merges |
| **Window** | Under an hour, operator at the Builder. Nothing is unavailable: the served tree is only read until step 4, which changes nothing in it |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the Builder: `/srv/deevnet-http/tenant/`, the tree the downloads are pushed from); `dv02obs001v01` (the tenant downloads, `/srv/tenant-downloads/content`) |
| **Automation** | `deevnet.mgmt`: role `tenant_downloads`, `playbooks/site.yml --tags tenant-downloads --limit dv02obs001v01`. Inventory `ansible-inventory-deevnet/mobile` |
| **Risk** | Low, as planned; in the event step 1 hung the core router (see [Outcome](#outcome)). Step 1 only adds files to the Builder; the served tree is read, never written, until step 4. The one thing most likely to go wrong: the guard is wrong, and step 4 refuses a push that is correct, which stops the play before anything is pushed |
| **Related changes** | [CHG-0025](/docs/changes/2026/0025-tenant-downloads/) (the downloads), [CHG-0092](/docs/changes/2026/0092-builder-repave-f44/) (the Builder repaved), [CHG-0105](/docs/changes/2026/0105-log-store-upgrade/) (the same kind of gap: `binaries/` missing on the artifact servers) |
| **Related incidents** | [INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/#recurrences): step 1 hung the core router, recorded there as a recurrence |

---

## Summary

**The Builder's copy of the tenant downloads has fallen behind what tenants are served, and the push
that serves them deletes whatever the copy lacks.** The `tenant_downloads` role mirrors
`/srv/deevnet-http/tenant/` to the observability store with `delete: true`. On 2026-12-01 the
Builder held three of the eight top-level folders the site serves (`providers/`, `terraform/`,
`tools/`, 18 files, each identical to the served one). It lacked `provider/` (the `deevnet/deevnet`
provider, 0.4.1 to 0.13.0), `scripts/`, `pi/`, `vm/` and `iso/`: 90 files, about 7.8 GB. The next run
of the role, alone or in a full `site.yml`, would have deleted them from the site, the provider every
tenant installs among them, and reported success.

**Most likely they went with the Builder's repave** ([CHG-0092](/docs/changes/2026/0092-builder-repave-f44/))
and nothing has staged them since; that is not proven.

## Goal

1. The Builder's tree holds every file the site serves, each identical to the served one
2. The role refuses to push when a top-level folder the site serves is missing from the Builder's
   tree, unless the inventory names it as retired on purpose
3. A run of the role changes nothing in the served tree

## Scope

**In scope:** the Builder's `/srv/deevnet-http/tenant/`; the `tenant_downloads` role's push.

**Out of scope:** why each folder went missing, and the builds that stage them (the provider's
`make stage`, the image factory's publish targets), which are unchanged. A file removed within a
folder is still removed from the site, as the role intends.

## Risk and impact

| Risk | Where | Mitigation |
|---|---|---|
| A served file is copied back wrong | The Builder | Every file's SHA-256 compared on both sides (step 2) |
| The guard refuses a correct push | The role | It fails before the push, changing nothing; `tenant_downloads_retired` names a folder retired on purpose |
| Step 4 changes the served tree | `dv02obs001v01` | A check-mode run with `--diff` first; the push itself only after it shows no change |

## Prerequisites

- [x] Free space on the Builder's `/srv` for about 8 GB: 759 GB free
- [x] `sudo` on the Builder and SSH with `sudo` to `dv02obs001v01`

## Procedure

### Step 1: The served tree copied to the Builder

Not disruptive: the served tree is read.

**Run:**

```bash
ssh dv02obs001v01 'sudo tar -C /srv/tenant-downloads/content -cf - provider scripts pi vm iso' \
  | sudo tar -C /srv/deevnet-http/tenant -xpf - --no-same-owner
```

**Verify:** the five folders are under `/srv/deevnet-http/tenant/`.

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: The two trees compared

**Run:** the SHA-256 of every file under each tree, sorted by path, on both sides; `diff` the two lists.

**Verify:** no difference, 108 files on each side.

**Undo:** None needed.

### Step 3: The guard in the role

**Run:** the role gains a check before the push. It lists the top-level entries of the served tree and
of the Builder's, and fails, naming each, when the served tree has one the Builder's lacks and
`tenant_downloads_retired` does not name it. Released in `deevnet.mgmt`.

**Verify:**

1. Against a copy of the Builder's tree missing `scripts/` (`-e tenant_downloads_source=<copy>`), a
   `--check` run fails at the guard, naming `scripts`, before the push
2. The same with `-e '{"tenant_downloads_retired": ["scripts"]}'` passes the guard

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: The role run, changing nothing

**Run:**

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags tenant-downloads --check --diff
ansible-playbook playbooks/site.yml --limit dv02obs001v01 --tags tenant-downloads
```

**Verify:**

1. The check-mode run passes the guard and its push lists no file deleted
2. After the real run, the served tree's SHA-256 list is the same as before step 1
3. `https://downloads.mobile.deevnet.net/` lists all eight folders

**Undo:** None needed: nothing was deleted, and a file the push rewrote was identical.

## Verification

- Goal 1: step 2
- Goal 2: step 3
- Goal 3: step 4

## Undo

### Undo Step 3

Revert the role commit; the push runs as before, without the guard.

### Undo Step 1

`sudo rm -rf` the five folders under `/srv/deevnet-http/tenant/`. **Only before the role has been
run without the guard**, which would then delete them from the site.

## To close

**This change closes when every item below is done.**

- [x] Step 1: the served tree copied to the Builder
- [x] Step 2: the two trees identical
- [x] Step 3: the guard written, and proven both ways
- [ ] Step 3: the guard merged ([deevnet.mgmt#153](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/153))
- [x] Step 4: the role run, the served tree unchanged

## Outcome

**The Builder's tree holds every file the site serves, the push refuses to drop a top-level
folder, and a run of the role left the served tree as it was.** On 2026-12-01 the Builder's
`/srv/deevnet-http/tenant/` and the served `/srv/tenant-downloads/content` hold the same 108 files,
each with the same SHA-256. The role's real run changed one thing, the content directory's own
modification time; the served tree's SHA-256 list after it matched the one taken before step 1.

### Departures from the plan

**Step 1, run unthrottled as written, hung the core router.** The `tar` over SSH started about
14:03 UTC and pushed the tree through the core router at full rate, from Platform to Management.
About 650 MB in, the transfer stopped and the router stopped forwarding. It was back, at the owner's
hand, before 14:27. The same Realtek NIC is at the centre of
[INC-0004](/docs/incidents/2026/0004-core-router-lost/) and
[INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/), whose driver fix is still open,
and the Backup and Restore runbook already warned against bulk transfers across the router. The
procedure should have throttled from the start. The half-copied Pi image was deleted, the
two folders that had arrived whole (`provider/`, `scripts/`, 78 files) were checked against the
served tree, and the rest was copied again with rsync, `--bwlimit=10m --partial`, one folder at a
time, the router checked after each:

| Folder | Bytes | Time (UTC) | Rate |
|---|---|---|---|
| `pi/` | 1,056,537,264 | 14:27:47–14:29:28 | 10.4 MB/s |
| `iso/` | 1,207,306,351 | 14:29:32–14:31:27 | 10.5 MB/s |
| `vm/` | 5,532,028,438 | 14:31:31–14:40:20 | 10.5 MB/s |

The router answered after each, and through step 4. **The role's push now carries the same limit**
(`tenant_downloads_bwlimit`, default `10m`), added to step 3.

**Step 4's first check-mode run would have re-sent the 18 files already on the Builder**, whose
content matched but whose modification times did not. An rsync with `--checksum` set the Builder's
times from the served files, moving no file data, and the second check-mode run showed only the top
directory's time.

## Follow-ups

- Find what removed the five folders from the Builder, with CHG-0105's missing `binaries/`.
- Any other bulk transfer across the core router is throttled to 10 MB/s until the router is replaced
  ([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/#recurrences), preventive
  action 6).
