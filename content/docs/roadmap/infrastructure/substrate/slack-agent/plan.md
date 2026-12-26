---
title: "Slack Agent: Project Plan"
linkTitle: "Project Plan"
weight: 1
tasks_completed: 24
tasks_in_progress: 5
tasks_planned: 1
---

# Slack Agent: Project Plan

A Slack app on the Builder, `deevnet-slack-agent`, that drives the unmodified Claude Code CLI
(`claude -p`) on the operator's Claude subscription. Through it the operator holds Claude Code sessions from a phone, approves their steps, and opens OpenBao work
sessions. It was shaped in the [Slack Agent proposal](/docs/architecture/proposals/slack-agent/),
whose design this plan builds, with one change: the proposal built on the Claude Agent SDK, which
Anthropic's terms do not allow on a subscription login (found 2026-12-23, below).

**Roadmap item:** [Slack Agent](/docs/roadmap/infrastructure/substrate/slack-agent/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

**The operator can do from a phone what they do with Claude Code at the terminal, with each risky
step approved and no secret in Slack or in Claude's context.**

**In Scope**
- A Socket Mode Slack app on the Builder, running as the operator, answering only the operator's Slack user
- The unmodified Claude Code CLI run headless (`claude -p`, stream-json in and out), authenticated with a `claude setup-token` token on the operator's subscription
- A thread is a session: the operator's settings, MCP servers and skills, resumed by session ID
- Approve and Deny buttons for every step the permission settings do not allow, waiting until answered
- Refused in code, even with approval: merging a pull request, and Claude reading, decrypting or printing a vault or shares file
- OpenBao work sessions opened from Slack: the vault password and one share sealed to the Builder's TPM, released on an authenticator code, closed after four hours
- A role in `ansible-collection-deevnet.builder` that installs it from a tagged release

**Out of Scope**
- Secrets typed into or posted to Slack
- Replacing ntfy, which stays the pager and reports a dead Builder
- Changes without a change record
- Tenants: it serves the operator only
- Scheduled checks, which are the [Substrate Job Runner](/docs/architecture/proposals/substrate-job-runner/)'s

---

## Versions

### v1, ask and approve (current)

The operator works with Claude Code from Slack, approving its steps and opening work sessions,
away from the terminal.

**Done when:**

- [ ] An ADR is accepted that lets the Builder hold the vault password and one OpenBao share, sealed to its TPM and released only on an authenticator code, amending ADR-0042 §1 and its failure table. {{< added "2026-12-23" >}}
- [ ] From the phone, a question in the agent's channel gets a Claude Code answer in its thread, using the `deevnet-patch` tools; a reply in the thread carries the same session on; a message from any other Slack user is ignored. {{< added "2026-12-23" >}}
- [ ] A step the permission settings do not allow is put to the operator with Approve, Approve then auto, and Deny; Deny, with or without a reason, stops Claude, which says where it got to and ends its turn; Approve then auto runs the rest of the thread in Claude Code's auto mode until the operator posts `manual`; a prompt left unanswered for over half an hour can still be answered; a merge, and Claude reading a vault or shares file, are refused even after Approve and in auto mode. Each case is tested. {{< added "2026-12-23" >}}
- [ ] A work session opened from Slack with an authenticator code opens OpenBao, and a playbook that needs the vault runs in it; the session's transcript holds no secret, checked by the service without printing one; the session closes itself when its time runs out, tested with a short limit. {{< added "2026-12-23" >}}
- [ ] A role in `ansible-collection-deevnet.builder` installs it from a tagged `deevnet-slack-agent` release, with its Slack tokens from the inventory vault, under a change record; a runbook page says how to use it. {{< added "2026-12-23" >}}

Frozen 2026-12-23. A new idea goes to v2 or Later; changing a point is the owner's call, noted here
with its date.

**Changed 2026-12-23 (owner): an unanswered prompt waits instead of being denied.** The third point
said Deny and an unanswered prompt both stop a step. The owner chose that an approval waits until it
is answered, since the CLI allows an MCP call about 28 hours and nothing is held open meanwhile (a
work session still closes at its time limit), and that a deny stops Claude rather than only the one
step. The point now tests both.

**Changed 2026-12-23 (owner): Approve then auto.** Approving every small step from a phone is too
much. A third choice approves the step and runs the rest of the thread in Claude Code's auto mode,
where its classifier lets routine steps run and asks about the rest; posting `manual` takes the
thread back, and a new thread starts in manual. It is allowed while a work session is open. The
refusals stay in force in auto mode, as a hook that runs before every tool call in every mode. The
third point now includes it.

**Not in v1:** alerts posted to Slack and long tasks that report back (v2); scheduled runs, more
than one session at a time and files sent into a session (Later); handing a session between Slack and
the terminal (v2).

### v2, alerts and long tasks (next)

Findings from the Job Runner and the health watcher are posted to a channel, and asking about one in
its thread starts a session that already holds that finding. A task the operator starts and leaves
posts its result to the thread when it is done. Its definition of done is written when it becomes
current.

**Pulled forward 2026-12-26 (owner): the terminal's work carries on in Slack.** Stepping away meant
closing the session, tidying branches and saving notes first. It moves here from Later, and is
built ahead of the rest of v2:

- 🔄 `take over` in a thread carries on the terminal's session with the repositories as they stand, and the next prompt at the terminal takes the work back {{< added "2026-12-23" >}} Installed 2026-12-26 with `v0.2.0` (deevnet-slack-agent #17, deevnet.builder #93); still to be tried from the phone.

### Later

- Scheduled Claude runs that post a morning summary {{< added "2026-12-23" >}}
- More than one session at a time, each in its own git worktree {{< added "2026-12-23" >}}
- Files and screenshots sent into a session {{< added "2026-12-23" >}}

---

## v1: Found Out First ✅

- ✅ The Builder has a TPM2 that systemd-creds can seal to (`systemd-analyze has-tpm2`: yes, 2026-12-23) {{< added "2026-12-23" >}}
- ✅ Which account it uses, and whether Anthropic's terms allow it {{< added "2026-12-23" >}} Found 2026-12-23: the Agent SDK must use an API key, because Anthropic does not allow agents built on it to use a claude.ai login without its approval ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview), [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance#authentication-and-credential-use)). A subscription is for ordinary use of the unmodified Claude Code binary, and `claude setup-token` makes a one-year token for scripts ([Authentication](https://code.claude.com/docs/en/authentication#generate-a-long-lived-token)). The owner chose the subscription: the service drives `claude -p` with that token instead of the SDK, which the terms do not name for a front end like this one. Not `--bare`, which ignores the token.
- ✅ The Slack app: Socket Mode, the scopes it needs, and the channel it answers in, in the operator's existing workspace {{< added "2026-12-23" >}} Scopes and setup settled 2026-12-23 (below). Created 2026-12-23 in the operator's private workspace from the manifest, installed, and its bot invited to a private channel; the tokens are held by the operator until the builder role puts them in the vault.
- ✅ What a Slack session does while the terminal uses the same `/srv/dvnt` checkouts {{< added "2026-12-23" >}} Decided 2026-12-23 (owner): it works in `/srv/dvnt` itself, under a lock, not in a second tree or worktrees. It will not start while a terminal Claude Code session is running. It leaves alone any repository that has uncommitted changes, or is on a branch it did not create, and says so in the thread; the operator decides what happens to that work. A terminal session is never blocked, only warned that a Slack session is running. Found alongside: the repositories refer to each other only by sibling paths (`../ansible-inventory-deevnet.mobile`), all Claude Code configuration is at user scope, and Claude's memory is kept per working folder, so `/srv/dvnt` keeps the terminal's memory too.
- ✅ How long an approval waits before it is denied, and what the denial tells Claude {{< added "2026-12-23" >}} Decided 2026-12-23 (owner): it waits until answered. A deny, from the button with an optional reason, tells Claude not to retry the step or work around it, to post where it got to, and to end its turn; the operator carries on by replying in the thread. Found: the prompt tool answers `{"behavior": "allow"}` or `{"behavior": "deny", "message": …}`; the CLI allows an MCP call about 28 hours (`MCP_TOOL_TIMEOUT`), but a call on a stdio server that sends nothing for 30 minutes fails, so the tool sends progress while it waits; no other timeout runs while a permission is pending ([MCP time limits](https://code.claude.com/docs/en/mcp#time-limits-on-mcp-tool-calls), [Errors](https://code.claude.com/docs/en/errors#permission-prompt-tool-returned-an-invalid-result)). The docs do not say whether Claude sees the deny message under `claude -p`, nor that a deny ends the turn; both are tested in the proof.


### The Slack app

**The app uses the fewest permissions that let it read one private channel and answer in it.** It
lives in the operator's own private workspace, which only they use, and is created there from the
manifest below.

| Token | Scope | Why |
|---|---|---|
| App-level (`xapp-…`) | `connections:write` | Socket Mode's outbound connection; nothing in Slack calls into the Builder |
| Bot (`xoxb-…`) | `groups:history` | Messages and thread replies in the private channel the bot is invited to (the `message.groups` event) |
| Bot | `chat:write` | Answers and approval prompts, edited as an answer streams in or a prompt is answered |
| Bot | `reactions:write` | Optional: a mark on the operator's message when a session picks it up |

**Interactivity is on, for the buttons and the forms.** With Socket Mode it needs no request URL,
and opening a form needs no scope. The deny reason and the authenticator code are typed into forms,
not channel messages, so a code never stays in the channel's history.

**Left out on purpose:** public channels, direct messages, `users:read`, `chat:write.public` and
files (files sent into a session are in Later). The bot sees only the channel it is invited to, and
answers only the operator's user ID, which needs no scope to check.

```yaml
display_information:
  name: Deevnet Agent
features:
  bot_user:
    display_name: deevnet-agent
    always_online: false
oauth_config:
  scopes:
    bot:
      - groups:history
      - chat:write
      - reactions:write
settings:
  event_subscriptions:
    bot_events:
      - message.groups
  interactivity:
    is_enabled: true
  socket_mode_enabled: true
  org_deploy_enabled: false
  token_rotation_enabled: false
```

**To set it up:** create the app from the manifest and install it, which issues the bot token;
create an app-level token with `connections:write`; create a private channel and invite the bot;
note the channel's ID. The operator puts both tokens in the inventory vault at the terminal with
`ansible-vault edit`, never in an agent's session. The name avoids "Claude Code", which Anthropic's
branding rules for agents built on Claude do not allow.

---

## v1: Decisions 🔄

- 🔄 ADR: the Builder holds the vault password and one share, sealed to its TPM, released only on an authenticator code, amending ADR-0042 §1 and its failure table; where the authenticator secret is held and what a lost phone takes {{< added "2026-12-23" >}} Written as [ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/), Proposed 2026-12-23. In writing it the owner chose (2026-12-23): Claude's settings and the approval gate are the boundary, since the operator account can become root; a work session also releases an SSH key of its own for `a_autoprov`, because the operator's host keys are forwarded from the laptop and none is on the Builder; the factory maintenance key stays at the terminal.
- 🔄 ADR: the agent's authority: it runs as the operator, the approval gate, the refusals, and what may be posted to Slack, which keeps its history on its own servers {{< added "2026-12-23" >}} Written as [ADR-0061](/docs/architecture/decisions/substrate/0061-slack-agent-authority/), Proposed 2026-12-23, from what was built: approving a step is not approving a change, and a secret that reaches a thread is treated as exposed.
- ✅ Amend the [OpenBao keys runbook](/docs/runbook/substrate/building-recovery/openbao-keys/)'s rule on agent sessions to name the service as the one path a secret takes to a tool {{< added "2026-12-23" >}} Amended 2026-12-23: the broker is that path, and a rotation of the shares or the vault password includes enrolling its kit again. The rotation procedures gain the step when the broker is installed.

---

## v1: Agent Service ✅

- ✅ Create the `deevnet-slack-agent` repository, with CI that tests it and publishes tagged releases {{< added "2026-12-23" >}} Created 2026-12-23: [deevnet-slack-agent](https://github.com/deevnet/deevnet-slack-agent), Go, public, Apache-2.0; scaffold merged (#1), CI green.
- ✅ Socket Mode connection, one channel, only the operator's Slack user answered {{< added "2026-12-23" >}} Merged 2026-12-23 (deevnet-slack-agent #2); smoke-tested from the phone.
- ✅ A thread is a session: started by a message with `claude -p`, carried on with `--resume <session-id>`, the stream-json output posted to the thread as it arrives {{< added "2026-12-23" >}} Merged 2026-12-23 (#3). Every turn gives `--permission-mode` explicitly, so it never inherits one from the settings.
- ✅ Approve and Deny buttons from a permission-prompt MCP tool (`--permission-prompt-tool`) served by the service: it waits until answered, sending MCP progress so the call is not cut off as idle; Deny opens a form with an optional reason; the deny message tells Claude to stop, post where it got to and end its turn {{< added "2026-12-23" >}} Built 2026-12-23 (#4, onto `main` by #5). Tested against the CLI: an answer after 70 seconds goes through, and Claude sees the deny reason. A deny does not end the CLI's turn by itself, so every later request in the turn is denied without asking. An answer after more than 30 minutes is left for the proof.
- ✅ Approve then auto: a third button that approves the step and switches the turn to auto mode (`setMode` in the prompt tool's answer); the thread's later turns start in auto mode, marked 🤖, until the operator posts `manual` {{< added "2026-12-23" >}} Built 2026-12-23 (#6). Tested against the CLI: after the switch, later steps in the turn were not asked.
- ✅ The refusals in code, before any prompt is posted: `gh pr merge` and merges through the API; any read of a vault or shares file {{< added "2026-12-23" >}} Built 2026-12-23, in the prompt tool (#4) and as a `PreToolUse` hook run on every turn in every mode (#6). Tested against the CLI: the hook blocked a command naming a vault file in auto mode.
- ✅ The session broker (ADR-0060 §1–§2): a system service holding the kit sealed with systemd-creds; it checks the code (each once, five wrong lock it), unseals OpenBao, serves the vault password to Ansible over a socket, loads the session key into its own SSH agent, and closes the session {{< added "2026-12-23" >}} Merged 2026-12-23 (#9): `deevnet-session-broker`, a root service; it runs `make bao-open` as the operator with share 2 passed by `SHARE_COMMAND` (ansible-collection-deevnet.mgmt #180), serves the vault password only to processes under `ansible-playbook`, and its SSH agent refuses to have keys added or removed by clients. Tested with a fake kit.
- ✅ `open_work_session` and `close_work_session` tools that ask the broker, Claude told only "open" or "sealed" {{< added "2026-12-23" >}} Merged 2026-12-23 (#10), as `work_session_open`, `work_session_close` and `work_session_status`, allowed without a prompt. Opening posts Enter code and Not now; the code is typed into a form and goes only to the broker, and an End session button follows. Turns get the vault-password script and the broker's SSH agent for Ansible only, so `git push` keeps the operator's own agent.
- ✅ Claude Code's deny rules at user scope (ADR-0060 §3): the broker's files, `systemd-creds`, and the vault-password script outside Ansible; `sudo` always put to the operator in a Slack session {{< added "2026-12-23" >}} Merged 2026-12-23 (#11): the kit refused in the hook and by deny rules on every turn; `deevnet-slack-agent deny-rules` prints them for the Builder role to merge into the user settings. `sudo`, `su`, `pkexec`, `doas` and `run0` are put to the operator, in auto mode too (tested against the CLI).
- ✅ A work session closes itself after four hours or on End: `bao-close` run and the secrets cleared from memory; extended from Slack with a fresh code {{< added "2026-12-23" >}} Built with the broker and the Slack side (#9, #10): closed at its time limit, tested with a short one, or by the End button; a fresh code extends it. A Slack thread has no end, so End is the thread's way to close it, and a session left open closes at its limit; ADR-0060 §2 says so since 2026-12-24.
- ✅ The terminal lock: a Claude Code `SessionStart` hook at user scope writes a lock with its process ID and `SessionEnd` removes it; a lock whose process has gone is stale and ignored; the service refuses to start a session while one is held, and a terminal session that starts while a Slack session runs is warned in its first lines {{< added "2026-12-23" >}} Merged 2026-12-23 (#7): `deevnet-slack-agent terminal-lock start|end`, installed as user-scope hooks by the Builder role.
- ✅ The repository guard: before an edit, commit or branch change in a repository, the service checks it is clean and on `main` or a branch this session made; otherwise the step is denied and the thread is told which repository and why {{< added "2026-12-23" >}} Merged 2026-12-23 (#8), in the hook. A vault or shares file left uncommitted does not count as a change, since the inventory keeps some.
- ✅ The transcript check: the service searches a session's transcript for the secrets it holds, without printing them {{< added "2026-12-23" >}} Merged 2026-12-23 (#12): the broker searches the transcript and its subagents' for each secret, also escaped or re-wrapped, and answers names and counts only; it runs after every turn that used a work session and on End, and is refused to a caller under Claude, six a minute. `deevnet-session-broker check FILE` runs it at the terminal. Tested with a fake kit.
- ✅ The agent's own tokens: the CLI holds its Claude token in its environment, where a shell command in a turn can see it, so the hook refuses printing the environment and every turn's transcript is searched for the agent's tokens, by name only {{< added "2026-12-24" >}} Merged 2026-12-24 (#13), the owner's choice over the CLI's own environment scrub, which forces a sandbox on every shell command and did not start without socat.

---

## v1: Install 🔄

- ✅ A role in `ansible-collection-deevnet.builder`: the release fetched and checked, a systemd user service for the operator, the Slack tokens from the inventory vault {{< added "2026-12-23" >}} Merged and run 2026-12-24 as `slack_agent` (deevnet.builder #88; `v0.1.1` #89; `qrencode` #90; the kit kept 0600 #91): the broker as a root service that starts once its kit is enrolled, the tokens sealed as the operator's user-scoped systemd credentials, and the hooks and deny rules merged into the operator's settings. Its group and the vault's names are inventory #213.
- ✅ Enrollment at the terminal: the `claude setup-token` token, the vault password, share 2 and the session key sealed with systemd-creds, and the authenticator secret enrolled, never in an agent's session; the token renewed yearly; the share and vault-password rotations enroll again {{< added "2026-12-23" >}} Written in the [runbook page](/docs/runbook/substrate/slack-agent/#enrolling), with prompts that do not echo; done 2026-12-24 in CHG-0130 Step 3, each seal now checked before going on.
- ✅ The session key's public half on every host as an authorized key for `a_autoprov`, from the inventory {{< added "2026-12-23" >}} Nothing kept authorized keys on existing hosts, so the owner chose (2026-12-24) a new `session_key` role in deevnet.mgmt (#181) for every Linux host a_autoprov reaches, 17 today; network devices keep a_autoprov's own key only. Run 2026-12-24 (CHG-0130 Step 4): on the 14 hosts that were up; the three Pis that were off follow when next up.
- 🔄 New hosts get the session key from their build: the artifact server publishes it from the inventory, and the Pi images, the Fedora VM template, the builder-node kickstart and the Proxmox bootstrap script add it beside `a_autoprov`'s key {{< added "2026-12-24" >}} Found in CHG-0130 Step 4: a host built later was reachable from a work session only after `make session-key` ran from the terminal. Written 2026-12-24 (deevnet.builder #92, deevnet-image-factory #67, open).
- 🔄 Change record for installing it on the Builder {{< added "2026-12-23" >}} Written as [CHG-0130](/docs/changes/2026/0130-slack-agent/); In progress since 2026-12-24, Steps 1–4 done; its Verification is the Proof below.
- ✅ Runbook page: using the agent, opening and closing a work session, and what to do with a lost phone {{< added "2026-12-23" >}} Written 2026-12-24: [Slack Agent](/docs/runbook/substrate/slack-agent/), with enrolling and rotating what it holds.

---

## v1: Proof ⏳

- ⏳ The definition of done's checks run and recorded in the change record: a question and its follow-up from the phone, Approve, Deny with and without a reason (Claude sees it and stops), a prompt answered after more than 30 minutes, both refusals, a work session with a playbook that needs the vault, the transcript check, and a session closing on a short limit {{< added "2026-12-23" >}}
