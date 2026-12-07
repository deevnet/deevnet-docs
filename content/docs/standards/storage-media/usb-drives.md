---
title: "USB Drives"
weight: 2
---

# USB Drives

**Most USB drives are ephemeral, but every one is labelled with its ID, and the registry says what
is on it.** A stick that holds a Windows 11 installer is worth keeping rather than making again;
a key drive is worth more than anything else Deevnet owns. This page says what each job needs.
Every stick is in the [USB Drive Registry](/docs/platforms/hardware/usb-registry/).

## Markings

| Mark | Means |
|---|---|
| **USB 2.0** / **USB 3.x** (a blue tab, or "SS") | The interface speed. USB 3 is ten times faster for an installer; a key drive needs neither |
| Capacity | What it holds. Most installers fit in 8 to 16 GB |
| Brand | The only sign of how good its flash is: a stick reports nothing about its wear |

## Use classes

| Use class | The job | Minimum | Prefer |
|---|---|---|---|
| [**Key**](#key) (offline) | A PKI key drive or backup key drive | A known brand, bought new; one twin per key drive | A sturdy metal body; two of the same model |
| [**Transfer**](#transfer) (ephemeral) | The PKI transfer drive | A known brand | |
| [**Installer**](#installer) (ephemeral) | An OS or tool image worth keeping | Anything that works | USB 3 |
| [**Scratch**](#scratch) (ephemeral) | Moving files, anything short-lived | Anything that works | |

### Key

**A key drive holds the Root CA's and Site CAs' encrypted keys, and is only ever plugged into the
offline ceremony Pi** ([Root of trust ceremony](/docs/runbook/root-of-trust/ceremony/)). It is
LUKS2-encrypted, and has a backup key drive made at the same ceremony.

- **It never goes into a networked machine, for any reason**: not to read its label, not to check
  what is on it. Its registry row is written from its label and from the ceremony's own record.
- **A key drive and its backup are bought new, from a known brand**, and are never reused for
  anything else, even after their keys are retired.

### Transfer

**The transfer drive carries certificates out of a ceremony and signing requests in, never a key.**
It is plain FAT32, labelled `TRANSFER`, and it is the only thing that crosses between the offline
Pi and the Builder.

### Installer

**An installer stick holds an image someone would otherwise have to make again**: a Windows 11
installer, a Fedora live image, a vendor's firmware tool. Its registry row names the image and its
version, so the stick is found instead of remade. When the image is too old to use, the stick is
rewritten and its row updated, or it becomes scratch.

### Scratch

**A scratch stick holds nothing anyone needs.** It still carries its ID, so it can be told apart
from the sticks that matter.
