---
title: "Slack Agent"
---

# Proposal: A Slack Agent for Claude Code

| | |
|---|---|
| **Status** | Accepted 2026-12-23, not built: [Slack Agent](/docs/roadmap/infrastructure/substrate/slack-agent/). In planning the same day, the Claude Agent SDK gave way to the unmodified Claude Code CLI on the operator's subscription, because Anthropic's terms allow the SDK only with an API key, and an approval waits until it is answered instead of being denied after a set time; see the [plan](/docs/roadmap/infrastructure/substrate/slack-agent/plan/) |
| **Date** | 2026-12-23 |
| **Where** | A small service on the Claude Agent SDK, in a repository of its own, installed by a role in `ansible-collection-deevnet.builder`; runs on the Builder as the operator and connects to Slack outbound |
| **Would extend** | [Workstation role](/docs/platforms/management-plane/builder-node/workstation-role/), [CHG-0089](/docs/changes/2026/0089-patch-tools-for-claude/), [ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/), [ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) (would amend §1), the [OpenBao keys runbook](/docs/runbook/substrate/building-recovery/openbao-keys/), the [Substrate Job Runner](/docs/architecture/proposals/substrate-job-runner/) proposal |

The operator works with Claude Code at a terminal on the Builder. This proposal adds a **Slack
Agent**: a Slack app, running on the Builder, through which the operator holds the same
conversations from a phone. A Slack thread is a Claude Code session. Claude answers in the thread,
and when it wants to take a step the permission settings don't already allow, it asks in the thread
with Approve and Deny buttons. Its customer is the operator, away from the terminal.

## Why

**Everything Claude can do for the substrate needs someone sitting at the Builder.**

- **Questions wait for the terminal.** "What needs patching?", "did last night's backup run?" and
  "what's left on CHG-0123?" all have answers on the Builder, through the `deevnet-patch` tools,
  the repositories and the logs. None of them can be asked from anywhere else.
- **A session stops when the operator walks away.** Claude Code asks before risky steps, and that
  prompt only shows in the terminal. Work that needs one more approval sits until the operator
  returns.
- **Work sessions open only at the terminal.** Opening OpenBao takes the vault password and one of
  the operator's shares, both typed. So tenant work, certificate renewal and API deploys wait for
  the operator to sit down, and the easy way round that is to leave OpenBao open and the vault
  decrypted. That is worse than any design here.
- **Alerts can't be answered.** ntfy pushes a finding to the phone, and the only way to follow it up
  is to go back to the terminal.
- **The Builder can't be reached from outside.** It gets to the internet over the edge Wi-Fi and has
  no inbound path, so nothing can call into it. Whatever is built must connect outbound.

## What it is

**One service that joins a Slack thread to a Claude Code session on the Builder.**

- **A thread is a session.** A message in the agent's channel starts a session. Replies in its
  thread carry it on, resumed by its session ID. Claude's answer comes back in the thread.
- **It is Claude Code, not a second assistant.** The service is built on the Claude Agent SDK. Each
  session gets the operator's settings, MCP servers (`deevnet-patch` among them), skills and
  repositories, so it knows what the terminal knows.
- **It runs as the operator.** It uses the same SSH keys, `gh` login and working directories as the
  terminal, so a session started in Slack can do what one started at the keyboard can, and nothing
  more.
- **A step that isn't allowed asks first.** Whatever the permission settings already allow runs.
  Anything else is posted to the thread as the command or edit Claude wants to make, with Approve
  and Deny buttons, and the session waits for an answer.
- **A work session can be opened from Slack, and Claude never sees its secrets.** Claude asks for one
  with an `open_work_session` tool. The operator approves it with a six-digit code from an
  authenticator app. The service, which is plain code and not the model, then releases the vault
  password and one share from the Builder's TPM, runs `bao-open` with them, and gives Ansible the
  vault password through a vault-password script. Claude gets back only "open" or "sealed".
- **A work session closes itself.** After four hours, when the operator presses End, or when the
  thread ends, the service runs `bao-close` and clears the secrets from memory. The operator can
  extend a session from Slack, with a fresh code.
- **Some things are refused even with approval.** The service denies them in code, before any prompt
  is posted: merging a pull request, and Claude reading, decrypting or printing a vault file or a
  shares file. Secrets reach tools only through the service, as the runbook already requires of an
  agent's session.
- **It answers only the operator.** Messages from any other Slack user are ignored.
- **It connects out.** It uses Slack's Socket Mode, a WebSocket the Builder opens, so it needs no
  public endpoint and nothing new in the firewall.
- **It is installed like everything else.** A role in the builder collection puts it on the Builder
  as a systemd user service. The Slack tokens come from the inventory vault.

## What it is not

