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
- **The next ID to assign is `10`.** It moves on each time a card is labelled.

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
| `04` | | 128 GB | Raspberry Pi OS with desktop (the 2023-12-05 release): the original Pi Builder's system, with its `deevnet-infra` checkout and network-boot files | Pi Builder Prototype | | retired | 2026-12-07 | Out of use since mid-2026; kept with its contents. Booted 447 times |
| `05` | | | EdS Prod v2 | | | unknown | 2026-12-06 | |
| `06` | | | Pi HAT SDR | | | unknown | 2026-12-06 | |
| `07` | | 32 GB | Blank (FAT32) | | | available | 2026-12-07 | New; never used |
| `08` | | 128 GB | Blank (FAT32) | | | available | 2026-12-07 | Wiped 2026-12-07. Held the CaribouLite SDR image used for the on-air check on 2026-01-15; its spectrum captures were kept |
| `09` | | 128 GB | Blank (FAT32) | | | available | 2026-12-07 | Wiped 2026-12-07. Held Ubuntu 23.10 (2023), a Pi lab card managed by the old Ansible account |
| `0A` | | 128 GB | Blank (FAT32) | | | available | 2026-12-07 | Wiped 2026-12-07. Held Ubuntu 23.10 (2023), booted once |
| `0B` | | 128 GB | Blank (FAT32) | | | available | 2026-12-07 | Wiped 2026-12-07. Held Ubuntu 23.10 (2023), booted once |
| `0C` | | 128 GB | Blank (FAT32) | | | available | 2026-12-07 | Wiped 2026-12-07. Held Ubuntu 23.10 (2023), booted once |
| `0D` | | 4 GB | Blank (FAT32) | | | available | 2026-12-07 | Never used. Small enough for a Pi Zero; the `pi-pki` image (4 GiB) does not fit as built |
| `0E` | | 4 GB | Blank (FAT32) | | | available | 2026-12-07 | Never used. Small enough for a Pi Zero |
| `0F` | | 4 GB | Blank (FAT32) | | | available | 2026-12-07 | Never used. Small enough for a Pi Zero |
