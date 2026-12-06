---
title: "CHG-0114: Hardware Discovery Deployed, and Its First Run"
weight: -114
---

# CHG-0114: Hardware Discovery Deployed, and Its First Run

| | |
|---|---|
| **Date** | 2026-12-06 |
| **Change type** | Deployment |
| **Classification** | Routine |
| **Status** | **Complete, 2026-12-06.** Discovery's first pull request, [docs#588](https://github.com/deevnet/deevnet-docs/pull/588), merged, and a second run at 20:21 UTC opened none |
| **Window** | A few minutes, operator at the Builder. No outage: one package installed, and a read-only discovery run |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (smartmontools installed; discovery runs here). Read only: `dv02hyp001p01`, `dv02hyp002p02`, `dv02hyp003p01`, `dv02hyp004p01`, the Pis |
| **Automation** | `deevnet.builder`: the `base` role ([builder#80](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/80)). `deevnet.mgmt`: `make discover`, its `Discovery \| hardware` play and `scripts/hardware-observed.py` ([mgmt#160](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/160)). Inventory: `vault_hardware_id_key` ([inventory#163](https://github.com/deevnet/ansible-inventory-deevnet/pull/163)) |
| **Risk** | Low. The only change to a system is a package on the Builder; everything else reads. Most likely to go wrong: a serial number reaching a file, which the verification searches for |
| **Related changes** | [CHG-0103](/docs/changes/2026/0103-upstream-watch/) (discovery's last addition) |
| **Related incidents** | [INC-0008](/docs/incidents/2026/0008-home-access-switch-failure/) (whose action 11 began hardware tracking) |
| **Related runbooks** | [Discovery](/docs/policies/lifecycle-management/discovery/) |

---

## Summary

**Discovery now reads the hardware beside the software, and this change puts it in service.**
[Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/) v2's collector
reads each physical host's board and every drive's SMART data, names each drive by a keyed hash
([ADR-0056](/docs/architecture/decisions/substrate/0056-hardware-discovery-drive-ids/)), and opens
a pull request against the [Hardware Register](/docs/platforms/hardware/register/)'s data when
something that matters changes. The Builder lacked `smartctl`, so its own disk could not be read.

## Goal

The Builder reads its own disk, and the first discovery run puts every reachable drive's hours and
wear into the register through its own pull request.

## Scope

**In scope:** smartmontools on `dv00bld001p01`; one `make discover` run, and the pull request it
opens.
**Out of scope:** the core router's board and eMMC (Later, in the plan); the Pis that do not
answer, which discovery reports as unreachable.

## Risk and impact

**Nothing is restarted, and the hosts read are not changed.** A dry run of the `base` role on
`dv00bld001p01` changed one task, the package install. The discovery run was rehearsed with its
pull request off on 2026-12-06, and today's files held none of the drives' or boards' serial
numbers.

## Procedure

1. Apply the `base` role to `dv00bld001p01`: smartmontools installed.
2. `make discover` in `ansible-collection-deevnet.mgmt`.
3. Check the pull request it opens: `data/hardware_observed.yaml` only, every linked drive found,
   the Builder's disk new.
4. Search every file the run wrote, and the pull request's branch, for the drives' and boards'
   serial numbers, read fresh into memory.
5. Give the Builder's disk its `drive:` ID in the register.

## Verification

| Step | Result |
|---|---|
| 1. `base` role on `dv00bld001p01`, 20:15 UTC | One task changed, the package install: smartmontools 7.5. `smartctl` reads the Builder's NVMe disk |
| 2. `make discover`, 20:15–20:16 UTC | 9 drives and 6 boards read. Not read: `dv02rpi001p01`, `dv02rpi003p01` and `dv02rpi004p01`, unreachable as in earlier runs. It opened [docs#588](https://github.com/deevnet/deevnet-docs/pull/588) |
| 3. The pull request | `data/hardware_observed.yaml`, new, and one proposed register row: the Builder's disk, whose row had no ID yet. The eight hypervisor drives matched their rows. The site builds with it |
| 4. Serial numbers | The 18 serial numbers of the drives and boards read, gathered fresh into memory, found in none of the run's four files, the pull request's two files, or its title and body |
| 5. The Builder's disk | Its existing row given `drive: d-91167cbebf` in the pull request, and the proposed duplicate removed |
| 6. A second run, 20:21–20:22 UTC, after docs#588 merged | The same 9 drives and 6 boards, the same three Pis unreachable: "nothing that matters changed; no pull request" |

What the register now reads, for the drives with trusted counters:

| Drive | Worn | Hours |
|---|---|---|
| `dv02hyp001p01` OS disk, Samsung PM871b | 10% | 36,415 |
| `dv02hyp002p02` OS disk, SK hynix SC311 | 1% | 48,816 |
| `dv02hyp003p01` OS disk, KIOXIA XG6 | 11% | 15,456 |
| `dv02hyp001p01` data disk, Crucial BX500 | 1% | 9,094 |
| `dv02hyp002p02` data disk, Crucial BX500 | 0% | 8,034 |
| `dv00bld001p01` disk, WD_BLACK SN770M | 0% | 2,994 |
| `dv02hyp004p01` OS disk, SK hynix | 0% | 94 |

The two Inland data disks on `dv02hyp003p01` and `dv02hyp004p01` report no hours, so the register
shows their counters as untrusted, and they stay due by age alone. No drive is due on its wear.

## Undo

Remove smartmontools from the Builder (`dnf remove smartmontools`) and close discovery's pull
request. The rest only reads.

## To close

**This change closes when every item below is done.**

- [x] Step 1: smartmontools on `dv00bld001p01`
- [x] Step 2: `make discover` run, and its pull request opened
- [x] Step 4: no serial number in any file the run wrote, or in the pull request
- [x] Discovery's pull request merged, and the Builder's disk linked to its row
- [x] A second `make discover`, after the merge, opens no pull request

## Outcome

**Hardware discovery is in service.** Each `make discover` now reads every reachable drive's hours
and wear and each physical host's board, and the [Hardware Register](/docs/platforms/hardware/register/)
shows them beside each drive's dates. It opens a pull request only when something that matters
changes: it opened one on its first run, and none on the second. No serial number reached any
file. No drive is due on its wear; the most worn is `dv02hyp003p01`'s OS disk, at 11%.

## Follow-ups

- **Discovery rebuilds its branch from main on every run.** While one of its pull requests is open,
  a second run force-pushes over it, and drops any hand edit made there (as the Builder's disk link
  was). It should build on its open pull request's branch instead.
- **A first read lists every drive as new**, even those whose rows already name them, and a drive
  whose host already has an unlinked row of the same kind is proposed as a new row, as the
  Builder's disk was. Discovery could say "first read" for a linked drive, and offer the existing
  row for an unlinked one.
