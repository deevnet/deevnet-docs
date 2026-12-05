---
title: "Build a Hypervisor"
weight: 11
aliases:
  - /docs/runbook/building-recovery/build-management-plane/
  - /docs/runbook/substrate/building-recovery/build-management-plane/
---

# Build a Hypervisor

Install and configure a Proxmox VE hypervisor, from bare metal to a node that automation can build
VMs on. It applies to a new node and to a rebuild of an existing one. The worked example is
`dv02hyp003p01`, the first node built this way ([CHG-0110](/docs/changes/2026/0110-hypervisors-hands-free/)).

This covers the **hypervisors themselves**. Putting an OS on the VMs that run on top of them is
[Build a Management-Hypervisor VM](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/).

**The install runs from the Builder with no one at the node.** `make hypervisor-install` builds the
node's installer from inventory, boots the node into it over PXE, and brings it to a node that
automation can reach. Every step after it is a play from `deevnet.builder`. Only two things need
the operator: encrypting the vault after a new token is written to it, and merging the pull
requests that record the node's token and SSH host keys.

**`dv02hyp001p01` and `dv02hyp002p02` are not yet declared for the hands-free install.** Until
they are, a rebuild of either follows the [manual install](#appendix-manual-install) at the end of
this page, then continues at [Step 3](#step-3-automation-token).

---

## Prerequisites

- **The node is declared in inventory** (`mobile/host_vars/<node>/vars.yml`):
  - the wired NIC's MAC (`infrastructure.interfaces.eth0`) and its address and DHCP reservation
    (`env.interfaces.eth0`), with the Builder as its PXE server (`pxe_boot`)
  - `proxmox_node`, and `proxmox_install_disk_serial`: the OS disk's udev `ID_SERIAL` (on NVMe it
    ends in `_1`)
  - `proxmox_install_lvm`: the OS disk's sizes from the
    [Hypervisor Storage standard](/docs/standards/hypervisor-storage/)
  - `proxmox_node_storage`: the data disk
  - `proxmox_node_access`, and `proxmox_node_pxe_first: true`
- **The node has a PXE entry that boots its own disk:** an entry in `bootstrap_grub_mac_configs`
  (`mobile/group_vars/bootstrap_nodes.yml`) with `local_boot: true`. `make hypervisor-install`
  points it at the installer only while it runs.
- **Its switch port** carries VLAN 99 untagged (`switch_ports` on the access switch).
- **Its firmware is set** for UEFI PXE, Wake-on-LAN from power-off and network-first boot. The
  settings are on the model's hardware page, for example the
  [OptiPlex 7060 Micro](/docs/platforms/hardware/compute/dell-optiplex-7060-mff/#firmware). A new
  node needs this once, at its console.
- **The vault is decrypted** ([Vault Operations](/docs/runbook/substrate/building-recovery/vault-operations/)).
  Its host vault holds `vault_pve_root_password_hash`;
  `scripts/set-root-password-hash.sh <node>` in the inventory writes it.

The node needs about 7 GB of RAM: the installer runs from memory.

---

## Step 1: Decide what survives

**An OS reinstall erases the OS disk and leaves the data disk alone.** The
[Hypervisor Storage standard](/docs/standards/hypervisor-storage/) puts each node's disks to these
uses:

| Disk | Holds | On an OS reinstall |
|---|---|---|
| OS disk (NVMe), volume group `pve` | Proxmox; `/etc/pve` (storage entries, guest definitions, API tokens); thin pool `local-lvm`; space reserved for a future storage service | Erased |
| Data disk (SATA), volume group `vg_data` | Thin pool `data` (`data-lvm`) | Untouched: the installer is pinned to the OS disk by serial |

**Guests are rebuilt from code, never restored.** `/etc/pve` is not backed up and not restored. A
guest whose disk was on `data-lvm` loses its definition with the OS disk, while its volumes stay on
the data disk as orphans; [Step 7](#step-7-template-vms-and-orphans) reports them and removes them
on request. Data that matters inside a guest comes back from backup, not from the old volume.

**If the data disk is lost,** Step 2's storage role recreates its volume group and pool empty, given
`ALLOW_CREATE=1`, and everything on it is rebuilt from code.

## Step 2: Install

**The node must be off,** because Wake-on-LAN cannot wake a running node. `POWEROFF=1` shuts a
running node down over SSH first. In `ansible-collection-deevnet.builder`:

```bash
make hypervisor-install NODE=dv02hyp003p01 CONFIRM=dv02hyp003p01 POWEROFF=1
```

**This erases the node's OS disk;** the node's name twice is the confirmation. The play:

1. builds the node's installer from inventory in `deevnet-image-factory`
   (`make proxmox-pve-node NODE=<node>`). The answer file holds no secret: root is locked until
   Step 5 of this page sets its password.
2. publishes it on the Builder and **arms** the node's PXE entry to boot it
3. wakes the node and waits until it has fetched the whole installer, then **disarms** the entry
   (always, even when a step fails)
4. waits for the install, wakes the node again when the installer powers it off, and waits for SSH
5. runs `make hypervisor-bootstrap`: package repositories, `a_autoprov` with its key and sudo, the
   Wake-on-LAN setting, the boot order (network first), root's password, and the data disk's
   storage entries

It takes about 15 minutes. **On a new or replaced data disk,** run the bootstrap again with
`ALLOW_CREATE=1` to create its volume group and pool:

```bash
make hypervisor-bootstrap LIMIT=dv02hyp003p01 ALLOW_CREATE=1
```

{{< hint warning >}}
**An interrupted run can leave the node armed,** so that its next boot erases it again. Disarm it
with `make hypervisor-disarm NODE=<node>`. **"couldn't allocate initrd"** on the node's screen
means the firmware's memory is too fragmented after warm restarts: power the node off, then run
again. Both are in the [factory's install notes](https://github.com/deevnet/deevnet-image-factory/blob/main/docs/proxmox-pve-install.md).
{{< /hint >}}

**Verify:** `ssh a_autoprov@10.20.99.23 'sudo -n id -un'` prints `root`, and
`sudo -n pvesm status` lists `local`, `local-lvm` and `data-lvm` as active.

## Step 3: Automation token

**A reinstall erases the node's API tokens,** because they live in `/etc/pve`. The roles, users and
ACLs automation uses on each node are declared in inventory (`proxmox_node_access`) and applied by
the `proxmox_node_access` role. A token's secret is shown once, so the role issues a missing token
only when asked, writing it straight into the node's decrypted host vault:

```bash
make hypervisor-access LIMIT=dv02hyp003p01 ISSUE_TOKENS=1
```

| Node | Token | Stored in | Used by |
|---|---|---|---|
| `dv02hyp001p01` | `terraform-prov@pve!tf-prov-token` | `host_vars/dv02hyp001p01/vault.yml` | Packer builds, through `pve-creds` |
| `dv02hyp002p02` | `terraform-prov@pve!terraform-prov-token` | `host_vars/dv02hyp002p02/vault.yml` | Packer builds and the tenant fabric |
| `dv02hyp002p02` | `deevnet-api@pve!tenants` | `group_vars/deevnet_api/vault.yml` | The Deevnet API |
| `dv02hyp003p01`, `dv02hyp004p01` | `terraform-prov@pve!tf-prov-token` | the node's `vault.yml` | The VM survey and the health watcher |

1. **Issue the token** with the command above. It refuses an encrypted vault file. Run without
   `ISSUE_TOKENS=1`, the role creates roles and users and stops at the first missing token.
2. **Encrypt and record it straight away:** `make vault` in the inventory, then a pull request with
   the node's `vault.yml`. Until it merges, the token is only in your working tree.
3. **Hand the API's token to the API**, on `dv02hyp002p02` only:
   `ansible-playbook playbooks/site.yml --tags openbao --limit deevnet_api` in `deevnet.mgmt`. The
   build token needs no hand-off: the builds read it from the vault each run
   ([Build-Time Secrets](/docs/runbook/substrate/building-recovery/build-secrets/)).

**The automation token holds a custom role, never Administrator.** `DeevnetAutomation` is declared
once for every node in `group_vars/hypervisors.yml`, with each node's extras (USB mappings, the tenant
fabric's SDN) in its own `vars.yml` ([CHG-0037](/docs/changes/2026/0037-builds-off-openbao/)).
With privilege separation, *"effective permissions are calculated by intersecting user and token
permissions"*, so both the user and the token hold each grant. `acls_absent`, `users_absent` and
`roles_absent` remove what a node should no longer have.

**Verify:** an API call with the token from inventory returns HTTP 200.

## Step 4: SSH host keys

**A new or reinstalled node has new SSH host keys,** and the health watcher raises "host key
verification failed" for it until they are recorded. In `deevnet.builder`:

```bash
make host-keys LIMIT=dv02hyp003p01
```

It writes the keys into the inventory's `ssh/mobile/known_hosts` and prints their fingerprints:
open a pull request with that file. Once it merges, `make host-keys-install` puts them on the
builders.

## Step 5: Baseline

In `ansible-collection-deevnet.builder`:

```bash
ansible-playbook playbooks/site.yml --limit dv02hyp003p01
```

The `hypervisors` play runs these roles:
- **`proxmox_node_base`:** it asserts the node name, sets the loopback/FQDN mapping, the resolver and
  the automation account, and sets root's password from `vault_pve_root_password_hash`. On its own:
  `--tags root-password`.
- **`proxmox_node_storage`:** the data disk's storage entries, as in Step 2. It refuses to create a
  volume group unless asked, and then only on a device with no existing signature.
- **`proxmox_node_cert`:** the web UI's certificate from the site CA.
- **`proxmox_node_isos`:** it stages the Fedora DVD ISO of each release the factory builds into
  `local:iso`, from the artifact server, checked against the `.sha256` file published beside it.
  Packer's template build boots from it, and a reinstall leaves `local:iso` empty. On its own:
  `--tags isos`. The artifact server is on the management subnet, so this does not cross the core
  router.
- **`proxmox_node_access`:** as in Step 3.
- **`proxmox_node_notify`:** it sends the node's notifications (backup results, failed jobs, package
  updates) to the operator's address in the vault, `vault_proxmox_notify_email`, through an email
  target `deevnet-operator` and a rule `deevnet-all`. It disables Proxmox's built-in rule. On its
  own: `--tags notifications`.
- The subscription notice, the update check's account and the VM hardware report.

**For a new node,** also redeploy the watchers so they cover it:
`ansible-playbook playbooks/site.yml --limit dv00bld001p01 --tags update_watch,health_watch`.

**Verify:** a second run reports `changed=0`. The web UI at `https://<node>:8006` presents the site
certificate, and **Datacenter → Notifications** lists `deevnet-operator` and `deevnet-all`, with
`default-matcher` disabled. The health watcher (`health_status` in the patch tools) shows the node's
"answers" and "VM hardware report" as `ok`.

## Step 6: VLAN-aware bridge

In `ansible-collection-deevnet.net`:

```bash
ansible-playbook playbooks/proxmox-node-network.yml --tags interfaces -e target=<node>
```

This makes `vmbr0` VLAN-aware (VIDs 2–4094), so tagged guest NICs reach Platform and IoT Backend.
Management stays untagged.

- **On a node with no transit VLAN, stop here.** It declares no transit VLAN, so the role's
  `mgmt-routing`, `default-route` and `tenant-egress` tags don't apply.
- **On a tenant hypervisor**, continue with those tags in the order the role's README gives.

**Verify:** `cat /sys/class/net/vmbr0/bridge/vlan_filtering` prints `1`.

## Step 7: Template, VMs and orphans

1. **Orphaned volumes.** After a reinstall, report the guest volumes no guest owns:
   ```bash
   make hypervisor-orphans LIMIT=dv02hyp003p01
   ```
   It lists each volume, its VMID and size, and changes nothing. Rebuild the guests first: a volume
   a rebuilt guest takes back is no longer an orphan. Remove the rest once nothing on them is
   needed:
   ```bash
   make hypervisor-orphans LIMIT=dv02hyp003p01 REMOVE=1 CONFIRM=dv02hyp003p01
   ```
   Removal cannot be undone, so it needs one node named twice.
2. **Template.** In `deevnet-image-factory`, build the node's Fedora template, for example
   `make proxmox-fedora-pve1` for `dv02hyp001p01`. It boots the ISO Step 5 staged and fetches its
   credentials per run ([Build-Time Secrets](/docs/runbook/substrate/building-recovery/build-secrets/))
   from the inventory vault, so it does not wait for OpenBao.
3. **VMs.** Follow [Allocate VM Identity](/docs/runbook/substrate/building-recovery/vm-identity/) and
   [Build a Management-Hypervisor VM](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/).
   Allocated VMIDs are kept in inventory, so each VM gets back the same MAC and address.

## Verify

- `ssh a_autoprov@<node> 'sudo -n pveversion'` reports the installed version.
- `make vm-identity` in `deevnet.mgmt` reaches the node and reports no collision.
- `make hypervisor-orphans LIMIT=<node>` reports none, or only volumes you chose to keep.
- Every storage the inventory declares is active, and a VM builds and answers at its address.

---

## Appendix: manual install

For a node not declared for the hands-free install (`dv02hyp001p01`, `dv02hyp002p02`), or when PXE
is not available. It needs a monitor and keyboard on the node. Afterwards, continue at
[Step 3](#step-3-automation-token).

### Stage the installer

Write the Proxmox VE ISO the Builder staged under `isos/proxmox` to a USB stick. **Install the
version the node was running**; upgrading is a separate change
([Hypervisor Platform Uplift](/docs/roadmap/site-work/mobile/hypervisor-uplift/plan/)).

### Install

{{< hint danger >}}
**Install onto the OS disk.** On a node with a data disk, the installer may offer the data disk
first. Identify the OS disk by the `proxmox_install_disk_serial` recorded in inventory before you
confirm.
{{< /hint >}}

Boot the USB stick and run the graphical installer with these settings:

| Setting | Value |
|---|---|
| Target disk | The OS disk, identified by `proxmox_install_disk_serial`, never the data disk |
| Filesystem | ext4 |
| `swapsize` | 8 GB |
| `minfree` | 16 GB left free in the volume group |
| `hdsize`, `maxroot`, `maxvz` | Installer defaults (the node's existing layout predates the standard) |
| Hostname (FQDN) | The inventory name, e.g. `dv02hyp001p01.mobile.deevnet.net`. **A Proxmox node is not safely renamable afterwards** |
| Network | Whatever the installer detects. The next step replaces it from inventory |
| Email | Any. The node's notifications go to the address in inventory |

### Network, hostname, resolver (console)

Stage 1 of the bootstrap. It finds the management NIC by its inventory MAC, writes `vmbr0` with
the node's address, and sets the hostname and resolver. The script is at
`http://artifacts.mobile.deevnet.net/bootstrap/pve/<node>-netconfig.sh`: fetch it with `curl` if the
node already took its DHCP reservation, otherwise carry it on a USB stick. Run as root:

```bash
bash dv02hyp001p01-netconfig.sh
ip -br a show vmbr0 && curl -sk -o /dev/null -w '%{http_code}\n' https://10.20.99.1/   # 200
```

### Automation account and packages

Stage 2. It switches to the no-subscription repository, creates `a_autoprov` with its key and
passwordless sudo, and installs the packages the platform needs. Run as root:

```bash
curl -fsSL http://artifacts.mobile.deevnet.net/bootstrap/pve/dv02hyp001p01-configure.sh | bash
```

**Verify** from the Builder: `ssh a_autoprov@10.20.99.21 'sudo -n id -un'` prints `root`.

### Storage

On these nodes the data disk's layout predates the
[Hypervisor Storage standard](/docs/standards/hypervisor-storage/) (`vgbigdata` on
`dv02hyp001p01`), but it is declared in inventory the same way: Step 5's `proxmox_node_storage`
adds its storage entries back.

### Token by hand

If `make hypervisor-access ISSUE_TOKENS=1` cannot be used, issue the token as root on the node, with
privilege separation on (the default), and put the printed secret into its vault file straight
away:

```bash
pveum user token add terraform-prov@pve tf-prov-token
```
