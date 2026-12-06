---
title: "MicroSD Registry"
weight: 4
---

# MicroSD Registry

The Deevnet MicroSD Registry (**DVNT-MSDR**) records every physical microSD card Deevnet uses: what
is on it, what it is for, and where it is. Each card carries a two-digit ID written on it in
permanent marker, so a card in a drawer or a reader can be matched to its row. The ID names the
card itself, not what it holds or where it runs: reimaging a card or moving it to another Pi
changes its row, never its ID. This page is the registry; git is its history, and nothing else
holds it.

The [Hardware Register](/docs/platforms/hardware/register/) tracks how old a production Pi's card is
and when it is due; this registry tracks which card is which, across every Pi, lab ones included.

---

## IDs

**A card's MSDR-ID is two uppercase hexadecimal digits, `01` to `FF`, written on the card.**

- **Allocated in order and never reused.** A retired or failed card keeps its ID and its row.
- **`00` is reserved** for a card that has not been given an ID.
- **In conversation, an ID may be written with an `x`**: `x01` is card `01`.
- **The next ID to assign is `07`.** It moves on each time a card is labelled.

## Statuses

| Status | Meaning |
|---|---|
| **available** | Confirmed free to reuse: blank, or its contents no longer wanted |
| **assigned** | Imaged for a purpose, not yet running in a device |
| **deployed** | Running in the device or location named |
| **retired** | Taken out of use on purpose; kept as a record |
| **failed** | Stopped working; kept as a record |
| **unknown** | Not yet confirmed by a physical check |

## Keeping it

- **Reimaging or reassigning a card** updates its row (contents, purpose, device, status and the
  date), never its ID.
- **A card is marked available only when that is confirmed**, not because it looks unused.
- **An attribute not yet known is left blank**, never guessed. Rows are filled in as the physical
  inventory is done.
- **Every change to a row updates its Last updated date**, in the same commit.
- **No serial numbers.** This repository is public; the card's written ID is what identifies it.

## Cards

More cards exist and are added as the physical inventory is reviewed.

| MSDR-ID | Manufacturer | Capacity | Contents / image | Purpose | Device or location | Status | Last updated | Notes |
|---|---|---|---|---|---|---|---|---|
| `01` | | | Deevnet Offline CD | | | unknown | 2026-12-06 | |
| `02` | | | EdS Mobile Lab Relay | | | unknown | 2026-12-06 | |
| `03` | | | EdS Prod v1 | | | unknown | 2026-12-06 | |
| `04` | | | Pi Builder Prototype | | | unknown | 2026-12-06 | |
| `05` | | | EdS Prod v2 | | | unknown | 2026-12-06 | |
| `06` | | | Pi HAT SDR | | | unknown | 2026-12-06 | |
