---
title: "USB Drive Registry"
weight: 5
---

# USB Drive Registry

Every USB drive Deevnet keeps, by the ID written on it (**DVNT-USBR**). Open a row with its ▸ for
the drive's contents and notes; which drive suits which job is the
[USB Drives](/docs/standards/storage-media/usb-drives/) page of the Storage Media standard. The
next ID to assign is {{< usb-registry next >}}.

{{< usb-registry >}}

---

## What it is

The registry records what is on each USB drive, what it is for, and where it is. Most USB drives
are short-lived, but a drive that holds something worth keeping, such as an installer, is found
here instead of being made again, and the PKI's key drive is the most valuable thing Deevnet owns.
Each drive carries its ID in permanent marker. The ID names the drive itself: rewriting a drive
changes its row, never its ID. This page is the registry, kept in `data/usb_registry.yaml`; git is
its history.

**A key drive is never plugged into a networked machine, not even to read it.** Its row is written
from its label and from the ceremony's own record.

## IDs

**A drive's ID is `U` and two uppercase hexadecimal digits, `U01` to `UFF`, written on the drive.**
The `U` keeps a USB drive's ID apart from a microSD card's
([MicroSD Registry](/docs/platforms/hardware/microsd-registry/)).

- **Allocated in order and never reused.** A retired or failed drive keeps its ID and its row. The
  next ID is worked out from the highest one recorded.
- **`U00` is reserved** for a drive that has not been given an ID.

## Statuses

{{< usb-registry legend >}}

## Keeping it

- **Rewriting or reassigning a drive** updates its row (contents, purpose, use class, where it is,
  status and the date), never its ID.
- **An installer's row names its image and version**, so it is found instead of remade.
- **A drive is marked available only when that is confirmed**, not because it looks unused.
- **A drive not in a device may be kept in a storage case**, with an address as the MicroSD
  Registry's cards have.
- **An attribute not yet known is left out**, never guessed.
- **No serial numbers.** This repository is public; the drive's written ID is what identifies it.
