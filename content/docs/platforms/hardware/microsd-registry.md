---
title: "MicroSD Registry"
weight: 4
---

# MicroSD Registry

Every microSD card Deevnet uses, by the ID written on it (**DVNT-MSDR**). Open a row with its ▸ for
the card's contents and notes. The next ID to assign is {{< microsd-registry next >}}.

{{< microsd-registry >}}

**Storage cases:** cards not in a device are kept in numbered cases.

{{< microsd-registry cases >}}

---

## What it is

The registry records what is on each physical card, what it is for, and where it is. Each card
carries its two-digit ID in permanent marker, so a card in a drawer or a reader can be matched to
its row. The ID names the card itself, not what it holds or where it runs: reimaging a card or
moving it to another Pi changes its row, never its ID. This page is the registry, kept in
`data/microsd_registry.yaml`; git is its history, and nothing else holds it.

The [Hardware Register](/docs/platforms/hardware/register/) tracks how old a production Pi's card is
and when it is due; this registry tracks which card is which, across every Pi, lab ones included.
More cards exist, and are added as the physical inventory is reviewed.

## IDs

**A card's MSDR-ID is two uppercase hexadecimal digits, `01` to `FF`, written on the card.**

- **Allocated in order and never reused.** A retired or failed card keeps its ID and its row. The
  next ID is worked out from the highest one recorded.
- **`00` is reserved** for a card that has not been given an ID.
- **In conversation, an ID may be written with an `x`**: `x01` is card `01`.

## Statuses

{{< microsd-registry legend >}}

## Keeping it

- **Reimaging or reassigning a card** updates its row (contents, purpose, device, status and the
  date), never its ID.
- **A card not in a device is in a numbered storage case**, `SC01` and onward. Each case's rows and columns are recorded, so the page shows how much room is left and maps its slots. Slots are numbered left to right, top to bottom, the lid's rows first: in `SC01` the lid holds `01`–`15` and the base `16`–`30`. **A card whose contents are kept has its slot recorded**; a blank card may go in any free slot.
- **A card is marked available only when that is confirmed**, not because it looks unused.
- **An attribute not yet known is left out**, never guessed. Rows are filled in as the physical
  inventory is done.
- **Every change to a row updates its `updated` date**, in the same commit.
- **No serial numbers.** This repository is public; the card's written ID is what identifies it.
