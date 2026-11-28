---
title: "CHG-0102: The Site Link to Home"
weight: -102
---

# CHG-0102: The Site Link to Home

| | |
|---|---|
| **Date** | 2026-11-28 |
| **Change type** | Configuration |
| **Classification** | Structural |
| **Status** | **Complete, 2026-11-28.** The router holds `deevnet_home` and `deevnet_upstream_admin`, management and trusted reach both, and their internet rules negate `deevnet_private`. Trusted's option 121 is declared and converged. From a Mac on `DVNTM`, the segment check passed 22 of 24; the 2 failures were Pis that were switched off |
| **Window** | 2026-11-28, 13:40 to 14:00, with the van parked at home |
| **Site** | mobile |
| **Systems** | `dv02cor002p01` (core router: aliases, rules, Kea option 121 on trusted); `dv00bld001p01` (its management NIC's routes) |
| **Automation** | `deevnet.net` `opnsense_firewall` (`make migration-opnsense-firewall`) and `opnsense_dhcp` (`make dhcp`); `deevnet.builder` `base` (`configure_interfaces.yml`, on `dv00bld001p01` alone); against `ansible-inventory-deevnet/mobile` |
| **Risk** | Medium. Management's and trusted's internet rules narrow to `!deevnet_private`. Most likely to go wrong: something on those two segments depended on private space upstream other than the home site and the edge router's admin, such as a venue's captive portal |
| **Related changes** | [CHG-0023](/docs/changes/2026/0023-internet-means-internet/) (the wide rule this closes), [CHG-0057](/docs/changes/2026/0057-build-the-home-site/) (depends on this link) |
| **Related incidents** | None |

---

## Summary

[ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/) makes the mobile
site's path to home a declared link: management and trusted reach `10.10.0.0/16` and
`192.168.2.0/24`, one way, over the upstream. Until now that path worked by accident. It relied on
the two zones' wide internet rule (`!10.20.0.0/16`), on the Builder's own `10.10.0.0/16` route, and
on a hand-set option 121 (`10.0.0.0/8 - 10.20.10.1`) on the trusted subnet that no declaration
described.

This change declares the home networks once (`deevnet_home_networks`) and applies them in three
places. On the core router they become an alias, with a pass rule for each of the two zones. On the
trusted subnet they become option 121, with this site's block and a default entry. On the Builder
they become its management NIC's routes. The two zones' internet rules then join every other
zone's, `!deevnet_private`. The one piece of upstream equipment they administer, the edge router's
admin, gets a pass of its own.

Three pieces of code make the declarations possible:
- `opnsense_firewall` manages any number of aliases, and a zone policy can target one with
  `to_alias`.
- `opnsense_dhcp` converges `dhcp_classless_routes` into option 121.
- The `base` role compares `ipv4.routes`. Before, a changed route never reached a host whose other
  settings already matched.

## Goal

- Aliases `deevnet_home` (`10.10.0.0/16`, `192.168.2.0/24`) and `deevnet_upstream_admin`
  (`192.168.8.1/32`) on the router; pass rules from management and trusted to each.
- Management's and trusted's internet rules pass to `!deevnet_private`.
- The trusted subnet's option 121: `10.20.0.0/16`, `10.10.0.0/16`, `192.168.2.0/24` and
  `0.0.0.0/0`, each via `10.20.10.1`.
- The Builder routes `10.20.0.0/16`, `10.10.0.0/16` and `192.168.2.0/24` via `10.20.99.1`.
- From the Builder and from a Mac on `DVNTM`: the home gateway `192.168.2.1` and the edge router's
  admin answer. From platform, the home gateway does not answer.

## Scope

**In scope:** the three roles above; mobile's `site_links.yml`, `vlans.yml`, `firewall.yml` and the
Builder's host vars.

**Out of scope:** the static route to home's core router for `10.10.0.0/16` (ADR-0047 §4), which
waits for home to be built; the home site's own policy; option 121 on management, whose DHCP
clients are only the network-boot installs.

## Risk and impact

| Risk | Where | Mitigation |
|---|---|---|
| A rule change cuts the operator off | management, trusted | The firewall role plans first, then applies with a post-apply reachability check from the Builder (now including the home gateway) that rolls back on failure. `trusted -> management` and the anti-lockout rules are untouched |
| A venue's captive portal on a private address is unreachable from trusted | trusted | The edge router signs in upstream itself, and the Builder reaches the upstream directly. Adding a zone back to `firewall_internet_private_zones` restores the wide rule |
| Option 121 leaves a client without a default route | trusted | The declared value carries `0.0.0.0/0`; checked from a Mac after renewing its lease |
| The Builder's management NIC is reactivated | dv00bld001p01 | `nmcli connection up` on its own connection, as every base run that changes it does. The address does not change |

## Prerequisites

- The van is at home: `192.168.2.1` answers from the Builder.
- The inventory's vault files decrypted (`make unvault`, by the operator).

## Procedure

### Step 1: The Builder's routes

```bash
# in deevnet.builder: only the base role's interface tasks, on the Builder alone
ansible dv00bld001p01 --become -m include_role -a 'name=base tasks_from=configure_interfaces.yml'
```

**Verify:** `ip route get 192.168.2.1` is via `10.20.99.1` on the management NIC, and `192.168.2.1:443`
still answers. It is still allowed by the wide rule at this point.

### Step 2: Plan the firewall

```bash
make migration-opnsense-firewall
```

**Verify:**
- `alias deevnet_home: ADD 10.10.0.0/16, 192.168.2.0/24` and
  `alias deevnet_upstream_admin: ADD 192.168.8.1/32`.
- ADD 4 (the two site-link rules and the two edge router admin rules).
- UPDATE 2 (`management -> internet` and `trusted -> internet`, `!10.20.0.0/16 -> !deevnet_private`).
- DELETE 0.

### Step 3: Apply the firewall

```bash
make migration-opnsense-firewall EXTRA_ARGS="-e firewall_apply=true"
```

**Verify:** every reachability target answers, the home gateway through `management -> deevnet_home`
among them.

### Step 4: Option 121 on trusted

```bash
make dhcp
```

**Verify:** the run reports `trusted: option_data.classless_static_route` moving from
`10.0.0.0/8 - 10.20.10.1` to the declared value, and its read-back assert passes.

## Verification

- From the Builder: `192.168.2.1:443` answers via `10.20.99.1`.
- From a Mac on `DVNTM`, after renewing its lease: `netstat -rn -f inet` shows the default route
  and the declared routes via `10.20.10.1`; `192.168.2.1` and `http://192.168.8.1` answer; the
  internet answers.
- From platform (`dv02prv001v01`): `192.168.2.1:443` does not answer.

## Rollback

The firewall role rolls back on its own if a reachability target stops answering. By hand: revert
the inventory commit and re-run Steps 1–4, or restore the router's configuration revision taken
before Step 3.

## To close

- [x] Step 1: the Builder routes home through its management NIC
- [x] Steps 2–3: the aliases and rules applied, and the reachability check passed
- [x] Step 4: option 121 on trusted converged
- [x] Verified from the Builder, a Mac on `DVNTM`, and platform
- [x] ADR-0047 accepted, and Naming and Addressing and the Network Segmentation pages updated

## Outcome

**Every step went as planned, and the policy now matches inventory.**

| Step | Result |
|---|---|
| 1 | The Builder's management connection gained `192.168.2.0/24 10.20.99.1`; `ip route get 192.168.2.1` is via `10.20.99.1`, and the home gateway answers. A second run changed nothing |
| 2 | The plan was exactly as expected: aliases `deevnet_home` and `deevnet_upstream_admin` ADD, rules ADD 4 / UPDATE 2 / DELETE 0 |
| 3 | Applied after a snapshot (`config-1795873586.3545.xml`). All 7 reachability targets answered, the home gateway through `management -> deevnet_home` among them; no rollback. A re-plan: every alias matches, ADD 0 / UPDATE 0 / DELETE 0 |
| 4 | `trusted: option_data.classless_static_route: '10.0.0.0/8-10.20.10.1' -> '10.20.0.0/16-10.20.10.1,10.10.0.0/16-10.20.10.1,192.168.2.0/24-10.20.10.1,0.0.0.0/0-10.20.10.1'`; the read-back assert passed. Reservations: updated 0 |

| From | Home `192.168.2.1:443` | Edge admin `192.168.8.1:80` | Internet |
|---|---|---|---|
| management (`dv02nms001v01`, default via the core router) | answers | answers | answers |
| platform (`dv02prv001v01`) | times out | times out | answers |
| A Mac on `DVNTM`, after renewing its lease | answers | answers | answers |

The Mac's routing table after the renewal showed its default route and the declared routes, all via
`10.20.10.1`. `segment-check.sh DVNTM`, which now carries the home gateway, passed 22 of 24
checks. The two that failed were IoT Pis that were switched off; they are labelled `fails-if-off`.

### Departures from the plan

- Step 1 ran from a two-line play rather than ad hoc, because the base role needs facts.
- **Found along the way, and fixed in the same work:** the `base` role never compared an interface's
  `ipv4.routes`, so a changed route reached no host whose other settings matched. It also compared
  the DNS servers and search domains as inventory writes them, space-separated, where nmcli prints
  them comma-separated. As a result, every static host's connection was rewritten and reactivated on
  every run, the Builder's management NIC included. Both are now compared in nmcli's form.
- `segment-check.sh` gained the home gateway, a REACH from `DVNTM` and a BLOCK from every other
  profile, as its runbook asks of a policy change.
