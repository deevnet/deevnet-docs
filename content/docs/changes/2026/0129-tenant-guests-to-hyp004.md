---
title: "CHG-0129: Tenant Guests Moved to dv02hyp004p01"
weight: -129
---

# CHG-0129: Tenant Guests Moved to dv02hyp004p01

| | |
|---|---|
| **Date** | 2026-12-23 (planned for 2026-12-22) |
| **Change type** | Migration |
| **Classification** | Disruptive: every tenant's network and workloads are down from the cutover until each is rebuilt on the new node |
| **Status** | Complete, 2026-12-23 |
| **Window** | Operator at the Builder; all tenants at once for the cutover (step 4), then one workload at a time |
| **Site** | mobile |
| **Systems** | `dv02hyp004p01` (the new tenant hypervisor), `dv02hyp002p02` (the node being emptied), `dv02acc001p01` (their ports), `dv02prv001v01` (the API), `dv02cor002p01` (the rule to the tenant hypervisor's API); the tenants `tdemo`, `eds`, `mabell` and `cdeever` |
| **Automation** | `deevnet.net`: `make switch`, `make proxmox-net`, `make opnsense`, `playbooks/tenant-egress-agent.yml`; `deevnet.builder`: `site.yml --tags proxmox-access,isos --limit dv02hyp004p01`; `deevnet-tenant-fabric`: `make fabric-apply`; `deevnet-image-factory`: `make proxmox-fedora-tenant`; `deevnet.mgmt`: `make remove-tenant`, `make reconcile`, `site.yml --limit dv02prv001v01`; each tenant's own Terraform; against `ansible-inventory-deevnet.mobile/mobile` |
| **Risk** | Medium. The fabric is rebuilt on a new node from code for the first time. Most likely to go wrong: tenant egress or the tenant hypervisor's API not reachable after the cutover |
| **Related changes** | [CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/) (the management guests, the same way), [CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/) (the new node built to the standard) |
| **Related incidents** | None |
| **Related runbooks** | [Tenant Removal](/docs/runbook/substrate/tenant-removal/), [Deploy Your App](/docs/runbook/tenant/deploy-your-app/) |

---

## Summary

**Every tenant moves for good from `dv02hyp002p02` to `dv02hyp004p01`, a node built to the
[Hypervisor Storage standard](/docs/standards/hypervisor-storage/), so that `dv02hyp002p02` can
leave this site for the home site.** This is the second move of the
[Hypervisor Storage plan](/docs/roadmap/infrastructure/substrate/hypervisor-storage/plan/)'s
converge approach; [CHG-0128](/docs/changes/2026/0128-management-guests-to-hyp003/) moved the
management guests.

Today `dv02hyp002p02` is the fabric's one member and its exit node. It carries four tenant
networks (`tdemo`, `eds`, `mabell`, `cdeever`), five workloads and the tenant template.
`dv02hyp004p01` has no guests; its port carries only the management VLAN, and its `vmbr0` is not
VLAN-aware.

**The tenants move together.** The API places every tenant on one node (`deevnet_tenant_fabric.node`),
so the node, the API's Proxmox address and token, the rule to the tenant hypervisor's API and
`tenant_hypervisors` switch in one step. The inventory now derives all of them from
`tenant_hypervisors`, so the cutover changes that group and the two nodes' host_vars.

**The new node takes over the exit node's addresses** (`10.20.50.22` on transit, `10.20.51.22` on
underlay, the VTEP loopback `10.20.255.2`) once `dv02hyp002p02` is off VLANs 50 and 51. The
router's route to the tenant overlay and the API's secret-reader binding stay as they are.

**Workloads come back by replace.** `make reconcile NAME=--all` rebuilds the tenant networks on
the new node. Each workload is then rebuilt by its tenant's own Terraform with
`terraform apply -replace`, one at a time, and keeps its VMID, MAC and address. A plain apply
does not rebuild a VM that is missing.

