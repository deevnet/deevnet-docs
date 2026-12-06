---
title: "ADR-0056: Hardware Discovery's Drive IDs and Data"
weight: -56
---

# ADR-0056: Discovery Names Each Drive by a Keyed Hash of Its Serial Number, and Writes What It Reads to a File of Its Own

|  |  |
|--|--|
| **Status** | Accepted (2026-12-06): the owner chose both while settling [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/) v2's open questions |
| **Date** | 2026-12-06 |
| **Scope** | How hardware discovery recognises a drive, and where the values it reads are kept. Not when a drive is due, which is [Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/) |
| **Related** | [Hardware Register](/docs/platforms/hardware/register/), [A Self-Updating Hardware Register](/docs/architecture/proposals/self-updating-hardware-register/) (proposal), [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/) roadmap |

---

## Context

**Discovery must recognise the same drive from one run to the next, even after it moves to another
machine, without publishing anything that identifies it.** Drives move between machines, and a
drive's hours and wear belong to the drive, not to the slot it is in. The only thing a drive
reports that stays with it is its serial number. The register is in a public repository, and
serial numbers are never published there.

**The register's rows are written by hand, and discovery's values change every run.** Hours and
wear change every day. A pull request that mixes them with hand edits is hard to review.

## Options considered

How a drive is recognised:

| Option | For | Against |
|---|---|---|
| **A keyed hash of the serial number** | Stays with the drive across machines and sites; cannot be reversed, or checked against a guessed serial number, without the key | A secret key to keep, and an ID that means nothing to a reader |
| A plain hash of the serial number | No key to keep | Serial numbers follow vendor patterns, so anyone with a guess can confirm a match |
| Host, slot and model | Nothing to hash | A moved drive looks like one missing and one new, and its history is lost |

Where discovered values live:

| Option | For | Against |
|---|---|---|
| **A file of discovery's own** | Hand-written and machine-written data never mix; discovery's pull request is easy to read | Two files to join |
| The same rows as the hand-written fields | One file | Every run's hours rewrite hand-written rows, and the diff mixes both |

## Decision

**1. A drive's ID is a keyed hash of its model and serial number.** It is `d-` followed by the first
ten hexadecimal digits of HMAC-SHA256, keyed with a secret, over the drive's model and serial
number as the drive reports them (for example `d-3f9a1c2e07`). One key serves every site, so a drive
keeps its ID when it moves between sites. The key is kept in the factory's vault and is never
written to the register.

**2. Discovery writes what it reads to `data/hardware_observed.yaml`, and nothing else writes
there.** Each entry is keyed by drive ID: the host and device it was found in, its model, its hours,
its signs of wear, whether its counters can be trusted, and the day it was read. A hand-written row
in `data/hardware_register.yaml` names its drive with `drive: d-…`, and the register joins the two.

**3. Discovery edits the hand-written file only to propose a change a person must accept.** That
means a new drive's row, a drive no longer found, or a moved drive's `in`. Each comes in the same
pull request as the values, for the owner to merge.

## Consequences

- **A serial number never leaves the run.** Discovery reads it, hashes it in memory, and writes
  only the ID. Its reports carry the ID as well.
- **Losing the key changes every drive's ID.** The next run would see every drive as new. The key
  is backed up with the rest of the vault.
- **An ID tells a reader nothing.** The register shows each drive's model, host and role beside it;
  the ID is only for matching.
- **A drive that reports no serial number** cannot be recognised across moves. Discovery records it
  by host, device and model, and flags it.
