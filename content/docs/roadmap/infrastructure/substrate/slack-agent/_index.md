---
title: "Slack Agent"
bookCollapseSection: true
weight: 15
value: [one-operator]
waypoints:
  - title: "Decision to let the build server hold the vault password and one OpenBao unseal share, sealed to its TPM and released only on an authenticator code (amends ADR-0042)"
    added: "2026-12-23"
    value: [secure-by-default]
    status: active
  - title: "The operator asks Claude Code questions from Slack on the phone and gets the answers in the thread"
    added: "2026-12-23"
    status: active
  - title: "Claude Code's steps approved or denied from Slack, with merges and vault reads refused even when approved"
    added: "2026-12-23"
    value: [one-operator, secure-by-default]
    status: active
  - title: "OpenBao work sessions opened from Slack with an authenticator code, without Claude Code ever seeing the secrets"
    added: "2026-12-23"
    value: [one-operator, secure-by-default]
    status: active
  - title: "The Slack agent installed on the build server by Ansible from a tagged release, under a change record"
    added: "2026-12-23"
    value: [one-operator, rebuild-from-code]
    status: planned
  - title: "Slack Agent v1 done: the operator works with Claude Code from Slack, approving its steps and opening work sessions, away from the terminal"
    added: "2026-12-23"
    milestone: true
    status: planned
  - title: "Site alerts posted to Slack, where asking about one starts a Claude Code session that already holds the finding"
    added: "2026-12-23"
    value: [one-operator, no-surprises]
    status: planned
  - title: "Long tasks started from Slack post their result to the thread when they finish"
    added: "2026-12-23"
    status: planned
---

# Slack Agent

A Slack app on the Builder through which the operator works with Claude Code from a phone. A Slack
thread is one Claude Code session, run on the Builder as the operator with the same settings, MCP
servers and skills as the terminal. A step the permission settings do not already allow is put to
the operator in the thread with Approve and Deny buttons. An OpenBao work session can be opened
from Slack with an authenticator code, while Claude never sees the secrets. It was shaped in the
[Slack Agent proposal](/docs/architecture/proposals/slack-agent/).

The service is written, in [deevnet-slack-agent](https://github.com/deevnet/deevnet-slack-agent),
but not installed on the Builder yet. Until it is, Claude Code works only at the terminal, and a
work session opens only there.

The work is cut in versions. **v1** is asking and approving from Slack, plus work sessions.
**v2** posts the site's alerts to Slack, where they can be asked about, and lets a long task report
back when it is done.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Slack Agent](/docs/roadmap/infrastructure/substrate/slack-agent/plan/)
