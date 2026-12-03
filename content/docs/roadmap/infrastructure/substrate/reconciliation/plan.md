---
title: "Declarative Reconciliation: Project Plan"
linkTitle: "Project Plan"
aliases:
  - /docs/projects/reconciliation/
  - /projects/reconciliation/
weight: 4
tasks_completed: 12
tasks_in_progress: 0
tasks_planned: 0
---

# Declarative Reconciliation: Project Plan

Close the gap between what inventory declares and what the substrate actually runs. Several roles today reconcile *additively* — they create and update, but never remove — so deleting a host from inventory leaves its live state behind indefinitely.

**Roadmap item:** [Declarative Reconciliation](/docs/roadmap/infrastructure/substrate/reconciliation/)

{{< overall-progress >}}

**Legend:** ✅ Complete | 🔄 In Progress | ⏳ Planned

---

## Project Vision & Scope

The substrate is meant to be reconstructible from its declarations. [Building Infrastructure](/docs/runbook/substrate/building-recovery/) states that any host can be wiped and rebuilt from source control, and [Naming and Addressing](/docs/architecture/naming-and-addressing/) makes a host's address "a fact about its declaration, not about the order it booted in".

That holds for creation. It does not hold for deletion. Removing a host from inventory today is a one-way half-operation: the declaration disappears, the live state stays.

This was found concretely on 2026-09-04. `provisioner-vm05` was deleted from inventory during the provisioner rebuild, and left behind a DHCP reservation, a DNS record and four TFTP boot configs — none of which any role will ever remove. The reservation is the dangerous one: because reconciliation keys off the MAC and only ever adds, a renumbered or replaced host can end up with two reservations for one address, and whichever the server consults first wins. That failure looks exactly like success until something tries to reach the host by name.

### Why orphans are worse here than in most estates

Management-plane MACs are a pure function of the VMID, and the allocator hands out the **lowest free** VMID in the range. Deleting a VM therefore punches a hole that a future host will eventually be given — and with it, that host inherits the deleted machine's exact MAC. Orphaned state keyed on a MAC is not inert; it is waiting for its address to be reissued.

The blast radius differs by role, and the differences matter more than the general worry:

- **DHCP self-heals, by luck rather than design.** `opnsense_dhcp` reconciles by MAC, so a recycled MAC matches the stale reservation and takes the *update* path, correcting the address. The orphan is harmless here precisely because the role is additive-by-MAC.
- **PXE boot configs do not.** `grub.cfg-<MAC>` files are only corrected if the `bootstrap` role runs *before* the new VM boots. A recycled MAC that boots first auto-installs from the previous occupant's boot config, unattended, with `timeout=0` and no menu.
- **DNS leaks rather than collides.** Records key on hostname, not MAC, so a recycled VMID does not overwrite anything — the old name simply keeps resolving to an address that now belongs to someone else.

So "we made holes that trigger recycle" is the right instinct, and the ordering constraint it implies is: prune boot configs before the hole is reissued, not merely at some point.

**In Scope**

- Orphan pruning in the roles that write live state to the core router and the PXE server
- A read-only drift report: live state with no matching declaration
- A safety model so a truncated or partially-loaded inventory cannot delete the estate

**Out of Scope**

- Tenant-owned records. Under [ADR-0004](/docs/architecture/decisions/naming-and-dns/0004-tenant-dns-publication/) tenants write their own names over TSIG-signed RFC 2136, and the substrate must not prune what it does not own. Any pruning added here has to be scoped to substrate-managed records specifically.

**Prerequisites**

- [Builder & Core Services](/docs/roadmap/infrastructure/substrate/builder/) — ✅ Complete

---

## Known Orphans ✅

Live as of 2026-09-04, found by reading the core router's reservations back and comparing them against inventory. **All gone by 2026-12-02**, when they were looked for again: none of the core router's 14 Kea reservations has the MAC, the address or the name; the router's DNS answers `NXDOMAIN` for the name and for 10.20.99.90's reverse; and `/srv/tftp` on the Builder has no file for the MAC. When each went is not recorded, so no change record removed them:

