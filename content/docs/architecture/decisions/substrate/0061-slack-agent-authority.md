---
title: "ADR-0061: The Slack Agent's Authority"
weight: -61
---

# ADR-0061: The Slack Agent Acts as the Operator, Only on Steps the Operator Approves, and Never Merges, Reads a Secret or Posts One

|  |  |
|--|--|
| **Status** | Proposed |
| **Date** | 2026-12-23 |
| **Scope** | What Claude may do when the operator works with it from Slack: whose authority it runs with, which steps it takes alone, which it asks about, which it never takes, and what it may post to Slack. Not how a work session's secrets are held and released ([ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/)) |
| **Related** | [Slack Agent proposal](/docs/architecture/proposals/slack-agent/), [roadmap item](/docs/roadmap/infrastructure/substrate/slack-agent/) and [plan](/docs/roadmap/infrastructure/substrate/slack-agent/plan/); [ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/) (work sessions opened from Slack); [ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) (OpenBao sealed outside work sessions); the [OpenBao keys runbook](/docs/runbook/substrate/building-recovery/openbao-keys/) |

---

## Context

**The Slack Agent lets the operator work with Claude Code from a phone.** It is a service on the
Builder, `deevnet-slack-agent`, that runs the unmodified Claude Code CLI (`claude -p`) on the
operator's subscription. A Slack thread is a Claude Code session. At the terminal the operator sees
every step as it happens. In Slack they see a thread on a small screen, often some time later.

**Claude at the terminal already has the operator's authority.** It runs as the operator, with the
operator's settings, MCP servers, skills and memory, in `/srv/dvnt`. The operator account
administers the Builder and can become root on it
([ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/) §3), and its
GitHub token can merge pull requests.

**Slack keeps a channel's history on its own servers.** Whatever the agent posts stays there,
outside the substrate, for as long as the workspace keeps it. The workspace is the operator's own
and private, and only they use it.

**Some of the operator's rules are kept by habit at the terminal.** The operator merges every pull
request; Claude never merges one. A secret never enters Claude's context, since a share once
reached a session transcript (CHG-0053). Those rules need to hold from a phone without the operator
watching each step.

## Options considered

Whose authority a Slack session runs with:

| Option | For | Against |
|---|---|---|
| **The operator's, as at the terminal** | The same tools, repositories, memory and skills; nothing new to maintain | Nothing in the operating system stops it doing what the operator could |
| A separate user with its own GitHub token | A wall against Slack sessions | Its own SSH and GitHub access to keep; Slack sessions differ from the terminal's; the terminal's Claude still has the operator's authority |

How the rules that must hold are enforced:

| Option | For | Against |
|---|---|---|
| **In code, before any prompt is posted, in every permission mode** | Holds even when the operator taps Approve on a small screen, and in auto mode | A pattern can miss a form of a command not foreseen |
| Left to the operator's approval | Nothing to build | One wrong tap merges a pull request or prints a secret |
| Left to Claude's instructions | Nothing to build | An instruction is not a rule |

## Decision

### 1. It runs as the operator, for the operator only

**A Slack session is a Claude Code session of the operator's**, as at the terminal: the operator's
user on the Builder, their settings, MCP servers, skills and memory, in `/srv/dvnt`, on their
subscription. The agent answers only the operator's Slack user, in one private channel that its bot
is invited to; a message from anyone else is ignored. It serves no tenant.

**It leaves the terminal's work alone.** A Slack turn does not start while a terminal Claude Code
session is running. A Slack session does not edit, commit or change branch in a repository that has
uncommitted changes or is on a branch it did not make, and says which repository and why. It may move
a clean one to `main` or to a new branch.

**The operator hands that work over by posting `take over`.** The thread then carries on a copy of
the terminal's session, with the repositories as they stand, until the next prompt at the terminal
takes the work back. Only the operator's message does this, never Claude, and it changes nothing
about what is approved or refused.

