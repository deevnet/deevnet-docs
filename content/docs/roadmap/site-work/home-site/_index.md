---
title: "Home Site"
bookCollapseSection: true
aliases:
  - /docs/roadmap/infrastructure/home-site/
weight: 2
value: [works-anywhere]
deferred:
  since: "2026-11-27"
  until: "2027"
waypoints:
  - title: "The mobile site reaches the home network by one declared, one-way link (CHG-0102)"
    added: "2026-11-28"
    status: done
    date: "2026-11-28"
  - title: "The home site's certificate authorities created under the Deevnet root"
    added: "2026-11-01"
    status: planned
  - title: "The home site's network defined in inventory, with DNS and DHCP on its core router"
    added: "2026-11-01"
    status: planned
  - title: "Later at the home site: Kea for DHCP, and a hypervisor when a tenant needs one"
    added: "2026-11-01"
    status: planned
---

# Home Site

The Mobile Factory builds sites as well as tenants. The home site (`home.deevnet.net`, site code `01`)
is the next one: a site that hosts several tenants' Deevnet Pis. It is not built. Its site code,
zone and address space are reserved in the [Naming standard](/docs/standards/naming/).

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

{{< waypoints >}}

**Project plan:** [Home Site](/docs/roadmap/site-work/home-site/plan/)