- ✅ Kea DHCP reservation `BC:24:11:F0:E4:68` → 10.20.99.90 (`provisioner-vm05`, host deleted) {{< added "2026-09-04" >}}
- ✅ Unbound host override `provisioner-vm05.mobile.deevnet.net` → 10.20.99.90, which still resolved {{< added "2026-09-05" >}}
- ✅ Four `grub.cfg-bc-24-11-f0-e4-68` files (case and path variants) in the TFTP root {{< added "2026-09-04" >}}
- ✅ Kea DHCP reservation `BC:24:11:2E:26:4E` → **192.168.10.20**, hostname `vyos-rt01` — a survivor of the pre-VLAN flat network. Neither the address range nor the hostname exists in inventory any more; the host is `dv02cor002p01` today. This one has outlived an entire addressing scheme, which is the clearest possible illustration of why additive-only reconciliation is a problem. Gone by 2026-11-12: none of the router's reservations matches its MAC, address or hostname ([CHG-0063](/docs/changes/2026/0063-retire-flat-lan-address/)). When it went is not recorded. {{< added "2026-09-04" >}}

Two further orphans, `BC:24:11:CE:51:EC` → 10.20.99.97 and `BC:24:11:DC:2A:24` → 10.20.99.96, are **not** deferrable drift: they hold the very addresses `provisioner-vm02` and `provisioner-vm03` are being rebuilt onto, under their old Proxmox-assigned MACs. They are removed as part of that rebuild rather than left for this project.

## Reconciliation Gaps ✅

