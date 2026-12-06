---
title: "Self-Updating Hardware Register"
---

# Proposal: A Self-Updating Hardware Register

| | |
|---|---|
| **Status** | Proposal, not decided and not built |
| **Date** | 2026-12-06 |
| **Where** | `make discover` in `ansible-collection-deevnet.mgmt`, run from the Builder; the register's data in `deevnet-docs` |
| **Would extend** | [Hardware Register](/docs/platforms/hardware/register/), [Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/), [Discovery](/docs/policies/lifecycle-management/discovery/), [Substrate Job Runner](/docs/architecture/proposals/substrate-job-runner/) (proposal) |

`make discover` reads each host's drives and board as well as its software. When something that
matters has changed, it opens a pull request against the Hardware Register's data with each drive's
power-on hours and wear. An SSD becomes due on its own wear as well as on its age. Its customer is the
owner, deciding what to replace and when.

## Why

**The register is typed by hand, and the most telling facts about a drive change every day.** A
drive's power-on hours and wear say how worn it is better than its age does, especially for a
refurbished part. Today they reach the register only as text in a row's notes, copied from a
one-off read of each host. They are out of date the next day, and a drive moved between machines
is noticed only if someone remembers to edit its row.

**Discovery already reads every substrate host.** `make discover` compares what each host runs
with the Software Catalog, read-only. Reading the hardware beside the software is the same work
against the same hosts.

**Age alone treats every SSD alike.** Two drives made the same year can be at 2% and 90% of their
rated wear. The drive's own wear figure is the measure its maker gives.

## What it is

- **Discovery reads hardware as well as software.** On each Linux host (the hypervisors, the Builder
  and the Pis) and the core router, it reads every drive's model, power-on hours and wear with
  `smartctl`, and the board's model and revision with `dmidecode`. From the Omada controller it
  reads the switch's and access point's hardware versions. Serial numbers are read only to match a
  drive to its row, and are never written anywhere.
- **It opens a pull request when something that matters changes.** The triggers are:
  - a drive that is new, missing, or moved to another host;
  - a unit that crosses into due soon or overdue on its wear.

  Hours and wear are refreshed in that pull request, and at least once a month. The owner merges
  it.
- **It uses the operator's own GitHub login.** It runs by hand, as part of `make discover` on the
  Builder, so no new credential is needed.
- **The register shows hours and wear as fields**, beside a drive's dates, each with the day it
  was read.
- **Hardware Service Life makes an SSD due on wear.** An SSD is due at its age limit or at a set
  share of its rated wear, whichever comes first. Hours are shown for context but make nothing due,
  because they measure time switched on, not damage. Hard drives stay due by age.
- **A drive whose counters cannot be trusted is flagged** (such as an SSD that reports 0 hours
  after use), and stays due by age alone.

## What it is not

- **Not a monitor.** It runs when `make discover` runs, and it alerts nobody. Alerts are v3.
- **Not the source of manufacture or in-service dates.** Hardware does not report them. They stay
  hand-entered, from labels, receipts or decoded serial numbers.
- **Not a store of serial numbers.** The repository is public.
- **Not scheduled.** Running it on a timer waits for the Substrate Job Runner, whose job it would
  become.
- **Not for the edge router.** It has little to read beyond its firmware.

## The MVP

**v2 is `make discover` keeping the register's hours and wear current, and opening a pull request
when something changes.** On its first run it finds every drive on the hypervisors, the Builder,
the Pis and the core router, matches each to its row or proposes a new one, and fills in hours and
wear. The owner reads one pull request and sees, for example, that `dv02hyp001p01`'s OS disk is at
36,000 hours and 10% wear, and that a drive in pve3 is at 11%. From then on a moved or replaced drive
shows up in the next run without anyone remembering to edit the register.

## Versions

- **v1 (built 2026-12-06):** the Hardware Register and the Hardware Service Life policy. Hand-entered
  rows, two dates, due by age, with parts nested beneath their units.
- **v2, the MVP:** `make discover` reads drives and boards, and opens a pull request with hours and
  wear when something changes. SSDs become due on wear.
- **v3:** alerts. A banner or ntfy message when a unit enters its due window or goes overdue, read
  from the register.
- **Later:** UPS telemetry through Network UPS Tools (NUT), including load, battery health,
  self-test results and power events, with battery-test reminders feeding the UPS rows. Then home's
  register on a private site, if home's hardware is not to be public.

## Open questions

- **What share of rated wear makes an SSD due?** 80% is a starting point. The owner decides, in the
  policy.
- **How is a drive matched to its row without publishing its serial number?** One option is a
  one-way hash of the serial number stored in the row, which is public but cannot be read back.
  Another is matching by host, slot and model. To be decided before v2 is built.
- **How does discovery read the core router?** smartctl runs there, but the router uses a different
  login from the other hosts. Its API key or a separate SSH user would serve; the change that builds
  v2 decides.
- **Do the Omada devices give anything worth recording?** Their hardware version narrows down when
  they were made, but they report no hours or wear. To be checked against the controller's API.
- **Where do hours and wear live in the data?** In the same rows as the hand-entered fields, or in
  a generated file the register merges in. A pull request that touches only machine fields is
  easier to review. To be decided in v2's plan.