### 2. A step the settings do not allow is put to the operator

**Claude takes alone only the steps the operator's permission settings already allow.** Every other
step is posted to the thread, with the tool and the command or file it would touch, and three
buttons:

- **Approve** runs the one step.
- **Approve then auto** runs it and puts the rest of the thread in Claude Code's auto mode, where
  the CLI's classifier lets routine steps run and asks about the rest. Posting `manual` in the
  thread takes it back, and a new thread starts in manual.
- **Deny**, with an optional reason, stops Claude: it does not retry the step or work round it,
  says where it got to, and ends its turn.

**A prompt waits until it is answered.** Nothing is approved by waiting.

**Becoming root is always put to the operator**, in every mode, auto included: `sudo`, `su`,
`pkexec`, `doas` and `run0`.

### 3. Some steps are refused, even when approved

**These are refused in code, before any prompt is posted, in every permission mode**, by a hook
that runs before every tool call and by Claude Code's deny rules at user scope:

- **Merging a pull request**, by `gh pr merge`, by the GitHub API, or by any tool that merges. The
  operator merges.
- **Reading, decrypting or printing a vault or shares file**: `vault*.yml`, `.openbao/`, shares and
  init files, and `ansible-vault view`, `decrypt`, `edit` and `rekey`.
- **Touching the work-session kit**: the broker's sealed files and credentials, `systemd-creds`,
  the vault-password script outside Ansible, and the broker's commands that release or enroll it
  ([ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/) §3).

**A refused step is not offered to the operator.** The thread is told what was refused, and Claude
ends its turn.

### 4. A change still needs a change record

**Approving a step is not approving a change.** A change to the substrate is made under a change
record from Slack as from the terminal. The approval gate decides whether one step runs; the change
record decides whether the work happens at all.

### 5. Nothing secret is posted to Slack

**The thread carries Claude's answers, the steps it asks about, and short notices.** Substrate detail
may be posted: host names, addresses, logs, command output and diffs, since the workspace is the
operator's own.

**A secret is never posted**: no key, token, password, share, authenticator code or vault content.

- **The authenticator code and a deny reason are typed into Slack forms**, never into the channel,
  so they stay out of its history.
- **A step that would read a secret is refused** (§3) before its output exists.
- **A work session's transcript is checked for the kit after every turn that used one, and when the
  session ends.** The session broker searches it and answers only which secret it found and how
  many times. A find is posted as 🚨, naming the secret, with the instruction to rotate it at the
  terminal and delete the transcript.

**Slack's history is not a record of the work.** The change records, the repositories and the
transcripts on the Builder are.

## Consequences

**From a phone the operator can do what Claude does for them at the terminal**, approving each step
the settings do not allow, without a merge or a secret depending on a careful tap.

**The rules are as good as their patterns.** A command written in a form the patterns do not
recognise passes to the approval gate, and in auto mode to the classifier. Each pattern is tested,
and one found missing is added.

**The operator account keeps its authority.** Nothing here stops a process running as the operator
from doing what the operator can (ADR-0060 §3). This record narrows what Claude does; it does not
build a wall.

**Slack holds the substrate's detail.** Host names, addresses and logs posted to a thread stay in
Slack's history. A secret that reached a thread despite the rules above is treated as exposed and
rotated.

## To accept

**This record is accepted when every item below is done.**

- [x] The Slack Agent installed on the Builder by `ansible-collection-deevnet.builder`, with the hooks and deny rules at user scope, under a change record
- [ ] From the phone: a question answered in its thread; a message from another Slack user ignored
- [ ] Approve, Approve then auto, `manual`, and Deny with and without a reason, each tested from the phone; a prompt answered after more than 30 minutes
- [ ] A merge, a vault read and a kit read refused after Approve and in auto mode; `sudo` put to the operator in auto mode
- [ ] A Slack turn refused while a terminal session runs; a dirty repository left alone
- [ ] The transcript check finding a planted fake secret, without posting it
