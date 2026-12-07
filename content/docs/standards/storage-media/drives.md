---
title: "Drives"
weight: 1
---

# Drives: SSDs and Hard Drives

**An SSD is bought on its rated endurance and its honest wear reporting; a hard drive on its
recording method.** This page says what the markings and datasheet terms mean, and what each use
class of the [Storage Media](/docs/standards/storage-media/) standard needs. Every drive in
service is in the [Hardware Register](/docs/platforms/hardware/register/), with the wear discovery
reads from it.

## SSDs: NVMe and SATA

| Term | Means | Why it matters |
|---|---|---|
| **TBW** (terabytes written) | The total writes the maker warrants | The drive's endurance. Discovery reads how much of it is used, and the drive is due at 90% ([Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/)) |
| **DWPD** (drive writes per day) | TBW spread over the warranty: how many times a day the whole drive can be rewritten | A fair way to compare drives of different sizes |
| **TLC** / **QLC** | Three or four bits stored in each flash cell | QLC is cheaper and denser, but wears faster, and slows sharply once its fast cache fills during a long write |
| **DRAM** / **DRAM-less** | Whether the drive has its own memory for its map of where data lives | DRAM-less NVMe drives borrow host memory and are fine for a system disk; a DRAM-less SATA drive slows under sustained writes |
| **PLP** (power-loss protection) | Capacitors that let the drive finish writing when power fails | Mostly on enterprise drives. Without it, a power cut can lose the last writes, which is one reason the UPS matters |
| **SMART** | The drive's own health and wear counters | Discovery depends on them. A drive that reports no power-on hours or wear cannot be watched |

| Use class | Minimum | Prefer |
|---|---|---|
| **Production** | A known brand; honest SMART (power-on hours and a wear figure); TLC; enough TBW to last five years at the writes it will see | DRAM, or HMB on NVMe; PLP where it can be had |
| **Lab** | A known brand | |
| **Backup** | A known brand; honest SMART | A hard drive is usually better value (below) |

**Size the endurance from what discovery measures.** Discovery records each drive's wear and hours;
the wear used per year of service shows how long a drive of a given TBW will last in the same job.

## Hard drives

| Term | Means | Why it matters |
|---|---|---|
| **CMR** | Conventional recording: tracks side by side | Steady performance under any write pattern |
| **SMR** | Shingled recording: tracks overlap, so rewriting one means rewriting its neighbours | Cheaper per terabyte, but slows badly under sustained or random writes, and a RAID rebuild can take days. Makers do not always say: check the datasheet. A "NAS" drive is not always CMR |
| **Workload rating** | Terabytes a year the maker rates it for | Desktop drives are rated low; NAS and surveillance drives higher |
| **5,400 / 7,200 rpm** | Spindle speed | Faster seeks and more heat; either is fine for backup |

| Use class | Minimum | Prefer |
|---|---|---|
| **Production** | CMR; a NAS or enterprise rating; honest SMART | An SSD instead, for anything latency matters to |
| **Backup** | CMR; honest SMART | A NAS rating |

**A hard drive is due on its first reallocated or pending sector**, which discovery reads from
SMART ([Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/)).
