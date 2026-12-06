---
title: "Hardware Lifecycle: Project Plan"
linkTitle: "Project Plan"
weight: 5
tasks_completed: 18
tasks_in_progress: 0
tasks_planned: 2
---

# Hardware Lifecycle: Project Plan

Knowing how old and how worn every piece of physical hardware is, so it is replaced on a plan
rather than on failure. This builds the hardware side of Lifecycle Management's
[Discover](/docs/policies/lifecycle-management/) stage, as
[Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/) builds the software
side. Its versions come from the accepted proposal
[A Self-Updating Hardware Register](/docs/architecture/proposals/self-updating-hardware-register/).

**Roadmap item:** [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

**A part's age is recorded, but not how worn it is.** The
[Hardware Register](/docs/platforms/hardware/register/) holds every physical unit and the parts
inside it, with when each was made and went into service, and
[Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/) makes each due
by age. The parts that wear with use say more than their age does: an SSD's endurance used, a hard
drive's failing sectors, a UPS battery's self-test. Today those reach the register only as notes
copied by hand from a one-off scan.

**In Scope**
- Every physical unit at each site the factory runs, and the parts inside them
- **Wearables:** SSDs, hard drives, UPS batteries, and the microSD cards of production Pis (those
  running a tenant's real service)
- Reading what the hardware reports, read-only, through discovery on the Builder

**Out of Scope**
- The [Pi Lab](/docs/runbook/tenant/pi-lab/)'s cards. Lab cards are reflashed and replaced as a matter
  of course. The lab Pis themselves stay in the register as units.
- Serial numbers, anywhere in this repository. It is public.
- The edge router, which has little to read beyond its firmware.
- Buying hardware. Replacements go through their own changes, as the policy requires.

---

## Versions

### v1, every unit and its due date (done 2026-12-06)

A public register of every physical unit, with two dates each, and a policy that says when each is
due.

**Done when:**

- ✅ Every physical unit at mobile and home has a row in the Hardware Register, with its
  manufacture and in-service dates where known, approximate where estimated, and no serial
  numbers {{< added "2026-12-06" >}}
- ✅ Hardware Service Life sets a design life and a service life for each class, and makes a unit
  due at the earlier of the two {{< added "2026-12-06" >}}
- ✅ Parts with their own clock (UPS batteries, drives) have their own rows beneath the unit they
  sit in, and keep their dates when they move {{< added "2026-12-06" >}}
- ✅ The register shows each unit's status first, opens its parts from a toggle, and says on a
  closed row when a part inside is overdue or due soon {{< added "2026-12-06" >}}
- ✅ The policy says what being due requires: a planned replacement, preferably at a rebuild already
  planned with the old part kept as a spare, or running on with a spare when no rebuild is coming
  {{< added "2026-12-06" >}}

### v2, wearables due on their own wear (current)

Each drive, UPS battery and production Pi's card is tracked by how worn it is, not only how old.

**Done when:**

- ✅ `make discover` reads every drive's SMART counters on the hypervisors, the Builder and the Pis,
  and the board's model and revision on those, and writes no serial number anywhere. Checked by a run, and a search of its report and the register for serial numbers
  {{< added "2026-12-06" >}}
- ✅ A discovery run opens a pull request against the register's data when a drive is new, missing
  or moved, or crosses into due soon or overdue. A second run with nothing changed opens none
  {{< added "2026-12-06" >}}
- ✅ The register shows each drive's hours and signs of wear, with the day they were read, and flags
  a drive whose counters cannot be trusted {{< added "2026-12-06" >}}
- ✅ Hardware Service Life makes an SSD due at a set share of its rated endurance, a hard drive on
  any reallocated or pending sector, and a UPS battery on a failed self-test or one not run within a
  set interval; a microSD class exists {{< added "2026-12-06" >}}
- ⏳ Both home UPS batteries' last self-test, and the cards of the production Pis, are recorded by
  hand {{< added "2026-12-06" >}}

*Changed 2026-12-06, by the owner:* the first point no longer reads the core router's drive
counters. Its only storage is a 32 GB eMMC soldered to the board, which reports no SMART counters,
so it is listed as a part due by age; reading eMMC wear goes to Later.

*Changed 2026-12-06, by the owner, during the build:* the first point no longer reads the core
router's board either. Its API reports no board model or revision, automation has no SSH login
there, and the board is likely to be replaced for its crashes. Its board and eMMC go to Later
together.

**Not in v2:** alerts (v3); reading UPS batteries automatically through NUT (Later); running
discovery on a timer, which waits for the
[Substrate Job Runner](/docs/architecture/proposals/substrate-job-runner/) (Later); the Omada switch's
and access point's hardware versions, which report no wear (Later); home's register on a private
site (Later).

### v3, alerts (next)

The operator is told when a unit or wearable enters its due window or goes overdue, without
looking: a banner at login on the Builder, or an ntfy message, read from the register. Its
definition of done is written when it becomes current.

### Later

- UPS telemetry through Network UPS Tools (NUT): each battery's charge, runtime and self-test
  results read automatically, and power events recorded
- Running hardware discovery on a timer, as a job of the Substrate Job Runner
- The Omada switch's and access point's hardware versions, to narrow down when they were made
- Home's register on a private site, if home's hardware is not to be public
- The core router's board revision and eMMC wear, through a read-only route that does not exist
  yet, or on whatever replaces it

---

## v2: Decide

The proposal's open questions, settled before the build.

- ✅ Set the share of rated endurance that makes an SSD due (80% to start), the interval a UPS
  battery must be self-tested within (six months to start), and a microSD class's two lives, in
  Hardware Service Life {{< added "2026-12-06" >}}

  Done 2026-12-06: 90% of rated endurance, a self-test within 12 months, and a microSD class of
  5 years from manufacture and 3 in service, in
  [Signs of wear](/docs/policies/lifecycle-management/hardware-service-life/#signs-of-wear).
- ✅ Decide how discovery matches a drive to its row without publishing its serial number: a
  one-way hash of the serial number in the row, or host, slot and model. An ADR if it is the hash,
  since it is a rule every later tool must follow {{< added "2026-12-06" >}}

  Done 2026-12-06: a keyed hash of the drive's model and serial number, one key for every site,
  kept in the factory's vault
  ([ADR-0056](/docs/architecture/decisions/substrate/0056-hardware-discovery-drive-ids/)).
- ✅ Decide where discovered fields live: in the same rows as the hand-entered ones, or in a
  generated file the register merges in {{< added "2026-12-06" >}}

  Done 2026-12-06: `data/hardware_observed.yaml`, written only by discovery and keyed by drive ID;
  a hand-written row names its drive with `drive:`
  ([ADR-0056](/docs/architecture/decisions/substrate/0056-hardware-discovery-drive-ids/)).
- ✅ Decide how discovery reaches the core router's drive: its API key, or a separate SSH user
  {{< added "2026-12-06" >}}

  Done 2026-12-06: it has none worth reaching. Its only storage is a soldered eMMC with no SMART
  counters, due by age. Reading the board's model and revision still needs a route to the router,
  which the build decides.

## v2: Build

- ✅ Add a hardware collector to `make discover` in `deevnet.mgmt`: `smartctl` and `dmidecode` on the
  hypervisors, the Builder and the Pis. Install
  `smartctl` on the Builder, which lacks it {{< added "2026-12-06" >}}
- ✅ Discovery compares what it read with the register's data, writes the discovered fields, and
  opens a pull request with the operator's `gh` login only when a trigger is met
  {{< added "2026-12-06" >}}
- ✅ The `hardware-register` shortcode shows hours and signs of wear with the day read, flags
  untrustworthy counters, and applies the new due rules {{< added "2026-12-06" >}}
- ✅ A change record deploys the collector to the Builder and records its first run
  ([CHG-0114](/docs/changes/2026/0114-hardware-discovery/))
  {{< added "2026-12-06" >}}

## v2: Record by hand

- ⏳ Run a self-test on both home UPS units and record each battery's date and result
  {{< added "2026-12-06" >}}
- ✅ Add the production Pis (tenant backends) and their cards to the register, with install dates
  {{< added "2026-12-06" >}}

  Done 2026-12-06: the one production Pi, EdS's `eds-backend` (`dv02rpi003p01`, moved from the
  Pi bank to home), and its card, read with the factory's maintenance key
  ([ADR-0057](/docs/architecture/decisions/tenant-model/0057-factory-maintains-first-party-tenants/)).
