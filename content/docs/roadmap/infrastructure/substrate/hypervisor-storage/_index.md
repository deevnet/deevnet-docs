---
title: "Hypervisor Storage"
bookCollapseSection: true
aliases:
  - /docs/roadmap/infrastructure/mobile/hypervisor-storage/
weight: 5
value: [rebuild-from-code]
waypoints:
  - title: "The management hypervisor's disk layout declared in inventory"
    added: "2026-11-01"
    status: done
    date: "2026-12-05"
  - title: "A hypervisor storage standard written: what goes on which disk, and what a disk failure may cost"
    added: "2026-11-01"
    status: done
    date: "2026-12-05"
  - title: "Two new hypervisors built to the storage standard from their first install (CHG-0110)"
    added: "2026-12-05"
    status: done
    date: "2026-12-05"
  - title: "The mobile site's own service VMs moved onto a hypervisor built to the storage standard (CHG-0128)"
    added: "2026-11-01"
    status: done
    date: "2026-12-22"
  - title: "Tenants' workloads moved onto a hypervisor built to the storage standard (CHG-0129)"
    added: "2026-11-01"
    status: done
    date: "2026-12-23"
  - title: "The older pair of hypervisors retired from the mobile site"
    added: "2026-11-01"
    status: planned
  - title: "A hypervisor OS reinstall proven to lose no guest: guests rebuilt from code, their leftover disk volumes reported and removed on request"
    added: "2026-11-01"
    status: done
    date: "2026-12-05"
---

# Hypervisor Storage

Give each hypervisor a deliberate, documented storage layout, and make the storage a rebuild
depends on recoverable from code.

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Hypervisor Storage](/docs/roadmap/infrastructure/substrate/hypervisor-storage/plan/)
