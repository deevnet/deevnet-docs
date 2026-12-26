---
title: "ADR-0060: Work Sessions Opened From Slack"
weight: -60
---

# ADR-0060: The Build Server Holds a Sealed Work-Session Kit, Released Only on an Authenticator Code for a Session That Closes Itself

|  |  |
|--|--|
| **Status** | Proposed |
| **Date** | 2026-12-23 |
| **Scope** | How a work session is opened away from the terminal: what the Builder holds for it, how that is released and taken back, and what stops Claude from handling it. Not how OpenBao is sealed and rebuilt ([ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) §2–§4, unchanged), and not the Slack Agent's other behavior (its [plan](/docs/roadmap/infrastructure/substrate/slack-agent/plan/)) |
| **Amends** | [ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) §1 (no unseal material on the kit; no machine holds the vault password and another share) and §5 (what each failure costs), once accepted; the [OpenBao keys runbook](/docs/runbook/substrate/building-recovery/openbao-keys/)'s rule on agent sessions |
| **Related** | [ADR-0061](/docs/architecture/decisions/substrate/0061-slack-agent-authority/) (the Slack Agent's authority); [Slack Agent proposal](/docs/architecture/proposals/slack-agent/) and [roadmap item](/docs/roadmap/infrastructure/substrate/slack-agent/); [ADR-0016](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/) (substrate secrets in OpenBao); [ADR-0057](/docs/architecture/decisions/tenant-model/0057-factory-maintains-first-party-tenants/) (the maintenance key, left out here) |

---

## Context

**A work session opens only at the Builder's terminal today.** The operator types the vault
password, which opens the vault's unseal share, and one of their own two shares
([ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) §1–§2).
Ansible asks for the vault password the same way. The SSH keys that reach the hosts are forwarded
from the operator's laptop, so none is stored on the Builder. Nothing that opens OpenBao, the vault
or a host is kept on the kit.

**The Slack Agent lets the operator work with Claude Code from a phone.** It runs on the Builder as
the operator, and a step the settings do not allow is put to the operator in Slack. Tenant work,
certificate renewal and API deploys need a work session, so from Slack they would wait for the
terminal, and the easy way round that, leaving OpenBao open and the vault decrypted, is worse than
anything below.

**A secret must never reach Claude's context.** A share reached a session transcript once, during
[CHG-0053](/docs/changes/2026/0053-openbao-shamir-seal/), and the shares were rotated. The runbook
has since said never to decrypt the vault or open a shares file inside an agent's session.

**The operator account administers the Builder and can become root on it.** Claude runs as the
operator, at the terminal and from Slack, so nothing on the Builder is out of Claude's reach by the
operating system alone.

## Options considered

Where a work session opened from Slack gets its secrets:

| Option | For | Against |
|---|---|---|
| **Held on the Builder, sealed to its TPM, released on an authenticator code** | Nothing secret passes through Slack; a copied disk opens nothing; a taken-over Slack account stops at the code | The kit is on the machine Claude runs on |
| Typed into a Slack form each time | Nothing kept on the Builder | Slack sees the vault password, and an exposed vault password means replacing every key (ADR-0042 §5) |
| One share on the Builder, the other typed into Slack | Neither place alone opens OpenBao | Covers unsealing only: playbooks still need the vault password |
| Nothing stored; work sessions stay at the terminal | ADR-0042 unchanged | Pushes the operator to leave OpenBao open |

What stands between Claude and the kit:

| Option | For | Against |
|---|---|---|
| **Claude's settings and the approval gate** | Slack sessions stay the same as the terminal's; v1 as planned | Not a wall: a misused operator account, or a Claude that gets round its rules, can read the kit |
| Slack sessions as a separate user with no `sudo` | A real wall against Slack sessions | Its own SSH and GitHub access; Slack sessions differ from the terminal; the terminal's Claude is still root |
| The operator account loses its root access | A wall against every Claude session | Changes the operator's daily work on the Builder |

How a Slack work session reaches the hosts:

| Option | For | Against |
|---|---|---|
| **A key of its own, released with the rest for the session** | Hosts reachable from Slack; no key usable outside a session | One more authorized key on every host |
| The laptop's forwarded agent, when connected | No key on the Builder | No host work with the laptop closed, which is the case Slack is for |
| A key stored in the clear | Simple | A key on the Builder at all times |

## Decision

### 1. A broker on the Builder holds the work-session kit

**A small system service on the Builder, the session broker, holds four things, each sealed to the
Builder's TPM with systemd-creds and loaded only into the broker:** the vault password; a copy of
the operator's unseal share 2; an SSH key for `a_autoprov` used for nothing else; and the secret
of the operator's authenticator app. Share 3 stays the operator's alone, held apart as before. The
operator keeps their own copies of the vault password and share 2: the broker's are copies, and
losing them loses nothing.

**The kit is put there at the terminal, never in an agent's session.** Enrolling it, and enrolling
again after a rotation, is done by the operator by hand.

### 2. It releases the kit only on an authenticator code, for a session that closes itself

**A work session opens when the operator types a six-digit code from their authenticator app**
(TOTP), passed to the broker by the Slack Agent. Each code works once. Five wrong codes in a row
lock the broker until it is reset at the terminal.

**On a good code the broker opens the session:**

- it unseals OpenBao with the vault's share, read with the vault password, and share 2, as
  `bao-open` does;
- it gives Ansible the vault password through a vault-password script that asks the broker over a
  socket only the operator's user can open;
- it loads the host key into an SSH agent of its own, with a lifetime no longer than the session,
  whose socket only the operator's user can open.

**The session closes after four hours, or when the operator presses End.** A Slack thread has no
end of its own, so End is how a thread closes its session, and one left open closes at its limit.
The broker then restarts OpenBao so that it comes back sealed, removes the key from its agent, and
forgets the vault password. A fresh code extends a session. The broker closes only a session it
opened.

### 3. Claude never handles the kit, and the gate is the boundary

**Claude asks for a session; it never touches what opens one.** Claude calls a tool that asks the
broker to open or close a session, and is told only "open" or "sealed". The vault password reaches
Ansible and the key reaches SSH without passing through Claude.

**The operating system does not wall the broker off from the operator account, so Claude's
settings and the approval gate do.** At user scope, so in every session and every permission mode,
Claude Code denies reading the broker's sealed files and credentials, calling `systemd-creds`, and
running the vault-password script except as Ansible's. In a Slack session every `sudo` is put to the
operator. The broker serves the vault password only to a caller that is an Ansible process. None of
this stops a determined process running as the operator. That is written here so the cost is
plain.

**A Slack thread the operator puts in auto mode has a classifier in place of most approvals.** The
operator can approve a step and switch the rest of its thread to Claude Code's auto mode (decided
2026-12-23), also while a work session is open. The deny rules above are at user scope, so they hold
in auto mode; the Slack Agent's refusals run as a hook before every tool call, in every mode; and
the classifier decides which other steps are put to the operator. Posting `manual` in the thread
brings every step back to the operator.