| Tenant | Workloads | Comes back from |
|---|---|---|
| `cdeever` | `backend`, `oracle`, `postgres` | Nothing: removed before the move (owner, 2026-12-22) |
| `mabell` | None | `make reconcile` |
| `tdemo` | `backend` | Nothing: removed before the move, and admitted again from scratch with the reworked tenant scripts (owner, 2026-12-23) |
| `eds` | `services` | Its repository (`cdeever/eds`, `main`), `make deploy`, and its data copied from the old VM |

**Copies go small and slow.** `eds`' data is about 6 MB and goes through the Builder. Its
container images (about 1.3 GB) are built on the Builder and carried to the new VM on a
temporary disk through `dv02hyp004p01`, on the management segment, never in bulk through the
core router.

## Goal

- `qm list` on `dv02hyp002p02` shows nothing but the tenant template; `dv02hyp004p01` runs
  `eds-services`, its disk on `local-lvm`, and a `fedora-tenant-*` template.
- `tenant_hypervisors` is `dv02hyp004p01`, and the API's `/readyz` is ready.
- `cdeever` and `tdemo` are gone: no registry row, zone, DNS, state, secrets or buckets.
- Every remaining tenant's zone is on `dv02hyp004p01`, and `make reconcile NAME=--all` reports no
  repair on a second run.
- A workload reaches the internet through the exit node, and resolves its tenant's names.
- `eds`' services run, with its inventory and library as before, and its dashboards are back in Grafana.
- The health watcher reports all well, `make discover` reports no drift, and `segment-check.sh` passes.

## Scope

