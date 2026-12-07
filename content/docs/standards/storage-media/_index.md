---
title: "Storage Media"
weight: 9
bookCollapseSection: true
---

# Storage Media

**Every drive, card and stick Deevnet uses is chosen for the job it does, and the job decides
the grade.** A disk a service writes to all day needs endurance and honest wear reporting; a stick
that carries an installer needs almost nothing. This standard names the jobs (the use classes),
and for each kind of medium says what its markings mean and what each job needs. It is what to
check when buying.

It covers *which* medium to buy. [Hypervisor Storage](/docs/standards/hypervisor-storage/) says
which disk holds what on a hypervisor;
[Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/) says when a
medium is due for replacement; [hardware discovery](/docs/policies/lifecycle-management/discovery/)
reads a drive's wear.

## Use classes

**Every medium has one use class, from the job it does now.**

| Use class | The job | What matters most | Examples |
|---|---|---|---|
| **Production** | A system or data a service relies on, written all day | Endurance, honest wear reporting, a known brand | A hypervisor's disks, the Builder's disk, EdS's backend card |
| **Lab** | A system reflashed as a matter of course | Responsiveness; losing it costs an afternoon | The Pi lab's cards |
| **Backup** | Written in bulk now and then, kept for years, read rarely | Capacity and reliability, not speed | The backup drives |
| **Offline** | Keys, or a system that is only read, kept off the network | Integrity: it must work the day it is needed, so it has a twin | The `pi-pki` card, the PKI key drives |
| **Ephemeral** | Carrying files or an installer | Almost nothing; label what is on it | The PKI transfer drive, installer sticks |

## By medium

| Medium | Page | The mark that matters most |
|---|---|---|
| **SSDs (NVMe and SATA) and hard drives** | [Drives](drives/) | An SSD's rated endurance and honest SMART; a hard drive's CMR recording |
| **USB drives** | [USB Drives](usb-drives/) | For keys, a known brand and a twin; for the rest, a label saying what is on it |
| **microSD cards** | [MicroSD Cards](microsd-cards/) | The A rating |
| **eMMC** | none | It is soldered to its board, so it is chosen with the board and replaced with it |

## Rules for every medium

- **A known brand, bought from the maker or a large retailer.** Fakes are common on marketplaces,
  and a fake reports more capacity than it has. Test a new card or stick with a full
  write-and-verify (`f3write`, then `f3read`) before its first use.
- **Production media must report their wear honestly.** Discovery reads power-on hours and wear
  from SMART; a drive that reports none, as the two Inland SATA SSDs do, can only be replaced by
  age. Such a drive is not bought for production again.
- **Offline media come in pairs.** A key drive has a backup key drive; a ceremony card has a second
  card flashed with the same image.
- **Removable media carry their ID.** Every microSD card and USB drive is written with its ID and
  recorded in its registry: the [MicroSD Registry](/docs/platforms/hardware/microsd-registry/) or
  the [USB Drive Registry](/docs/platforms/hardware/usb-registry/). Fixed drives are in the
  [Hardware Register](/docs/platforms/hardware/register/).
