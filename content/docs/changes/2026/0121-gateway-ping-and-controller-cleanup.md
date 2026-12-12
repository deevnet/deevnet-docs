---
title: "CHG-0121: Gateway Ping and Controller Network Cleanup"
weight: -121
---

# CHG-0121: Gateway Ping and Controller Network Cleanup

| | |
|---|---|
| **Date** | To be scheduled |
| **Change type** | Configuration |
| **Classification** | Routine. Part A adds pass rules only: nothing that passes today stops passing. Part B deletes controller networks no device uses |
| **Status** | **Planned, 2026-12-12.** Plan run reviewed (ADD 10, UPDATE 0, DELETE 0). Waiting on deevnet.net #66 and inventory #178 |
| **Window** | About 20 minutes, from the Builder. No outage expected |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` (OPNsense); the Omada controller in `dv02nms001v01` |
| **Automation** | Part A: `deevnet.net` `make migration-opnsense-firewall` with `firewall_gateway_ping: true` from inventory. Part B: by hand in the controller's web interface |
| **Risk** | Low. Part A goes through the firewall role's apply, with its reachability check and automatic rollback. Part B: deleting a network an SSID used would take that SSID down; none of the seven carries one |
| **Related changes** | [CHG-0009](/docs/changes/2026/0009-access-switch-adoption/) (abandoned; Step 1 created the networks Part B removes); [CHG-0120](/docs/changes/2026/0120-core-router-26-7-11/) (where the missing ping was noticed); [CHG-0007](/docs/changes/2026/0007-core-router-zone-policy/) (the zone policy this adds to) |
| **Related incidents** | None |
| **Related runbooks** | [Core Router console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/) |

---

## Summary

Two small clean-ups left by the day's network work.

**A — the core router answers ping on each segment's own gateway.** Each zone can already reach
its gateway for DNS, NTP and DHCP, but not ping it, so from the management segment `10.20.99.1`
looks down while `10.20.10.1` answers. During CHG-0120 that made a working router look down. The
firewall role gains one more gateway service rule per zone: ICMP, any type, to that zone's own
gateway address only.

**B — the seven controller networks CHG-0009 Step 1 created are deleted.** They were for the
switch, which stays standalone. VLANs 20, 25, 35, 50, 51, 99 and 999. The AP's SSIDs refer to
VLANs 10, 30, 31, 40 and 45 by number and do not use them.

## Scope

**In scope:** ten ICMP pass rules on the core router, one per zone; seven LAN networks on the
controller.

**Out of scope:** ping to anything other than a zone's own gateway; any other firewall rule; the
controller's six networks from before CHG-0009.

## Prerequisites

- [ ] deevnet.net #66 merged and installed on the Builder (`make install-dev`)
- [ ] ansible-inventory-deevnet #178 merged
- [ ] Router configuration backup taken (`make backup-router`); controller settings backup taken
  (`make backup-wireless`)

## Procedure

1. **Plan.** `make migration-opnsense-firewall`. Expect ADD 10 (`ansible: gateway services ICMP
   <zone>`), UPDATE 0, DELETE 0. Stop on anything else.
2. **Apply.** `make migration-opnsense-firewall EXTRA_ARGS="-e firewall_apply=true"`. The role
   checks reachability afterwards and rolls back by itself on failure.
3. **Check A.** From the Builder and from `dv02nms001v01`: `ping -c2 10.20.99.1` answers.
   `dig @10.20.99.1 deevnet.net` still answers.
4. **Delete B.** In the controller, under Settings → Wired Networks → LAN, delete the networks
   for VLANs 20, 25, 35, 50, 51, 99 and 999, one at a time. Leave every other network.
5. **Check B.** All SSIDs still broadcast; a client on `DVNTM` gets a `10.20.10.x` lease.
   `make wireless` (plan) reports nothing to change.
6. **Backups.** Router and controller backups again; the operator seals them.

## Undo

- **A:** set `firewall_gateway_ping: false`, then delete the ten `ansible: gateway services ICMP`
  rules in the router's web interface (the role reports undeclared rules but keeps them, since
  `firewall_delete_unmanaged` is false). Nothing depends on them.
- **B:** recreate the networks by VLAN id, or restore the controller settings backup from the
  prerequisites.

## To close

- [ ] A: ten ICMP rules present; `10.20.99.1` answers ping from management
- [ ] B: the seven networks gone; SSIDs and wireless plan unchanged
- [ ] Backups committed

## Outcome

Not yet run.

## Follow-ups

None yet.
