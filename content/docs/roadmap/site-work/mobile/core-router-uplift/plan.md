---
title: "Core Router Uplift: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/core-router-uplift/
  - /projects/core-router-uplift/
weight: 21
tasks_completed: 1
tasks_in_progress: 0
tasks_planned: 3
---

# Core Router Uplift: Project Plan

The mobile site's core router is a ZimaBoard 832. It hangs under large transfers: a hard hang during a
log store deploy, then recurring `re0` watchdog timeouts
([INC-0004](/docs/incidents/2026/0004-core-router-lost/)). It is replaced by hardware that carries
them.

**Roadmap item:** [Core Router Uplift](/docs/roadmap/site-work/mobile/core-router-uplift/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Replacement 🔄

- ✅ Choose the hardware. Ordered 2026-12-07: a VNOPN F12, a fanless firewall mini PC with an Intel Pentium J3710 (4 cores), four Intel i226 2.5 GbE ports, 8 GB of RAM and a 64 GB SSD, sold as tested with OPNsense. Its Intel ports replace the Realtek `re0` port whose watchdog timeouts INC-0004 records. Chosen over an N100 or N150 appliance ([N100 Router Appliance](/docs/platforms/evaluations/hardware/n100-router-appliance/)) because those cost too much; this one still has good Intel network ports {{< added "2026-11-01" >}}
- ⏳ Build it from code and swap it in under a change record, the ZimaBoard kept to put back {{< added "2026-11-01" >}}
- ⏳ Prove it under load: a multi-gigabyte transfer and a full deploy through it, with no hang, no watchdog timeout and no link drop. **By 2027-01-31**, the last day the F12 can be returned: keeping it depends on this test, since early Intel i226 ports are known to drop their link on some boards {{< added "2026-11-01" >}}
- ⏳ Close INC-0004 {{< added "2026-11-01" >}}
