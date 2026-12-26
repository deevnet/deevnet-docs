---
title: "CHG-0130: The Slack Agent and the Session Broker on the Builder"
weight: -130
---

# CHG-0130: The Slack Agent and the Session Broker on the Builder

| | |
|---|---|
| **Date** | 2026-12-24 |
| **Change type** | Deployment |
| **Classification** | Structural |
| **Status** | In progress |
| **Window** | Started 2026-12-24; about two hours at the terminal, with the phone |
| **Site** | mobile |
| **Systems** | `dv00bld001p01` (the Builder): the agent, the broker, the operator's Claude Code settings; every Linux host a_autoprov reaches (17), for the session key |
| **Automation** | `deevnet.builder`: `make slack-agent` (`slack_agent` role); `deevnet.mgmt`: `make session-key` (`session_key` role); `deevnet-slack-agent`: `make stage`; inventory `ansible-inventory-deevnet.mobile` |
| **Risk** | Medium: the Builder starts holding the vault password and share 2 (sealed to its TPM), and every host gains an authorized key. Most likely to go wrong: the merged Claude Code settings or hooks get in the way of terminal sessions |
| **Related changes** | None |
| **Related incidents** | None |
| **Related runbooks** | [Slack Agent](/docs/runbook/substrate/slack-agent/), [OpenBao's Keys](/docs/runbook/substrate/building-recovery/openbao-keys/) |

---

## Summary

**The Slack Agent is installed on the Builder, so the operator can work with Claude Code from a
phone, approving its steps and opening work sessions.** Today Claude Code runs only at the
terminal, and a work session opens only there. After this change, a private Slack channel reaches a
Claude Code session on the Builder, and a session broker holds the work-session kit sealed to the
Builder's TPM, releasing it only on an authenticator code
([ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/),
[ADR-0061](/docs/architecture/decisions/substrate/0061-slack-agent-authority/)). It carries out the
Install phase of the [Slack Agent plan](/docs/roadmap/infrastructure/substrate/slack-agent/plan/),
and its Verification is the plan's Proof.

## Goal

- `deevnet-slack-agent` and `deevnet-session-broker` from release `v0.1.0` are in `/usr/local/bin` on the Builder, matching CI's checksums.
- The operator's `~/.claude/settings.json` holds the terminal lock's hooks and the deny rules, with everything it held before.
- `systemctl --user is-active deevnet-slack-agent` and `systemctl is-active deevnet-session-broker` both answer `active`.
- `/etc/credstore.encrypted/` holds `vault-password`, `unseal-share`, `session-key` and `totp-secret`, and none of them opens on another machine.
- `a_autoprov` on each of the 17 Linux hosts accepts the session key.
- Every check in [Verification](#verification) passes from the phone.

## Scope

**In scope:** the release; the `slack_agent` role's run on the Builder; the five vault values;
enrolling the kit; the session key on every Linux host; the checks from the phone.

**Out of scope:** network devices (not Linux; they keep `a_autoprov`'s own key); tenant
maintenance, which stays at the terminal (ADR-0060 §5); binding the kit to measured boot (ADR-0060's
open question).

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| The merged settings break terminal sessions | `~/.claude/settings.json` | A copy is taken first (Prerequisites); Step 2 checks a terminal session before going on |
| A secret reaches a transcript or Slack | the enrollment | Enrolled only at the terminal, with prompts that do not echo; the transcript checks run in Verification |
| The broker leaves OpenBao open | the identity VM | It seals on close, at its time limit and when it stops; Verification closes a session on a short limit |
| A host refuses the new key's options | the 17 hosts | `a_autoprov`'s own key is untouched, so nothing loses access |

## Prerequisites

- [x] Merged: deevnet-slack-agent #13, deevnet.builder #88, deevnet.mgmt #181, inventory #213
- [x] Release `v0.1.0` tagged, CI green, and staged: `make -C deevnet-slack-agent stage VERSION=v0.1.0`
- [x] A copy of the operator's settings: `cp ~/.claude/settings.json ~/.claude/settings.json.pre-chg-0130`
- [ ] The phone at hand, with the authenticator app and the Slack app signed in
- [ ] OpenBao sealed, and no terminal Claude Code session but the one running this, if any

## Procedure

### Step 1: The vault values

At the terminal, never in an agent's session: `claude setup-token`, then `ansible-vault edit` the
five `vault_slack_agent_*` values into `group_vars/all/vault.yml`, and merge them through a pull
request ([runbook](/docs/runbook/substrate/slack-agent/#the-tokens)).

**Verify:** the pull request changes only `group_vars/all/vault.yml`, still encrypted.

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: The role

**Run:**

```bash
make -C ansible-collection-deevnet.builder slack-agent
```

**Verify:**

1. `systemctl --user is-active deevnet-slack-agent` answers `active`, and its journal shows `serving` with no token in it.
2. The broker says its kit is missing, and `systemctl status deevnet-session-broker` shows its condition unmet.
3. A new terminal Claude Code session starts normally, and `/permissions` lists the deny rules.
4. A message in the channel is answered in its thread.

**Undo:** [Undo Step 2](#undo-step-2)

### Step 3: The kit

At the terminal, as in the [runbook](/docs/runbook/substrate/slack-agent/#the-kit): the
authenticator secret, the vault password, share 2 and a new session key, then restart the broker.

**Verify:**

1. `deevnet-session-broker status` answers `sealed`.
2. A copy of `/etc/credstore.encrypted/vault-password` fails to decrypt on another machine.

**Undo:** [Undo Step 3](#undo-step-3)

### Step 4: The session key on every host

Put the public half in `deevnet_session_ssh_key` through a pull request, then:

```bash
make -C ansible-collection-deevnet.mgmt session-key
```

**Verify:** each of the 17 hosts' `~a_autoprov/.ssh/authorized_keys` holds it, beside the key
it already had; a host reported unreachable is run again when it is up.

**Undo:** [Undo Step 4](#undo-step-4)

## Verification

**The plan's definition of done, checked from the phone.** Each gets a row under Outcome.

1. A question answered in its thread, using the `deevnet-patch` tools; a reply carries the session on; a message from another Slack user is ignored.
2. Approve; Approve then auto, then `manual`; Deny without a reason and with one (Claude sees it and stops); a prompt answered after more than 30 minutes.
3. Refused after Approve and in auto mode: `gh pr merge`, reading a vault file, `systemd-creds`, and `env`. `sudo` is put to the operator in auto mode.
4. A Slack turn refused while a terminal session runs; a dirty repository left alone.
5. A work session opened with a code; a playbook that needs the vault and SSH runs in it (`make bao-status`, then a read-only playbook on a host); End seals OpenBao and empties the agent.
6. A used code refused; five wrong codes lock the broker, and `reset` frees it.
7. A session closing on a short limit: the role run with `-e slack_agent_session_length=5m` (`ansible-playbook playbooks/site.yml --limit slack_agents --tags slack_agent`), then `make slack-agent` to put four hours back.
8. The transcript check: clean after a session; a planted fake secret in a scratch transcript flagged by `deevnet-session-broker check`, by name only.

## Undo

**Steps are backed out in reverse order.** Undo stays practical throughout: nothing here changes a
host's existing access or OpenBao's keys.

### Undo Step 4

Move the public half to `deevnet_session_ssh_keys_retired`, empty `deevnet_session_ssh_key`, and
run `make session-key`.

### Undo Step 3

`sudo systemctl stop deevnet-session-broker`, then `sudo shred -u` the four files in
`/etc/credstore.encrypted/`.

### Undo Step 2

`systemctl --user disable --now deevnet-slack-agent`; `sudo systemctl disable --now
deevnet-session-broker`; restore `~/.claude/settings.json` from its copy; remove the two binaries,
`deevnet-vault-pass`, the units and `~/.config/deevnet-slack-agent/`.

### Undo Step 1

Remove the five values with `ansible-vault edit`, and revoke the tokens: the Claude token at
claude.ai, the Slack tokens in the app's settings.

## To close

**This change closes when every item below is done.**

- [x] Prerequisites: the four pull requests merged, `v0.1.0` released and staged
- [x] Step 1: the vault values
- [x] Step 2: the role, the agent answering
- [x] Step 3: the kit enrolled, the broker sealed
- [x] Step 4: the session key on every Linux host that was up (the three Pis that were off are under Follow-ups)
- [ ] Verification: all eight checks recorded under Outcome
- [ ] The plan's Install and Proof tasks, and ADR-0060's and ADR-0061's To accept lists, updated

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| 2026-12-24 | Prerequisites | The four pull requests merged; `v0.1.0` tagged, built by CI and staged on the Builder, both checksums OK, the core router answering throughout; the settings copied |
| 2026-12-24 | Step 1 | The five values put in the vault by the operator at the terminal; inventory #214 changed only `group_vars/all/vault.yml`, still encrypted |
| 2026-12-24 | Step 2 | `make slack-agent`: the agent `active` and `slack: connected`; the broker enabled, its condition unmet until the kit is enrolled; the operator's settings kept all five keys they held and gained the two hooks and 23 deny rules, which the terminal session picked up |
| 2026-12-24 | Verification 1 | A question answered in its thread from the phone; a reply carried the session on and used the `patch-status` skill and four `deevnet-patch` tools. Another Slack user not tried: no second account |
| 2026-12-24 | Verification 2, in part | Approve then auto switched the thread to auto mode (🤖), and `manual` back; Deny with a reason stopped Claude, which received the reason (seen in the transcript), and without one stopped it the same way |
| 2026-12-24 | Step 3 | The four credentials sealed to the TPM at the terminal, each root:root 0600 in the 0700 credstore; the broker started (`v0.1.1`, `serving; a session is sealed`) and `status` answered `sealed`. Its second check, a copy failing to decrypt on another machine, is not yet run |
| 2026-12-24 | Step 4 | The public half set by inventory #216 (replacing #215's, below); `make session-key` changed 14 hosts and found the three Pis that were off (`dv00rpi001p02`, `dv02rpi001p01`, `dv02rpi003p02`) unreachable. Checked over SSH on all 14: the key once in `a_autoprov`'s `authorized_keys`, beside the key it had |
| 2026-12-24 | Verification 4, in part | The repository guard let an approved `echo >> README.md` into `deevnet-docs` on a branch the thread did not make (below); after `v0.1.1`, the same request in a new thread was refused before any prompt, naming the repository and its branch |
| 2026-12-26 | Step 2, again | `v0.2.0` tagged, built by CI and staged, both checksums OK; `make slack-agent` run from deevnet.builder #93's branch: the agent connected, the broker `sealed`, and the operator's settings gained two hooks and changed in nothing else. It fixes the broker refusing its own playbooks (below) and adds `take over` |

### Departures from the plan

- **The broker refused the vault password to its own playbooks, so no work session was usable.** Found 2026-12-25 from the phone: the code was accepted, then `make bao-status` failed. Fedora starts `ansible-playbook` as `python3 -P`, and the broker looked for its name one argument too early. Fixed in deevnet-slack-agent #16, installed with `v0.2.0` 2026-12-26; Verification 5 to 7 still to run.
- **The repository guard missed shell writes, so `v0.1.1` was released mid-change.** An approved `echo >> README.md` went into `deevnet-docs` while it was on a branch the thread had not made: the guard read a shell command only for its git commands. The line was restored, the guard taught to read redirections and the plain file-writing commands (deevnet-slack-agent #14), and `v0.1.1` released, staged and installed (deevnet.builder #89) before the test was run again.
- **The kit took more than one pass.** The first session key's seal did not complete, and the line after it destroyed the private half, so a new key was made and sealed, with the seal checked before anything was destroyed. Its public half replaced the first in the inventory (#216) before any host had that one. The unseal share was sealed again for the same reason. Each credential came out 0644, readable by nobody else only because of the folder's 0700: they were set to 0600, the role now keeps them so (deevnet.builder #91), and the runbook enrolls under `umask 077` (#686). The role also installs `qrencode`, which the runbook uses to draw the authenticator code (deevnet.builder #90, #685).
- **A Claude reply does not repeat the deny reason.** Claude receives it and stops, which the owner judged enough (2026-12-24); the deny message is unchanged.

## Follow-ups

- [ ] The three Pis that were off (`dv00rpi001p02`, `dv02rpi001p01`, `dv02rpi003p02`): `make session-key` when each is next up, and check its `authorized_keys`
- [ ] New hosts get the session key from their build: the Pi image (and the other images that take `a_autoprov`'s key from the artifact server) carry it, so a host built after today can be reached from a work session before `make session-key` first runs on it
- [ ] Step 3's second check: a copy of `vault-password` fails to decrypt on another machine
- [ ] ADR-0060 and ADR-0061 accepted once their lists are done
