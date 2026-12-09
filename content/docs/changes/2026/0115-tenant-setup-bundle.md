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
| **Status** | Planned |
| **Window** | A few minutes, operator at the Builder with a handover card. No outage: a script change on the Builder, and one test admission revoked again |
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
change, `make admit` also writes `~/<name>-setup-bundle.zip`: `README.txt` (a welcome and the
first steps, linking the docs), `credentials.txt` (the handover details) and `deevnet-root-ca.pem`.
`make bundle-copy` puts it on a card or stick plugged into the Builder: the tenant's own, or one of
the site's handover cards, 4 GB microSD cards [0E and 0F](/docs/platforms/hardware/microsd-registry/).
With the root in hand, the tenant's first download on site is verified, with no `-k`.

The zip is plain, by the owner's choice: it is handed over in person, the token in it works once
for 72 hours, and `make unadmit` revokes the admission if a card goes astray.

## Goal

- `make admit` writes `~/<name>-setup-bundle.zip`, mode 0600, holding `README.txt`,
  `credentials.txt` and `deevnet-root-ca.pem` under `<name>-setup-bundle/`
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
| A lost card carrying a live token | the handover | Single-use token, 72-hour expiry, `make unadmit`; the README tells the tenant to delete `credentials.txt` after the first apply |
| A test admission left live | Step 2 | Step 2 ends with `make unadmit` |

## Prerequisites

- [ ] [mgmt#161](https://github.com/deevnet/ansible-collection-deevnet.mgmt/pull/161) merged
- [ ] A work session open for Step 2: `ANSIBLE_ASK_VAULT_PASS=true make bao-open`, closed after
  ([A work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session))
- [ ] Card 0E at hand, with a card reader for the Builder
- [ ] A second computer to open the copy on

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
3. On the second computer, the zip opens to the three files, and the root's fingerprint matches the one in `credentials.txt`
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

- [ ] Step 1: Update the Builder
- [ ] Step 2: A test admission, onto card 0E and off again
- [ ] Verification: the bundle opened on a second computer, and the test admission revoked

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| | | |

### Departures from the plan

-

## Follow-ups

- [ ] Two USB sticks set aside for handover, once USB sticks are inventoried
