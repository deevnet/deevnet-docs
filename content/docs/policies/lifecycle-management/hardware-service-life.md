---
title: "Hardware Service Life"
aliases:
  - /docs/policies/lifecycle-management/service-life/
weight: 3
---

# Hardware Service Life

**Physical hardware wears out on a calendar, whether or not anything has failed, so every unit's age
is tracked and its replacement is planned before it is due.** This is part of stage 4 of
[Lifecycle Management](/docs/policies/lifecycle-management/): discovery watches software for
releases and end of life, and this page does the same for hardware's age. The record is the
[Hardware Register](/docs/platforms/hardware/register/).

---

## Two dates

**Every physical unit has two dates: when it was made, and when it went into service at Deevnet.**
Most units are bought refurbished or used, so the two can be years apart, and each measures
something different:

- **Manufactured** measures the parts' own wear: capacitors, fans, batteries, flash. It is read
  from the unit's label, its firmware or BIOS build date, or decoded from its serial number.
- **In service** measures how long it has run here, the life a refurbished unit can be expected to
  give from the day it went in.

A date that is not known exactly is estimated and marked approximate. A unit with neither date
shows as Unknown until one is found. **Serial numbers are never published**: a date decoded from
one is recorded, and the serial number is not.

## Expected lives

**Each class of hardware has a design life, counted from manufacture, and a service life, counted
from going into service.** A unit is due for replacement at whichever of the two comes first.

{{< hardware-register show="classes" >}}

These are starting values, to be revised as units are replaced and their actual lives are seen.

## Parts inside a unit

**A part that wears out on its own clock, or moves between units, has its own row, beneath the unit
it is installed in.** UPS batteries are one example: they wear out several times faster than the UPS
around them. Drives are another, because they move from machine to machine.

- **A part keeps its own dates.** Its in-service date is when it first went into service here, not
  when it was moved into its current unit, so a drive's age follows it from machine to machine.
- **A move changes only where it is installed.** Its row says which unit it is in now, and its notes
  say where it came from.
- **Replacing a part does not reset the unit's clock.** A UPS with new batteries is still as old as
  its electronics.

## Signs of wear

**A wearable is due at its age limit, or earlier when it shows its own sign of wear.** Wearables
are the parts that wear out with use: drives, UPS batteries, and the microSD cards of production
Pis (those running a tenant's real service). The [Pi Lab](/docs/runbook/tenant/pi-lab/)'s cards
are not tracked, because lab cards are reflashed and replaced as a matter of course.

| Wearable | Due early when |
|---|---|
| **SSD** | It has used **90%** of its rated endurance, as the drive reports it |
| **Hard drive** | It has **any** reallocated or pending sector, the early sign of a failing disk |
| **UPS battery** | Its self-test fails, or **12 months** pass without one, counted from its last self-test or, if it has had none, from when it went in |
| **microSD card** | Never early: a card reports nothing, so it is due by age |
| **eMMC** | Never early, until its wear can be read: it is soldered to its board, so replacing it means replacing the board |

- **Power-on hours are recorded but make nothing due.** They measure time switched on, not damage.
- **A drive whose counters cannot be trusted** (an SSD that reports 0 hours after use, for example)
  is due by age alone, and the register says so.

**The register reads each sign beside the unit's dates.** A drive's are read by
[discovery](/docs/policies/lifecycle-management/discovery/) and joined to its row by an ID that
names no serial number
([ADR-0056](/docs/architecture/decisions/substrate/0056-hardware-discovery-drive-ids/)), each with
the day it was read. A UPS battery's self-test is recorded by hand.

## What being due requires

**A unit within a year of being due has its replacement planned; an overdue unit is a risk that is
recorded.**

- **Within a year:** its replacement is planned (below): a roadmap task, or a change record that
  is Planned.
- **Overdue:** it gets a [risk register](/docs/policies/risk-management/risk-register/) entry,
  reduced by replacing it or accepted with the reason written down.
- **Replaced:** the new unit goes in through a change (stage 3), and the old one is retired
  (stage 7). Its row stays in the register as retired, with its dates.

## Replacing at a planned rebuild

**When the machine a due part sits in is going to be rebuilt anyway, the part is replaced in that
rebuild, and the old part, if it still works, goes on the shelf as the spare.** The rebuild is
already paid for, so the new part costs no extra outage. The old part keeps its row and its dates,
with its status changed to spare. A spare past its own due date is a stopgap until a new one
arrives, and its notes say so.

## Running on with a spare

**When no rebuild is coming, a unit whose loss is rebuilt from code may run past its due date, as
long as a spare is ready to take its place.** Replacing working hardware early costs money and a change, and a failure of
something the site rebuilds by itself costs only the rebuild. It is accepted on three conditions:

- **Nothing is lost with it.** It holds only what code rebuilds: an OS disk with no guests or data
  on it, for example.
- **A spare that fits is held at the site**, recorded in the register as a spare.
- **The rebuild is hands-free**, from the site's own artifacts.

Its risk register entry is accepted on those terms, and its row in the register shows
**Accepted** instead of Overdue or Due soon. If any condition stops holding, it is due again.

## When it is reviewed

**The register is reviewed once a year, after any incident that involves hardware, and whenever a
unit goes in or comes out.** A review fills in missing dates, moves units between statuses, and
checks each unit that is due or overdue against the rules above.