**In scope:** preparing `dv02hyp004p01` (port, bridge, access, the API's token, template, fabric);
removing `cdeever` and `tdemo`; the cutover; rebuilding `eds`' workload; the stale Grafana
entries in `eds`' state since CHG-0128.

**Out of scope:** retiring `dv02hyp002p02` from this site (a later change, with its fabric
directory, the API's old token and its template); the image factory's management slot (`pve1`),
which still names `dv02hyp001p01`.

## Risk and impact

| Risk | Where | Guard |
|---|---|---|
| Two exit nodes answer for `10.20.50.22` | VLANs 50 and 51 | `dv02hyp002p02`'s port gives up 50 and 51 before the new node takes the addresses |
| The API cannot reach the new node's API | The rule platform → management | It follows `tenant_hypervisors`; `make opnsense` runs in the cutover, and the API's `/readyz` and a reconcile prove it |
| The API uses the old node's token on the new node | `deevnet_api_backends` | The new token is in the vault under the node's name before the cutover; the render is checked first |
| A tenant's data is lost | `eds-services` | Copied off and checked before the old VM stops; the old VM stays, stopped, until `eds` is checked |
| Bulk copy hangs the core router | `eds`' images | Carried on a temporary disk through `dv02hyp004p01` |
| The new node's port change cuts its management | `dv02acc001p01` gi1/0/7 | Only tagged VLANs are added; management stays native |

## Prerequisites

- [ ] The inventory decrypted (`make unvault`), collections built
- [x] Merged: inventory #207 (tenant hypervisor by group; `dv02hyp004p01` port, bridge, access), image factory #65 (tenant slot), tenant fabric #20 (`fabric/mobile-dv02hyp004p01`).
  All three merged 2026-12-22.
- [x] The cutover inventory PR open and reviewed, not merged (inventory #209, draft): `tenant_hypervisors` to `dv02hyp004p01`; transit, underlay, fabric identity, management routing and egress moved from `dv02hyp002p02`'s host_vars to `dv02hyp004p01`'s; gi1/0/13 to `[99]`
- [ ] `eds`' Terraform from `main` (`cdeever/eds`), its `.backend.env` from the owner, `terraform plan` showing no workload change
- [ ] The health watcher all well, `make discover` no drift, a fresh `make backup-now`
- [ ] Baseline: `GET /v1/tenants` (operator), each tenant's zone and records, a workload's egress (`curl -sI https://fedoraproject.org` from `eds-services`)

## Procedure

### Step 1: Prepare dv02hyp004p01

Not disruptive: no guest runs on it, and it holds no tenant address yet.

**Run:**

```bash
# deevnet.net: the port (only gi1/0/7, by -e switch_ports), then the bridge
make switch
make proxmox-net LIMIT=dv02hyp004p01
# The API's token on the new node, its secret into group_vars/deevnet_api/vault.yml as
# vault_deevnet_api_proxmox_token_secret_dv02hyp004p01, never printed; then make vault and a PR
# deevnet.builder: access (roles, users, ACLs) and the Fedora ISO
ansible-playbook playbooks/site.yml --tags proxmox-access,isos --limit dv02hyp004p01
# deevnet-image-factory: the tenant template on the new node
make proxmox-fedora-tenant
```

**Verify:**

1. gi1/0/7 carries VLANs 50 and 51 tagged and 99 untagged; `dv02hyp004p01` still answers on 10.20.99.24.
2. `vmbr0` is VLAN-aware.
3. `deevnet-api@pve!tenants` exists on `dv02hyp004p01` and reads `/nodes` with the vault's secret.
4. A `fedora-tenant-*` template is on `dv02hyp004p01`, on `local-lvm`.

**Undo:** [Undo Step 1](#undo-step-1)

### Step 2: Remove cdeever and tdemo

Disruptive for `cdeever` and `tdemo` only: the owner has given up `cdeever`, and `tdemo` starts
again from scratch with the reworked tenant scripts. Runs while the API still points at
`dv02hyp002p02`, so their workloads are destroyed there.

**Run:** `make remove-tenant NAME=cdeever`, then `make remove-tenant NAME=tdemo`, in `deevnet.mgmt`.

**Verify:** `GET /v1/tenants` has neither; VMs 2040 and 2160–2162 are gone from `dv02hyp002p02`;
their zones are gone from SDN and PowerDNS; the script's state check passes for each.

**Undo:** none. A tenant of either name can be admitted again, empty.

### Step 3: eds' data and images

Disruptive for `eds` from the stop on.

**Run:**

1. On the Builder, build `eds`' images from `main` (`make -C deploy WHERE=builder images`) and
   save them to one tarball.
2. Stop `eds`' seven services. Copy `/var/lib/eds-inventory`, `/var/lib/eds-voiced` and
   `~tenant/eds-ota` through the Builder, as root, with owners and SELinux labels.

**Verify:** the copy's sizes and checksums match the source; `inventory.db` passes
`PRAGMA integrity_check`.

**Undo:** start the services again.

### Step 4: The cutover

Disruptive for every tenant: no tenant network or workload until each is back.

**Run:**

```bash
# dv02hyp002p02: workloads down and not to start at boot
qm set 2080 --onboot 0 && qm shutdown 2080
systemctl disable --now deevnet-tenant-egress-agent.timer   # on dv02hyp002p02
# Merge the cutover inventory PR, then:
make switch                                  # gi1/0/13 to [99]: dv02hyp002p02 off 50 and 51
make proxmox-net LIMIT=dv02hyp004p01 TAGS=all   # transit, underlay, routing, egress, FRR
make fabric-apply                            # deevnet-tenant-fabric, on dv02hyp004p01
ansible-playbook playbooks/site.yml --limit dv02prv001v01   # deevnet.mgmt: the API to the new node
make opnsense                                # the rule to the tenant hypervisor's API
make reconcile NAME=--all
ansible-playbook playbooks/tenant-egress-agent.yml          # deevnet.net
```

**Verify:**

1. `dv02hyp004p01` holds `10.20.50.22` and `10.20.51.22`; the core router reaches `10.20.50.22`, and `dv02hyp002p02` no longer answers there.
2. The API's `/readyz` is ready.
3. `eds` and `mabell` have their zone, VNet and VRF on `dv02hyp004p01`; a second `make reconcile NAME=--all` repairs nothing.
4. The egress agent has written each tenant's VRF route.
5. `segment-check.sh` passes.

**Undo:** [Undo the cutover](#undo-the-cutover)

### Step 5: eds

**Run:**

1. `eds`' state: remove the Grafana entries from the old organisation, which CHG-0128's rebuild
   of `dv02obs001v01` replaced (`terraform state rm` of `grafana_folder.eds` and the three
   `grafana_dashboard`s). Then a plan shows them to create and nothing else changing.
2. `terraform apply -replace=deevnet_workload.services`, then a plain `terraform apply` for the dashboards.
3. Carry the image tarball to the new VM on a temporary disk through `dv02hyp004p01`, and load it.
4. Copy the data back, then `make -C deploy kit-env tls-files units` (not `load`).

**Verify:** `eds-services` runs on `dv02hyp004p01` as VMID 2080; the seven services are active;
the inventory has as many records as before, and voiced lists the library; the console answers
at its name; the devices reconnect to the broker; the dashboards show in Grafana.

**Undo:** [Undo a workload](#undo-a-workload)

### Step 6: Clear dv02hyp002p02

**Run:** `qm destroy` 2080 on `dv02hyp002p02`. The tenant template and the node's own
SDN objects leave with the node, in its retirement.

**Verify:** `qm list` on `dv02hyp002p02` shows only the tenant template.

## Verification

Every point under [Goal](#goal), checked after step 6.

## Undo

### Undo Step 1

Revert the port and bridge PRs and run `make switch` and `make proxmox-net` again; remove the
template and the API's token from `dv02hyp004p01`.

### Undo the cutover

Until step 6: stop the egress agent on `dv02hyp004p01`; revert the cutover PR; run `make switch`,
`site.yml --limit dv02prv001v01` and `make opnsense`; enable the egress agent on `dv02hyp002p02`
and start VM 2080 there, with `onboot` back to 1. The tenant networks are still on
`dv02hyp002p02`, untouched.

### Undo a workload

Until step 6: destroy the new VM, and the old one is the undo, with the whole cutover undone.
After step 6: rebuild it again by replace; `eds`' data is copied from the Builder.

## To close

**This change closes when every item below is done.**

- [x] Step 1: dv02hyp004p01 prepared (port, bridge, access, API token, template)
- [x] Step 2: cdeever and tdemo removed
- [x] Step 3: eds' data and images ready
- [x] Step 4: cutover; the API, fabric and egress on dv02hyp004p01
- [x] Step 5: eds-services on dv02hyp004p01, data and dashboards back
- [x] Step 6: the old workload destroyed
- [x] Verification: health watcher all well, `make discover` no drift, `segment-check.sh` passes
- [x] Hypervisor Storage plan: the tenant move and tenant placement marked done

## Outcome

*Completed after the change has run.*

| When | Steps | What happened |
|---|---|---|
| 2026-12-23 | 1 | gi1/0/7 trunks 50 and 51 tagged, 99 untagged (`switch-vlans.yml` with only that port in `-e switch_ports`; the switch's CLI cannot run in check mode). `deevnet-api@pve!tenants` issued on `dv02hyp004p01` by hand, `privsep` 1 as on `dv02hyp002p02`, its secret written straight into the deevnet_api vault as `vault_deevnet_api_proxmox_token_secret_dv02hyp004p01`; it reads `/nodes` and the node's storage. `proxmox-access,isos`: the four tenant roles and eight ACL entries, idempotent on a second run; both Fedora ISOs were already there. `vmbr0` VLAN-aware (`2-4094`), address and gateway kept. `fedora-tenant-44-1.7` built as VMID 100 on `local-lvm` in 10 minutes |
| 2026-12-23 | 2 | OpenBao opened for the work session first: the API answers 503 while it is sealed. `make remove-tenant` for `cdeever` (workloads `backend`, `oracle`, `postgres`, VMs 2160–2162) and then `tdemo` (`backend`, VM 2040): each deleted its workloads and the tenant, and purged its state. Checked after: the registry holds `eds` and `mabell`; `dv02hyp002p02` runs only `eds-services` beside the template; its SDN has only the `eds` and `mabell` zones and VNets; neither removed tenant's zone resolves. The API's token for `dv02hyp004p01` is committed, still encrypted, in inventory #210 |
| 2026-12-23 | 3 | The images were not rebuilt: the eight already running on the old VM (`eds-inventory`, `-voiced`, `-console`, `-nowplayd`, `-scribe`, `-scribe-base`, `-lightd`, `-palette`) were saved, one `podman save` each, so the new VM runs exactly what the old one did. The seven services stopped at 14:15Z; `eds` down from then. The data (`/var/lib/eds-inventory`, `/var/lib/eds-voiced`, `~tenant/eds-ota`, `/opt/eds` and the seven unit files) taken as one tarball with SELinux labels and xattrs. Both written to a temporary disk on the old VM, carried from `dv02hyp002p02` to the Builder over the management segment (not through the core router), checksummed, and the disk freed. `inventory.db` passed `PRAGMA integrity_check` |
| 2026-12-23 | 4 | VM 2080 `onboot` 0 and stopped; the egress agent's timer disabled on `dv02hyp002p02`. Inventory #210 (the token) and #209 (the cutover) merged. `make switch` only adds VLANs to a port, so 50 and 51 were taken off gi1/0/13 by hand on the switch's CLI and saved; `dv02hyp002p02` stopped answering on `10.20.50.22`. `proxmox-node-network.yml` with all tags on `dv02hyp004p01`: `.22` on `vmbr0.50` and `vmbr0.51`, the transit default route, the management source rule, FRR. `make fabric-apply` added five resources (state in fabric #21). The API's play pointed it at `https://10.20.99.24:8006`; `make opnsense` plans firewall changes only, so the rule was applied with `firewall_apply=true`, and it also removed the inactive standby Builder's stale DHCP reservation, as expected. The first `make reconcile NAME=--all` failed at the network step: PVE 9.3 answers 400 "could not find zone", not 500, for an absent SDN zone. Fixed in the API (#98) and released as v0.34.0 with `make release`; then both tenants reconciled, and a second reconcile repaired nothing. `eds` and `mabell` have their zone, VNet and VRF on `dv02hyp004p01`. The egress agent there wrote each VRF's default route via `10.20.50.1`; both tenant gateways answer from the Builder |
| 2026-12-23 | 5 | The four stale Grafana entries removed from `eds`' state. The first `-replace` destroyed the old record and failed building the new VM: 403, `VM.Config.HWType` on `/vms/2080`. The API sets `scsihw` on each new workload since the VM profile, and `DeevnetTenantBuilder` never had that privilege; no workload had been built since. Added in inventory #211, applied with `proxmox-access`, and the next apply made VMID 2080 on `dv02hyp004p01` at `10.20.130.10`, MAC `02:de:20:00:08:20`, `virtio-scsi-single`; the folder and three dashboards were back in organisation 3; a plan after showed no change. The images and data were carried on a temporary disk through `dv02hyp004p01`. The guest saw three tarballs corrupt on the first try because the disk was still mounted on the host; it was unmounted, checked clean and attached again, and every checksum then matched. Eight images loaded, with the same IDs as before; data restored with its owners and labels. `make units`' last step, opening http and https in firewalld, was run by hand. The seven services are active; `inventory.db` integrity ok with the same counts (albums 3665, artists 1912, holdings 3665, studio albums 16048, discographies 1199); the console answers 200 at its name with a certificate that chains to the root; `lightd`, `nowplayd`, `voiced` and `console` are back on the broker beside the devices' relays. `eds`' services back at 15:08Z |
| 2026-12-23 | 6 | `qm destroy 2080 --purge` on `dv02hyp002p02`; it holds only the tenant template. The health watcher reports all well; `make discover` shows no network or pin drift (the catalog's Deevnet API row still says v0.33.0) |
| 2026-12-23 | Verification | `segment-check.sh` from a laptop: DVNTM-TD 38 passed, 0 failed, reaching `eds`' workload on 22; DVNTM-IOT 18 passed, 0 failed, refused it. Complete |
