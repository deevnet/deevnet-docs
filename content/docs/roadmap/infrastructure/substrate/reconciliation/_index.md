---
title: "Declarative Reconciliation"
bookCollapseSection: true
aliases:
  - /docs/roadmap/infrastructure/mobile/reconciliation/
weight: 4
value: [one-operator]
waypoints:
  - title: "Leftover DHCP reservations, DNS records and boot files from deleted hosts removed"
    added: "2026-11-01"
    status: done
    date: "2026-12-02"
    approx: true
  - title: "A host's leftover DHCP, DNS and boot entries are reported when it leaves inventory, and removed when asked"
    added: "2026-11-01"
    status: done
    date: "2026-12-02"
  - title: "Network settings that exist only on the running router declared in code"
    added: "2026-11-01"
    value: [rebuild-from-code]
    status: done
    date: "2026-11-28"
  - title: "A read-only report of live network state with no matching declaration"
    added: "2026-11-01"
    value: [no-surprises]
    status: done
    date: "2026-12-02"
---

# Declarative Reconciliation

Close the gap between what inventory declares and what the substrate actually runs. The DHCP and DNS roles reconciled only *additively* — they created and updated, but never removed — so deleting a host from inventory left its live state behind indefinitely. They now list what inventory no longer declares and remove it when asked, and `make discover` reports it.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Declarative Reconciliation](/docs/roadmap/infrastructure/substrate/reconciliation/plan/)
