---
title: "Declarative Reconciliation"
weight: 0
---

# Declarative Reconciliation

{{< status-badge "complete" "Complete" >}}

**What the core router and the Builder hold for a host that has left inventory is reported, and
removed when the operator asks.** The DHCP and DNS roles list the entries they made for hosts that
inventory no longer declares, and delete them only when the run is told to. `make discover` reports
the same leftovers, entries made by hand, and boot files on either builder that no host declares, so an orphan is seen
the next time discovery runs rather than months later. Settings that lived only in the router's
running configuration are declared in code.

It was delivered against its
[plan](/docs/roadmap/infrastructure/substrate/reconciliation/plan/), beneath its roadmap item.

## How it is built

- `opnsense_dhcp` and `opnsense_dns` in `deevnet.net`. Only entries carrying the automation's own
  description prefix are ever candidates for deletion, and deletion is opt-in per run
  (`dhcp_delete_unmanaged`, `dns_delete_unmanaged`).
- `opnsense_dhcp`'s subnet update path, which converges each subnet's declared settings, the
  network-boot server among them.
- The **Network drift** section of `make discover` in `deevnet.mgmt`, which takes what inventory
  declares from the two roles' own gather files.

## How it is checked

- Each `make discover` report lists the network drift it found, by kind.
- The first reports, on 2026-12-02, found the router's DHCP and DNS clean, and six reinstall configs
  for the Builder that CHG-0092 left on both builders. They were removed, and the repave runbook now
  removes them in its Step 5.

The operator's procedure for retiring a host is
[Inventory & Lifecycle Management → Decommissioning](/docs/runbook/substrate/lifecycle/inventory-lifecycle/#decommissioning).
