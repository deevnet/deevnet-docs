---
title: "Slack Agent"
weight: 60
---

# Slack Agent

**The Slack Agent lets the operator work with Claude Code on the Builder from a phone, through one
private Slack channel.** A thread is one Claude Code session in `/srv/dvnt`, run as the operator. A
step the permission settings do not allow is put to the operator in the thread, and a work session
can be opened from there on an authenticator code. Its authority is
[ADR-0061](/docs/architecture/decisions/substrate/0061-slack-agent-authority/), and its work
sessions are [ADR-0060](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/).
It is installed by [CHG-0130](/docs/changes/2026/0130-slack-agent/) (Planned), so none of this runs
yet.

## What runs where

**Two programs from one [deevnet-slack-agent](https://github.com/deevnet/deevnet-slack-agent)
release, installed by `deevnet.builder`'s `slack_agent` role:**

| Program | Runs as | Holds |
|---|---|---|
| `deevnet-slack-agent` | the operator's user service | the two Slack tokens and the Claude token, sealed as the operator's systemd credentials in `~/.config/deevnet-slack-agent/` |
| `deevnet-session-broker` | a root system service | the work-session kit, four credentials sealed to the TPM in `/etc/credstore.encrypted/` |

**The broker stays stopped until its whole kit is enrolled**, and the agent until its tokens are in
the vault; each then starts on its own. The role also merges the terminal lock's hooks and the deny
rules into the operator's `~/.claude/settings.json`, so the terminal holds to the same rules.

```bash
systemctl --user status deevnet-slack-agent      # the agent
journalctl --user -u deevnet-slack-agent -f
systemctl status deevnet-session-broker          # the broker
deevnet-session-broker status                    # open until HH:MM, or sealed
```

## Using it

**A message in the channel starts a session, and a reply in its thread carries it on.** Claude's
answer streams into the thread; ✅ marks a finished turn and ⚠ one that failed. A message that
arrives while a terminal Claude Code session runs is answered ⛔ and not run, unless it is
`take over`.

**A step the settings do not allow is put to you with three buttons.**

- **Approve** runs that step.
- **Approve then auto** runs it and puts the rest of the thread in auto mode, marked 🤖. Post
  `manual` in the thread to go back; a new thread starts in manual.
- **Deny** opens a form for an optional reason. Claude stops and says where it got to.

**Some steps are refused without asking**, whatever you press: merging a pull request, reading a
vault or shares file, touching the work-session kit, and printing the environment. Merge at
GitHub, and do the rest at the terminal. A command run as root is always put to you.

**A thread leaves your work alone until you hand it over.** It will not change a repository that has
uncommitted changes or is on a branch it did not make, and says which. A clean one it may move to
`main` or to a new branch.

## Between the terminal and Slack

**To step away from the terminal, just leave, and post `take over` in the channel.** There are no
notes to save, no session to close and no branches to tidy. The thread carries on a copy of the
terminal's conversation, the one worked in last, whether it is still open or was closed in the past
week. It says which repositories are not clean and on `main`, and may work in them as they stand.

- Say what to do in the same message if you like: `take over: finish the pull request`. Otherwise
  Claude says where the work stands and carries on with the next step already agreed.
- If the terminal is in the middle of a turn, or waiting there for an approval, the thread says so.
  `take over anyway` goes ahead; let a turn that is still changing things finish first.

**To come back, type at the terminal.** The next prompt in the open session takes the work back, and
Slack starts no new turn until the next `take over`. That session has not seen what was said in
Slack: it is told so, told to check the repositories first, and shown the `claude --resume <id>` that
opens the Slack conversation at the terminal instead.

**A work session does not move with the work.** One opened from Slack belongs to its thread, and the
terminal opens its own.

## Work sessions

**Ask Claude to open a work session; it posts *Enter code* and *Not now*.** *Enter code* opens a
form for the six-digit code from the authenticator app. The code goes to the broker and nowhere
else. Once open, the thread says until when and posts *End session*.

**A session lasts four hours, and a fresh code extends it.** It closes on *End session*, at its
limit, or when the broker stops; OpenBao is then sealed and the session key leaves the broker's
agent. Playbooks run in the session with the vault password and the session key without Claude
seeing either.

**After every turn the transcript is checked.** In a thread that used a work session, the broker
looks for the kit, and 🔎 means it found none. On every turn the agent looks for its own tokens,
and says nothing when it finds none. A 🚨 names what was found: treat it as exposed, rotate it as
below, and delete that session's transcript (`~/.claude/projects/-srv-dvnt/<session>.jsonl` and the
folder of the same name).

