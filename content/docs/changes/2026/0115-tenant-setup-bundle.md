---
title: "CHG-0115: Tenant Setup Bundle at Admission"
weight: -115
---

# CHG-0115: Tenant Setup Bundle at Admission

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Change type** | Deployment |
| **Classification** | Routine |
| **Status** | **Complete, 2026-12-09.** The test admission went onto card 0E and off again, and the Builder runs the result from `main` ([mgmt#162](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/162) merged) |
| **Window** | Planned: a few minutes. Actual: 2026-12-09, 12:38 to 13:20 UTC, operator at the Builder with card 0E. No outage |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the admission scripts run here). The Deevnet API takes one test admission and its revocation; nothing else changes |
| **Automation** | `deevnet.mgmt`: `make admit`, `make unadmit`, and the new `make bundle-copy` and `make bundle-clear` (`scripts/tenant-admission.sh`, `scripts/tenant-bundle.sh`, [mgmt#161](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/161)) |
| **Risk** | Low. Most likely to go wrong: `bundle-copy` choosing the wrong disk, which it guards against by taking only an unmounted FAT or exFAT filesystem on a removable or USB disk of 256 GB at most, showing it and asking first, and never formatting |
| **Related changes** | None |
| **Related incidents** | None |
| **Related runbooks** | [Tenant Admission](/docs/runbook/substrate/tenant-admission/) |

---

## Summary

**Admitting a tenant now also makes a setup bundle the tenant can carry away on a card or stick.**
Until now `make admit` wrote `~/<name>-admission.txt`, a handover file for the operator to read
out or pass on, and the tenant fetched the Deevnet Root CA from the site with `curl -k`. After this
change, `make admit` also writes `~/<name>-setup-bundle.zip`: `setup-walkthrough.txt` (a
welcome, the tenant's details from the handover, and the first steps, linking the docs) and
`deevnet-root-ca.pem`.
`make bundle-copy` puts it on a card or stick plugged into the Builder: the tenant's own, or one of
the site's handover cards, 4 GB microSD cards [0E and 0F](/docs/platforms/hardware/microsd-registry/).
With the root in hand, the tenant's first download on site is verified, with no `-k`.

The zip is plain, by the owner's choice: it is handed over in person, the token in it works once
for 72 hours, and `make unadmit` revokes the admission if a card goes astray.

## Goal

- `make admit` writes `~/<name>-setup-bundle.zip`, mode 0600, holding
  `setup-walkthrough.txt` and `deevnet-root-ca.pem` under `<name>-setup-bundle/`
- `make bundle-copy NAME=<name>` copies it to card 0E, and the copy opens on another computer
- `make bundle-clear` deletes it from the card, and `make unadmit` deletes the zip on the Builder

## Scope

**In scope:** the bundle at admission, copying it to a card or stick, clearing a returned one, the
Tenant Admission runbook.
**Out of scope:** formatting cards or sticks; a starter Terraform directory or the provider's
install scripts in the bundle; encrypting the bundle; inventorying USB sticks (two will join 0E and
0F once they are).

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| Writing to the wrong disk | `bundle-copy`, `bundle-clear` | Only an unmounted FAT or exFAT filesystem on a removable or USB disk of 256 GB at most; shown and confirmed before writing; nothing formatted. The Builder's internal EFI partition was confirmed excluded in testing |
| A lost card carrying a live token | the handover | Single-use token, 72-hour expiry, `make unadmit`; the walkthrough tells the tenant to delete it after the first apply |
| A test admission left live | Step 2 | Step 2 ends with `make unadmit` |

## Prerequisites

- [x] [mgmt#161](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/161) merged
- [x] A work session open for Step 2: `ANSIBLE_ASK_VAULT_PASS=true make bao-open`, closed after
  ([A work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session))
- [x] Card 0E at hand, with a card reader for the Builder
- [x] A second computer to open the copy on

## Procedure

### Step 1: Update the Builder

Pull `deevnet.mgmt` on the Builder. Not disruptive.

**Run:**

```bash
cd /srv/dvnt/ansible-collection-deevnet.mgmt && git switch main && git pull
make help | grep bundle
```

**Verify:**

1. `make help` lists `bundle-copy` and `bundle-clear`

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: A test admission, onto card 0E and off again

Admit a throwaway name, copy its bundle to 0E, open it elsewhere, then clear the card and revoke
the admission.

**Run:**

```bash
make admit NAME=bndltest
make bundle-copy NAME=bndltest            # with 0E in the reader
# open the zip on a second computer, then put 0E back in the Builder's reader
make bundle-clear
make unadmit NAME=bndltest
```

**Verify:**

1. `make admit` prints a `setup bundle:` line, and `ls -l ~/bndltest-setup-bundle.zip` shows `-rw-------`
2. `make bundle-copy` names 0E's reader, asks, and reports the copy checked and unmounted
3. On the second computer, the zip opens to the two files, and the root's fingerprint matches the one in `setup-walkthrough.txt`
4. `make bundle-clear` deletes one bundle; `make unadmit` reports the admission revoked, and `~/bndltest-*` are gone

**Undo:** [Undo Step 2](#undo-step-2)

## Verification

Step 2's checks are the acceptance: a real admission's bundle, written, copied, opened elsewhere,
cleared and revoked.

## Undo

### Undo Step 2

`make unadmit NAME=bndltest` if it did not run, and `make bundle-clear` with 0E in the reader.

### Undo Step 1

Revert mgmt#161 and pull again. `make admit` goes back to writing only the handover file; bundles
already written are deleted by hand.

## To close

**This change closes when every item below is done.** One line each: the steps and the check.

- [x] Step 1: Update the Builder
- [x] Step 2: A test admission, onto card 0E and off again
- [x] Verification: the bundle opened on a second computer, and the test admission revoked
- [x] The fixes from Step 2 ([mgmt#162](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/162)) merged, and the Builder pulled back onto `main`

## Outcome

*Completed after the change has run.*

Times are UTC on 2026-12-09. The two admissions' times are exact, from their 72-hour expiries;
the others are approximate, from the session.

| When | Steps | What happened |
|---|---|---|
| ~12:38 | Step 1 | mgmt#161 merged and pulled on the Builder; `make help` listed `bundle-copy` and `bundle-clear`. OpenBao opened by the owner |
| 12:40 | Step 2 | `make admit NAME=bndltest` wrote the handover and `~/bndltest-setup-bundle.zip`, both mode 0600. `make bundle-copy` copied it to 0E (`/dev/sdb1`), checked and unmounted, but named the partition as its own disk: the PKNAME bug below |
| 12:40–12:58 | Step 2 | Fixes made from the owner's review of the card (below), on the branch of [mgmt#162](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/162), which the Builder ran from then on |
| 12:58 | Step 2 | `FORCE=1 make admit NAME=bndltest` made a fresh bundle: `setup-walkthrough.txt` and `deevnet-root-ca.pem`. `make bundle-copy` named `/dev/sdb1 on /dev/sdb (MassStorageClass, 4.0 GB, vfat)`, labelled it `BNDLTEST`, copied, checked and unmounted |
| before 13:16 | Verification | The owner opened the card on a second computer: it mounted as `BNDLTEST`, the zip held the two files, the root's fingerprint matched, and the walkthrough read as intended |
| ~13:16 | Step 2 | `make bundle-clear` deleted the bundle and the label; `make unadmit NAME=bndltest` revoked the admission and deleted `~/bndltest-*`. A read-only look at 0E found only the operating systems' own index files |
| ~13:20 | Close | mgmt#162 and builder#82 merged; the Builder's `deevnet.mgmt` checkout switched back to `main` and pulled, with the walkthrough and the disk-lookup fix in it |

### Departures from the plan

- **A bug in `bundle-copy`: a partition was judged as its own disk.** With `PKNAME` among its columns
  `lsblk` lists devices flat, so the card's partition was checked by its own size and flags, not
  its disk's. Harmless on 0E, where the partition is the whole card, but a small FAT partition on a
  large USB drive could have passed the 256 GB limit. Fixed in mgmt#162 and re-run.
- **The bundle changed during Step 2, from the owner's review.** The card is labelled with the
  tenant's name (`BNDLTEST`, removed by `bundle-clear`); the first-apply step says `terraform init`,
  `plan` and `apply` with all three variables, not `make`; a step on where Terraform state lives was
  added; `README.txt` and `credentials.txt` became one `setup-walkthrough.txt`; step 4 points at
  `infra/` ([docs#607](https://github.com/deevnet/deevnet-docs/pull/607)). All in mgmt#162. The
  bundle was made again with `FORCE=1` to test them, which replaced the first test Wi-Fi key.
- **The copies ran with `YES=1`**, since the prompt could not be answered from the operator's
  session; the device was confirmed with `lsblk` first each time.
- **The tools the bundle needs were on the Builder by chance.** `zip`, `dosfstools` and
  `exfatprogs` are added to the Builder's `base` role in
  [builder#82](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/82).

## Follow-ups

- [ ] Two USB sticks set aside for handover, once USB sticks are inventoried
- [x] A USB stick tested after closing, 2026-12-09, with a dummy bundle and no admission: copy and
  label worked as on 0E. The bundle had been unzipped onto the stick on a Mac, and
  `make bundle-clear` left the unzipped folder (which for a real tenant holds the credentials),
  macOS's `._` files and its Spotlight index. Fixed in
  [mgmt#163](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/163) and the runbook in
  [docs#608](https://github.com/deevnet/deevnet-docs/pull/608), which also records the owner's rule:
  a tenant's own card or stick stays with them, a site card is handed back and cleared
- [x] [builder#82](https://github.com/deevnet/ansible-collection-deevnet.builder/pull/82) merged, so a rebuilt Builder has `zip`, `dosfstools` and `exfatprogs`
- [x] Next version of the bundle, if wanted: tdemo's starter files for `infra/` and the provider's install scripts.
  Taken up by [CHG-0116](/docs/changes/2026/0116-setup-bundle-v2/).
