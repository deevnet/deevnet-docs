---
title: "Hardware Lifecycle"
bookCollapseSection: true
weight: 14
value: [no-surprises]
waypoints:
  - title: "Manufacture dates estimated for the mobile kit's hypervisors, build server and a Pi, from a read-only hardware scan"
    added: "2026-12-06"
    status: done
    date: "2026-12-06"
  - title: "Hardware lifecycle v1 done: every physical unit and the parts inside it recorded with when it was made, when it went into service, and when it is due for replacement"
    added: "2026-12-06"
    milestone: true
    status: done
    date: "2026-12-06"
  - title: "The site's software scan also reads every drive's wear counters and board revision, writing no serial numbers"
    added: "2026-12-06"
    status: done
    date: "2026-12-06"
  - title: "The hardware scan proposes updates to the register itself when a drive is added, removed, moved or becomes due"
    added: "2026-12-06"
    status: done
    date: "2026-12-06"
  - title: "SSDs, hard drives and UPS batteries become due on their own signs of wear, not only their age"
    added: "2026-12-06"
    status: done
    date: "2026-12-06"
  - title: "Hardware lifecycle v2 done: each drive, UPS battery and production Pi's card is tracked by how worn it is, not only how old"
    added: "2026-12-06"
    milestone: true
    status: planned
  - title: "Hardware lifecycle v3 done: the operator is alerted when hardware nears or passes its due date"
    added: "2026-12-06"
    milestone: true
    status: planned
---

# Hardware Lifecycle

Knowing how old and how worn every piece of physical hardware is, and replacing it on a plan
rather than on failure. The [Hardware Register](/docs/platforms/hardware/register/) records every
unit and the parts inside it, and the
[Hardware Service Life](/docs/policies/lifecycle-management/hardware-service-life/) policy says
when each is due. Next, the parts that wear with use (drives, UPS batteries, production Pis' cards)
become due on their own signs of wear, read by discovery where the hardware reports them. This is
the hardware side of Lifecycle Management's Discover stage, beside
[Patch Management](/docs/roadmap/infrastructure/substrate/patch-management/) for software. It
started as the proposal [A Self-Updating Hardware Register](/docs/architecture/proposals/self-updating-hardware-register/).

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Hardware Lifecycle](/docs/roadmap/infrastructure/substrate/hardware-lifecycle/plan/)
