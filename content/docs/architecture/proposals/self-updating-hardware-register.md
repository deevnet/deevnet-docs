---
title: "Self-Updating Hardware Register"
---

# Proposal: A Self-Updating Hardware Register

| | |
|---|---|
| **Status** | Accepted (2026-12-06). Planned as [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/), whose [plan](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/plan/) holds the versions. In planning, the Omada devices' hardware versions moved from v2 to Later |
| **Date** | 2026-12-06 |
| **Where** | `make discover` in `ansible-collection-deevnet.mgmt`, run from the Builder; the register's data in `deevnet-docs` |
| **Would extend** | [Hardware Register](/docs/platforms/hardware/register/), [Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/), [Discovery](/docs/policies/lifecycle-management/discovery/), [Substrate Job Runner](/docs/architecture/proposals/substrate-job-runner/) (proposal) |

The Hardware Register tracks how worn each **wearable** is, not only how old: the parts that wear
out with use, on their own clock, faster than the machine around them. Each wearable becomes due at
its age limit or on its own sign of wear, whichever comes first. `make discover` reads those signs
from the hosts it reaches. When something that matters changes, it opens a pull request against the
register's data. The owner records by hand what discovery cannot read. Its customer is the owner,
deciding what to replace and when.

## Why

**The register says how old a part is, but age is a poor measure of wear.** Two drives made the
same year can be at 2% and 90% of their rated endurance. A UPS battery installed last year can fail
its self-test. The signs that say how worn a part is are its power-on hours, its endurance used, its
failing sectors, and its battery's self-test. Today they reach the register only as text in a row's
notes, copied from a one-off read. They are out of date the next day, and a drive moved between
machines is noticed only if someone remembers to edit its row.

**Discovery already reads every substrate host.** `make discover` compares what each host runs
with the Software Catalog, read-only. Reading the hardware beside the software is the same work
against the same hosts.

## Wearables in scope

**Four kinds of part are tracked as wearables.** Each is due at its class's age limit, or earlier on
its own sign of wear.

| Wearable | What is recorded | Due early when | How v2 gets it |
|---|---|---|---|
| **SSD** | Power-on hours, share of rated endurance used | Its endurance used reaches a set share (80% to start) | Discovery, from SMART |
| **Hard drive** | Power-on hours, reallocated and pending sectors, start/stop count | Any sector is reallocated or pending: the early sign of a failing disk | Discovery, from SMART |
| **UPS battery** | Date installed, date and result of its last self-test | A self-test fails, or none has been run within a set interval | Recorded by hand |
| **microSD card, production Pis only** | Date installed | Age alone: a card reports nothing | Recorded by hand |

- **Hours are shown for context but make nothing due.** They measure time switched on, not damage.
- **A part whose counters cannot be trusted is flagged** (an SSD that reports 0 hours after use, for
  example), and is due by age alone.
- **Production Pis are those running a tenant's real service**, such as a tenant's backend Pi. The
  [Pi Lab](/docs/runbook/tenant/pi-lab/)'s Pis stay in the register as units, but their cards are not
  tracked: lab cards are reflashed and replaced as a matter of course.

## What it is

- **Discovery reads hardware as well as software.** On each Linux host (the hypervisors, the Builder
  and the Pis) and the core router, it reads every drive's model and SMART counters with `smartctl`,
  and the board's model and revision with `dmidecode`. From the Omada controller it reads the
  switch's and access point's hardware versions. Serial numbers are read only to match a drive to
  its row, and are never written anywhere.
- **It opens a pull request when something that matters changes.** The triggers are:
  - a drive that is new, missing, or moved to another host;
  - a wearable that crosses into due soon or overdue.

  Hours and counters are refreshed in that pull request, and at least once a month. The owner
  merges it.
- **It uses the operator's own GitHub login.** It runs by hand, as part of `make discover` on the
  Builder, so no new credential is needed.
- **What discovery cannot read is recorded by hand**: a battery's install and self-test dates, a
  card's install date. It is checked by the same rules.
- **The register shows each wearable's signs as fields**, beside its dates, each with the day it was
  read or recorded.
- **Hardware Service Life makes a wearable due on its sign of wear** as well as its age, as the
  table above says.

## What it is not

- **Not a monitor.** It runs when `make discover` runs, and it alerts nobody. Alerts are v3.
- **Not the source of manufacture or in-service dates.** Hardware does not report them. They stay
  hand-entered, from labels, receipts or decoded serial numbers.
- **Not a store of serial numbers.** The repository is public.
- **Not scheduled.** Running it on a timer waits for the Substrate Job Runner, whose job it would
  become.
- **Not for the edge router, or the lab Pis' cards.** The edge router has little to read beyond its
  firmware, and lab cards are expected to be replaced.

## The MVP

**v2 is the register knowing how worn each wearable is.** On the first run of `make discover`, it:

- finds every drive on the hypervisors, the Builder, the Pis and the core router;
- matches each drive to its row, or proposes a new row;
- fills in each drive's hours and SMART counters.

The owner records the two home UPS batteries' last self-tests by hand, and reads one pull request.
It shows, for example, that `dv02hyp001p01`'s OS disk is at 36,000 hours and 10% of its endurance,
and whether any hard drive has a reallocated sector. From then on, a moved or replaced drive shows
up in the next run without anyone remembering to edit the register.

## Versions

- **v1 (built 2026-12-06):** the Hardware Register and the Hardware Service Life policy. Hand-entered
  rows, two dates, due by age, with parts nested beneath their units.
- **v2, the MVP:** wearables due on their own wear. `make discover` reads the drives' SMART counters
  and opens a pull request when something changes. Battery self-tests and production Pis' cards are
  recorded by hand.
- **v3:** alerts. A banner or ntfy message when a unit or wearable enters its due window or goes
  overdue, read from the register.
- **Later:** UPS telemetry through Network UPS Tools (NUT), reading each battery's charge, runtime and
  self-test results automatically instead of by hand, along with power events. Then home's
  register on a private site, if home's hardware is not to be public.

## Open questions

- **What share of rated endurance makes an SSD due?** 80% is a starting point. The owner decides,
  in the policy.
- **How often must a UPS battery be self-tested?** Every six months is a common practice. The owner
  decides, in the policy.
- **What age limits does a microSD card get?** It needs a class in Hardware Service Life, with a
  design life and a service life.
- **How is a drive matched to its row without publishing its serial number?** One option is a
  one-way hash of the serial number stored in the row, which is public but cannot be read back.
  Another is matching by host, slot and model. To be decided before v2 is built.
- **How does discovery read the core router?** `smartctl` runs there, but the router uses a different
  login from the other hosts. Its API key or a separate SSH user would serve; the change that builds
  v2 decides.
- **Do the Omada devices give anything worth recording?** Their hardware version narrows down when
  they were made, but they report no hours or wear. To be checked against the controller's API.
- **Where do discovered fields live in the data?** In the same rows as the hand-entered fields, or in
  a generated file the register merges in. A pull request that touches only machine fields is
  easier to review. To be decided in v2's plan.