- ✅ **`opnsense_dhcp` does not prune.** Its removal list is built only from hosts that explicitly declare `dhcp_reservation: false`; a host deleted from inventory contributes nothing to it, so its reservation is never a candidate for removal. {{< added "2026-09-04" >}} It does now, when asked: since 2026-09-05 (`deevnet.net` #11) every run lists the managed reservations inventory no longer declares, and removes them with `-e dhcp_delete_unmanaged=true`
- ✅ **`opnsense_dns` does not prune either.** `dns_delete_unmanaged` is named in the role's defaults and referenced in task comments, but no task implements it. The variable reads as a supported switch and is not one. {{< added "2026-09-04" >}} Implemented on 2026-09-05 (`deevnet.net` #7): overrides and aliases with the managed prefix, in the site's own domain, that inventory no longer declares, removed with `-e dns_delete_unmanaged=true`
- ✅ **`bootstrap` `configure_grub_mac` does not prune.** It renders six filename variants per host to cover firmware differences in `$net_default_mac`, and removes none of them when the entry goes away. {{< added "2026-09-04" >}} Decided not to: a boot file left behind is harmless until its MAC is reused, and the drift report below lists it, to remove by hand
- ✅ **Decide the safety model before writing any delete path.** Pruning is the one operation where an incomplete inventory is catastrophic rather than merely incomplete. `vm_identity` already sets the precedent worth copying: it surveys every hypervisor and *refuses to act on a partial survey* rather than allocating around the gap. {{< added "2026-09-04" >}}

  **Decided by the owner, 2026-12-02: deleting stays opt-in, per run, and drift is reported.**
  Only entries carrying the automation's own description prefix are ever candidates, so hand-made
  and tenant entries are never deleted. A default-on prune, with a cap on deletions per run and a
  hard stop for a host whose inventory is incomplete, was weighed and judged more machinery than a
  site this size needs. The cost is that leftovers stay until someone acts on the report

## Settings That Exist Only in the Running Config ✅

The mirror image of an orphan: state the substrate depends on that **no declaration describes at all**, so a rebuild of the device silently loses it.

- ✅ **Kea `next_server` is unmanaged, and is empty on all five VLAN subnets** — trusted (10), iot (30), iot_vendor (31), guest (40) and management (99). `opnsense_dhcp`'s subnet payload sets `pools`, `description` and three `option_data` fields, and never `next_server`, so every subnet the VLAN migration created came into existence without it. This is not a setting that was *lost* in the migration; it was never carried into the new model. Worse, `configure_subnets.yml` only *creates* subnets that do not exist — there is no update path — so adding the field to the payload would not repair the five that already exist. {{< added "2026-09-04" >}}

  Found 2026-09-04 when `provisioner-vm03` PXE-booted and made no TFTP contact whatsoever. With `next_server` empty, Kea advertises its own address in the BOOT header's `siaddr`, and UEFI firmware reads `siaddr` rather than DHCP option 66 — so the client tries to TFTP from the router, which runs no TFTP server. The per-host reservation's `option_data.tftp_server_name` looks like it covers this and does not: it is option 66, and reservations carry no `next_server` field at all, so the subnet is the only place it can live. Same root cause `PXE-TROUBLESHOOTING.md` recorded on 2026-01-10, whose hand-applied fix died with the flat network it was applied to.

  Managed since 2026-11-25 (`deevnet.net` 007b3a1): the host whose interface carries the `pxe` CNAME sets `next_server` on the subnet its address is in, so moving `pxe` for a repave moves network boot with it. The other subnets have no network-boot server and are given none, by design. The hand-set value had outlived the repave it was set for: on 2026-11-28 the management subnet still held `10.20.99.97`, the standby builder, while inventory put `pxe` on the Builder at `.95`. Every run now reports and repairs that; the first run with [deevnet.net#60](https://github.com/deevnet/ansible-collection-deevnet.net/pull/60) moved it back to `.95`.
- ✅ Give `configure_subnets.yml` an update path, so subnet settings converge instead of only being seeded at creation. {{< added "2026-09-04" >}} Each subnet's declared settings (`pools`, `description`, `option_data.routers`, `domain_name_servers`, `domain_name`, and `next_server` where a `pxe` host is) are written down once; a missing subnet is created with them, and an existing one is sent only the fields that differ, then read back to prove nothing it was not sent moved. The comparison is the `kea_diff` filter, which unwraps OPNsense's option-list form, with unit tests; reservations use it too, so `make dhcp` no longer rewrites every reservation on every run. Pools had converged since CHG-0044; the rest had not ([deevnet.net#60](https://github.com/deevnet/ansible-collection-deevnet.net/pull/60)).
- ✅ **The trusted subnet carries a hand-set classless static route.** `option_data.classless_static_route` on 10.20.10.0/24 was `10.0.0.0/8 - 10.20.10.1`, and nothing in inventory or `opnsense_dhcp` described it, so a rebuilt router would not have had it. It was part of the contractor-van path, the operator at a mobile seat reaching the home site, and it carried no default entry. [ADR-0047](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/) declared that path, and [CHG-0102](/docs/changes/2026/0102-home-site-link/) replaced the value on 2026-11-28 with `dhcp_classless_routes` on the VLAN: this site, the home site and a default entry, converged by `opnsense_dhcp`. {{< added "2026-11-28" >}}

## Drift Visibility ✅

- ✅ Add a read-only drift report that lists substrate-managed live state with no matching declaration — reservations, DNS records and MAC-specific boot configs — so orphans are noticed when they are created rather than months later. {{< added "2026-09-04" >}}
  `make discover` (`deevnet.mgmt` #157) has a **Network drift** section. It lists the router's
  reservations, overrides and aliases that are *undeclared* (the automation's own, for a host
  inventory no longer declares) or *hand-made* (no prefix the site writes), and the boot files on
  both builders whose MAC no boot entry declares (`deevnet.mgmt` #158 added the standby's). "Declared" comes from `opnsense_dhcp`'s and
  `opnsense_dns`'s own gather files, so the report and the roles cannot disagree. Tenants'
  reservations are the Deevnet API's to reconcile, and are counted, not listed. The first run, on
  2026-12-02, found DHCP and DNS clean, and two boot files for `dv00bld001p01`'s own MAC that no
  entry declares. They were [CHG-0092](/docs/changes/2026/0092-builder-repave-f44/)'s, and it had
  left four more on the standby builder: all six were removed by hand, and the repave runbook's
  Step 5 now deletes them on both builders and proves it with `make discover`
