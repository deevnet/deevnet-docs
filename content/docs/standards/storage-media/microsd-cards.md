---
title: "MicroSD Cards"
weight: 3
aliases:
  - /docs/standards/microsd-cards/
---

# MicroSD Cards

**A Pi's microSD card is chosen for the job it does: a card that runs a service all day needs a
better grade than one that boots a read-only system.** This page says what the markings on a
card mean, the four use classes and what each needs, and what to check when buying. It is part of
the [Storage Media](/docs/standards/storage-media/) standard. Every card
Deevnet has is in the [MicroSD Registry](/docs/platforms/hardware/microsd-registry/), with its
spec and its use class.

## Reading the markings

**The mark that matters for a system card is the A rating.** An operating system reads and writes
in small, scattered pieces. The speed marks (Class 10, U1, U3, V10, V30) promise only a sustained
*sequential* write, for recording video. The A rating is the one that promises small random reads
and writes.

| Mark | Means | Promises |
|---|---|---|
| **SDHC** / **SDXC** | Capacity family | SDHC is 4 to 32 GB, SDXC over 32 GB. Nothing about speed |
| **Class 10** (a C around 10) | Speed Class | 10 MB/s sustained sequential write |
| **U1** / **U3** (a U around 1 or 3) | UHS Speed Class | 10 MB/s or 30 MB/s sustained sequential write |
| **V10** / **V30** | Video Speed Class | 10 MB/s or 30 MB/s sustained sequential write |
| **I** (a Roman one) | UHS-I bus | The bus every Pi uses. Faster buses (UHS-II, SD Express) are not used by a Pi 4 |
| **A1** | Application Performance Class 1 | 1,500 random reads and 500 random writes a second, at 4 KB |
| **A2** | Application Performance Class 2 | 4,000 random reads and 2,000 random writes a second, **but only on a host that uses its command queue.** A Pi 4 does not, so there an A2 card performs like an A1 |
| **Endurance** in the name | High Endurance, Max Endurance, PRO Endurance | Built and warranted to be written continuously, as in a dashcam |

**A card reports nothing about its own wear.** Unlike a drive, it has no counter to read, so a
production card is replaced by age ([Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/)).
An endurance-rated card is the only way to buy more life up front.

## Use classes

| Use class | What runs on it | Minimum | Prefer | Size |
|---|---|---|---|---|
| [**Production**](#production) | A service someone relies on, writing all day | A1, and U1 or V10, from a known brand | An endurance-rated card | 32–64 GB |
| [**Lab**](#lab) | Lab Pis, relays, the SDR, scratch systems | A1, and U1 or V10 | | 32 GB |
| [**Offline**](#offline) | A read-only system that is never written | Class 10 from a known brand, at least 8 GB | | 8–32 GB |
| [**Not a system card**](#not-a-system-card) | Nothing that matters | | | |

### Production

**A production card runs a tenant's real service, or the factory's, and writes to it all day**:
EdS's backend, or a take-home kit keeping its own metrics and logs. It needs the A1 rating at
least, from a known brand, and should be endurance-rated, because a card that fails takes the
service with it and gives no warning. Bigger helps a little: the same writes spread over more
flash wear each part less. **64 GB is the sensible top**; 128 GB buys nothing a Pi uses.

### Lab

**A lab card runs a lab Pi, a relay, the SDR or a scratch system**: work that is reflashed as a
matter of course, and whose loss costs an afternoon. It needs the A1 rating, so the system is
responsive, but not endurance. **32 GB is plenty**: every lab image Deevnet builds is 8 GB or
less.

### Offline

**An offline card boots a system that never writes to it**: the
[root of trust ceremony](/docs/runbook/root-of-trust/ceremony/)'s `pi-pki` image runs from a
read-only root under a RAM overlay, so the card is only read. Speed changes only how long it takes
to boot, and the card does not wear. Any Class 10 card from a known brand, at least 8 GB, will do.
**Keep a second card flashed** with it, so a dead card does not stop a ceremony.

### Not a system card

**A card with no Class 10 or A rating, or from an unknown brand, is not used for a Pi's system**,
except a small single-job image on a Pi Zero, whose loss does not matter. Such cards are fine for
moving files.

## Buying

- **Read the A rating first**, then the brand. For production or lab, A1 is the minimum; A2 is
  fine but buys nothing on a Pi 4. For production, look for "Endurance" in the name.
- **32 GB is the default size**, and 64 GB the most a Pi system card needs.
- **Buy from the maker or a large retailer.** Fake cards are common on marketplaces, and report
  more capacity than they have.
- **Test a new card before its first use:** a full write-and-verify in the Builder's card reader,
  such as `f3write` then `f3read`, proves its capacity is real.
- **Record it in the [MicroSD Registry](/docs/platforms/hardware/microsd-registry/)** with its
  maker, spec and the next ID, and write the ID on it.