**Five wrong codes in a row lock the broker.** At the terminal:

```bash
sudo deevnet-session-broker reset
```

## Enrolling

**Every step here is done by the operator at the Builder's terminal, never in an agent's session,
Slack or terminal.** None of these values is ever pasted into a chat.

### The tokens

**The five Slack and Claude values go in the inventory vault.** Their names are in
`group_vars/all/vault.example.yml`.

1. `claude setup-token`, which prints a one-year token on your subscription.
2. `ansible-vault edit mobile/group_vars/all/vault.yml`: set `vault_slack_agent_channel`,
   `vault_slack_agent_slack_user`, `vault_slack_agent_app_token`, `vault_slack_agent_bot_token`
   and `vault_slack_agent_claude_token`. Commit and push it through a pull request.
3. `make -C ansible-collection-deevnet.builder slack-agent`. It seals the tokens and starts the
   agent.

### The kit

**The broker's four credentials are sealed to the TPM one at a time.** Each prompt reads without
echo, and nothing is written to disk in the clear except the session key, briefly, in `/dev/shm`. The
authenticator link goes straight to `qrencode` (the role installs it), so it is never typed or kept
in the shell's history.

**Run each line on its own, and go on only once it prints `SEALED`.** A line pasted with others can
take the next one as its hidden input, and the session key is destroyed only after its seal is
seen. Each line can be run again: it replaces its file.

```bash
C=/etc/credstore.encrypted     # root-only; sudo writes into it
umask 077                      # each part of the kit comes out 0600, as the role keeps it
sudo true                      # if sudo wants a password, so it does not ask in the middle of a pipe
# The authenticator secret: scan the QR code it draws.
deevnet-session-broker totp-new 2> >(tail -n1 | qrencode -t ansiutf8 > /dev/tty) | sudo systemd-creds encrypt --with-key=tpm2 --name=totp-secret - $C/totp-secret && echo SEALED
# The vault password, and your unseal share 2.
systemd-ask-password -n "Vault password:" | sudo systemd-creds encrypt --with-key=tpm2 --name=vault-password - $C/vault-password && echo SEALED
systemd-ask-password -n "Unseal share 2:" | sudo systemd-creds encrypt --with-key=tpm2 --name=unseal-share - $C/unseal-share && echo SEALED
# The session key: a new one, used for nothing else.
ssh-keygen -q -t ed25519 -N '' -C deevnet-work-session -f /dev/shm/wsk
sudo systemd-creds encrypt --with-key=tpm2 --name=session-key /dev/shm/wsk $C/session-key && echo SEALED
cat /dev/shm/wsk.pub      # into deevnet_session_ssh_key, below
shred -u /dev/shm/wsk /dev/shm/wsk.pub     # only after SEALED
sudo sh -c 'stat -c "%a %U %n" /etc/credstore.encrypted/*'   # four files, 600 root
sudo systemctl restart deevnet-session-broker
deevnet-session-broker status                                 # sealed
```

**If `status` cannot reach the broker, a part of the kit is missing.** `systemctl status
deevnet-session-broker` names one missing file, the first its conditions found, not every one;
the `stat` line above lists what is there. Enroll what is missing and restart the broker.

**The session key's public half goes on every host.** Put it in `deevnet_session_ssh_key`
(`group_vars/all/main.yml`) through a pull request, then `make -C ansible-collection-deevnet.mgmt
session-key`. A host that was off is picked up on the next run.

## Rotating

| What | When | How |
|---|---|---|
| **Unseal share 2** | after `bao-rotate-shares` ([OpenBao's keys](/docs/runbook/substrate/building-recovery/openbao-keys/)) | enroll `unseal-share` again, restart the broker |
| **Vault password** | after it is changed | enroll `vault-password` again, restart the broker |
| **Session key** | a 🚨, or the Builder taken over | make and enroll a new one; move the old public half to `deevnet_session_ssh_keys_retired`, set the new one, `make session-key` |
| **Authenticator secret** | the phone lost or replaced | `totp-new` again; the old secret opens nothing |
| **Claude token** | yearly, or a 🚨 | `claude setup-token`, the vault, `make slack-agent` |
| **Slack tokens** | a 🚨 | regenerate in the app's settings, the vault, `make slack-agent` |

**Restarting the broker closes an open work session first**, sealing OpenBao. A new Builder TPM or
mainboard opens none of the kit, so all of it is enrolled again from your copies.

## Stopping it

```bash
systemctl --user stop deevnet-slack-agent        # Slack stops answering
sudo systemctl stop deevnet-session-broker       # closes any work session first
```