### 4. The terminal works as it does today

**At the terminal the operator still types the vault password and a share, and uses the laptop's
forwarded keys.** A work session opened from Slack and one opened at the terminal leave OpenBao in
the same state. A Slack session does not start while a terminal Claude Code session is running (the
Slack Agent's lock), unless the operator has posted `take over` to carry that session on in Slack.

### 5. Tenant maintenance stays at the terminal

**The kit holds no factory maintenance key**
([ADR-0057](/docs/architecture/decisions/tenant-model/0057-factory-maintains-first-party-tenants/)).
A first-party tenant's machines are reached only from the terminal, with the laptop's key.

### 6. What each failure costs, amending ADR-0042 §5

| Event | Cost |
|---|---|
| **The Builder's disk copied, or a disk taken out** | None: the kit is sealed to the Builder's TPM |
| **The Builder taken over while running, or taken whole** | The kit: the vault password (every key in the vault replaced, per ADR-0042 §5), share 2 (the shares rotated) and the session key (removed from every host). Before this record a taken-over Builder got the vault password only when it was next typed |
| **The operator's Slack account taken over** | None: it can ask for a code, not open a session |
| **The authenticator phone lost** | None while Slack is safe; the secret is enrolled again at the terminal |
| **A code seen in Slack** | None: it works once and expires in 30 seconds |
| **The Slack Agent dies during a session** | None beyond the session: the broker closes it at its time limit |
| **The Builder's TPM or mainboard replaced** | The kit cannot be read; it is enrolled again at the terminal from the operator's copies |

The other rows of ADR-0042 §5 stand, except that "No unseal material on the kit" no longer holds
for the Builder.

## Consequences

**ADR-0042 §1's rule changes for the Builder.** No unseal material on the kit, and no machine
holding the vault password and another share, now hold everywhere but the broker's sealed kit.

**Every rotation includes the kit.** Rotating the shares (`bao-rotate-shares`) or the vault
password means enrolling the broker again. The runbook's procedures gain that step.

**Every host gains one authorized key for `a_autoprov`**, the session key, delivered from the
inventory like the others and removed the same way.

**The runbook's rule on agent sessions is amended**: secrets still never enter an agent's session,
and the broker is the one path by which they reach a tool.

**ADR-0042 keeps its status.** It gains a link to this record, which amends §1 and §5 once accepted.

## Open questions

- **Bind the kit to the Builder's boot state?** Sealing to measured boot (TPM PCRs) would keep the
  kit closed if the Builder were started from other media. It needs measured boot set up first.
  Decided when the broker is built.

## To accept

**This record is accepted when every item below is done.**

- [x] The broker built and installed by `ansible-collection-deevnet.builder`, its kit sealed to the TPM and enrolled at the terminal, under a change record
- [ ] Claude Code's deny rules in place at user scope, tested in a terminal session in auto mode and in a Slack session
- [ ] A work session opened from Slack with a code: OpenBao opens, a playbook that needs the vault and SSH runs, and when the session closes OpenBao is sealed and the key is gone from the agent
- [ ] Five wrong codes lock the broker; a used code is refused
- [ ] The sealed kit copied to another machine opens nothing
- [x] The OpenBao keys runbook amended, including the rotations, and ADR-0042 linked to this record