**It is a way to reach Claude. It does not change what Claude may do.**

- **It does not put secrets in Slack or in Claude's context.** No share or vault password is typed
  into Slack or posted there. Slack only ever sees a six-digit code that stops working after 30
  seconds.
- **It does not keep OpenBao open.** It still starts sealed and is open only for a work session
  ([ADR-0042](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) §2).
  What changes is where a session can be opened from.
- **It does not replace ntfy.** ntfy stays the pager, and vmalert keeps reporting a dead Builder
  through it. If the Builder is down, so is the Slack Agent.
- **It does not replace the change process.** A change made from Slack still needs its change record,
  and is run and recorded as it would be at the terminal.
- **It is not the Substrate Job Runner.** The runner runs scheduled checks. The Slack Agent runs
  conversations. In v2 the agent reads what the runner found.
- **It is not a tenant service.** It talks to the operator about the factory. It is not offered to
  tenants and runs on no tenant VM.

## The MVP

**Ask Claude a question from the phone, and approve what it wants to do next.**

- The service on the Agent SDK: one channel, one thread per session, sessions resumed by ID.
- Answers posted to the thread as they arrive, so a long answer shows progress.
- Approve and Deny buttons for every step the permission settings don't allow. A prompt left
  unanswered is denied after a set time.
- Work sessions opened from Slack: the vault password and one share sealed to the Builder's TPM,
  released on an authenticator code, closed after four hours.
- Merges, and Claude reading vault or shares files, denied in code.
- Only the operator's Slack user is answered.
- The builder role that installs it, its tokens from the vault, and a runbook page.

On the first day, away from the Builder, the operator asks in the channel "what needs patching?"
and gets the `patch-status` answer in the thread. Then they ask Claude to open the change record for
the first item, approve the branch, commit and push when asked, and get the pull request link back. Later that week, from the van, they ask Claude to renew a tenant's certificates. Claude asks
for a work session, the operator types a code, and the session closes itself when the work is done.

## Versions

**Each version lets the operator do one more thing from Slack.**

- **v1, the MVP:** threads as sessions, answers in the thread, approval buttons, work sessions opened
  from Slack, the hard refusals, installed by the builder role.
- **v2, alerts and long tasks:** findings from the Job Runner and the health watcher are posted to a
  channel, and asking about one in its thread starts a session that already holds that finding. A
  task the operator starts and leaves posts its result to the thread when it is done.
- **Later:** scheduled Claude runs that post a morning summary; more than one session at a time, each
  in its own git worktree; files and screenshots sent into a session; a session handed between Slack
  and the terminal.

## Open questions

- **Does holding unseal material on the Builder cost more than it saves?** ADR-0042 §1 keeps every
  share off the kit, and keeps any share off a machine that holds the vault password. This proposal
  puts both on the Builder, sealed to its TPM. A copied disk still opens nothing, and a taken-over
  Slack account gets no further than a code prompt. A Builder taken over while it runs could open
  OpenBao itself. Today it can already capture the vault password when it is typed, but it has to
  wait for that. An ADR amending ADR-0042 §1 and its failure table settles this before v1 is
  planned. The other option is to leave OpenBao open, and that is the one this proposal is meant to
  rule out.
- **Where is the authenticator secret held, and what if the phone is lost?** It is sealed to the
  TPM beside the rest. A lost phone means a new secret enrolled at the terminal. Decided with the
  ADR.
- **Which account does the Agent SDK use, and is it allowed?** It can use an API key or the
  operator's Claude login. Check Anthropic's terms for the SDK and decide which it bills to. Found
  out before v1 is planned.
- **What does a Slack session do to a working tree the terminal is using?** Both run as the operator
  in the same `/srv/dvnt` checkouts. v1 may refuse to start a session while the terminal has one
  open, or give each session its own worktree. Decided when v1 is designed.
- **How long does an approval wait, and what does a denial tell Claude?** A timeout that is too short
  wastes a session, and one that is too long leaves it running. Decided when v1 is designed.
- **Are the hard refusals enough?** v1 refuses merges and vault reads. Other irreversible steps, such
  as destroying a VM or rebooting the core router, are put to the operator like any other. Revisited
  after v1 has been used.
- **What may be posted to Slack?** The workspace is the operator's alone, so substrate detail
  (hostnames, findings, diffs) is fine there and secrets never are. Slack keeps the history on its
  servers, which the factory hasn't done with any of its data before. An ADR when v1 is planned, with
  the authority the agent runs with: the operator's user, the approval gate and the refusals.
- **What is the repository called?** A new repository beside `deevnet-log-bridge` and
  `deevnet-ntp-appliance`, such as `deevnet-slack-agent`. Named when v1 is planned.
