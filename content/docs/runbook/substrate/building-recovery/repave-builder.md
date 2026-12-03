---
title: "Repave the Builder"
weight: 20
---

# Repave the Builder

Reinstall the hardware Builder, `dv00bld001p01`, from scratch. It is the one host that cannot
network-boot itself, so a second builder does it: the
[standby builder](/docs/runbook/substrate/lifecycle/standby-builder/), a VM on the management
hypervisor, stands in for the Builder, network-boots it with the builder kickstart, and then applies
the full builder configuration to it. This page calls it the temporary builder, its role here.

**This is the planned path, for a Builder that is still there to help.** The standby builder is kept
running between repaves and brought current before this starts; if it is gone, it is built again
first, from the Builder. If the Builder is already gone, or the management hypervisor is, start from
a bare machine instead:
[Build the Builder](/docs/runbook/substrate/building-recovery/build-the-builder/).

| | |
|---|---|
| Temporary builder | `dv02bld001v01`, the [standby builder](/docs/runbook/substrate/lifecycle/standby-builder/): a management-hypervisor VM on `dv02hyp001p01`, 10.20.99.97, one 320G disk, installed over the network from the Builder. Kept running between repaves since 2026-11-27 ([CHG-0092](/docs/changes/2026/0092-builder-repave-f44/)), patched with the service VMs. If it is gone, it is built again first, as in [CHG-0091](/docs/changes/2026/0091-temporary-builder-f44/) |
| Target | `dv00bld001p01`: the AOOSTAR N1 PRO, 10.20.99.95, management NIC `enp4s0` (inventory `eth0`) |
| Install | Fedora, from the builder kickstart (`builder-node-<release>.ks`), over UEFI PXE |
| Configuration | `deevnet.builder` `site.yml`: `base`, `workstation`, `artifacts`, `bootstrap` |

The Builder is repaved once per Fedora release, as part of the scheduled rebuilds that
[Resiliency](/docs/policies/risk-management/resiliency/#rebuilds-are-exercised-on-a-schedule)
requires, and whenever it is lost. This is how the Builder in service was built: over PXE, from the builder VM. The network-boot
mechanics it shares with any PXE build, and their failure modes, are in
[Build a Management-Hypervisor VM → Approach B](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/#approach-b--pxe-netboot).

---

## Before you start: what the install destroys

The kickstart runs `clearpart --all`, so **every disk in the Builder is wiped**. Nothing on it
survives unless you move it off first:

| On the Builder | What to do |
|---|---|
| `/srv/dvnt` checkouts | Re-encrypt every vault (`make vault` in the inventory), then commit and push every branch. Local-only work is lost |
| Other work under `/srv` and `/home` | Copy off anything not in a remote repository |
| `/opt/omada-controller-backup` | The off-host copy of the Omada snapshot ([Omada Controller Recovery](/docs/runbook/substrate/recovery/omada-controller-recovery/)); the original is on `dv02nms001v01`. The cold-fallback controller in `/opt/omada-controller` is empty, and nothing in it needs keeping |
| `/srv/dvnt/migration-logs` | The router's saved `config.xml` copies, written before each firewall apply: the fastest way to [rebuild the core router](/docs/runbook/substrate/recovery/rebuild-core-router/). They hold the router's secrets, so keep them somewhere private |
| `/srv/deevnet-http` (artifacts) | Nothing. The `artifacts` role stages them again, which needs internet access |

Two things are **not** on the Builder: the operator's SSH key is forwarded from their own
machine, and the vault password is typed at each run.

While the Builder is down, the temporary builder is the site's Ansible control node: automation runs
from it, and you reach it from a machine on the trusted segment.

---

## Step 1: Stand up the temporary builder

`dv02bld001v01` is declared in inventory, with its identity allocated (VMID 202), and inactive
between repaves. First make it active
([Inventory Lifecycle → Inactive hosts](/docs/runbook/substrate/lifecycle/inventory-lifecycle/#inactive-hosts)):
move it back into the groups its comment in `hosts.yml` lists, and put `10.20.99.97/32` back in
`openbao_ansible_cidrs`. Apply its DNS record and DHCP reservation with `make dns` and `make dhcp` in
`deevnet.net`, so it takes its address at first boot, and its MAC-pinned GRUB config on the Builder
with the `grub-mac` tag.

Then build it by network boot from the Builder, with the same kickstart the Builder will be repaved
with: `proxmox_vm` creates the empty VM (`source: pxe`) and waits while anaconda installs it
([Build a Management-Hypervisor VM → Approach B](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/#approach-b--pxe-netboot)).
Building it this way rehearses the repave on a VM before the Builder goes through it.

```bash
cd ansible-collection-deevnet.mgmt
ansible-playbook playbooks/site.yml --limit dv02bld001v01 --tags vms
```

**Throttle it before it downloads.** The install comes from the Builder on the management segment,
but everything after it (the package update and the artifacts) comes from the internet through the
core router, which bulk transfers have hung
([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/)). Before going on, limit the
VM's NIC on its hypervisor, with the operator at the router's console:

```bash
qm set 202 --net0 virtio=<mac>,bridge=vmbr0,rate=5
```

Bring its packages up to date (`dnf upgrade --refresh`, then reboot): the install tree is the
release's original media. Then clone the repositories into `/srv/dvnt` on it and apply the builder
roles to it alone:

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit dv02bld001v01
```

That stages the artifacts (install tree, kickstarts, the `a_autoprov` public key) under `/srv` from
upstream, about 30G, and starts its TFTP server. Always pass `--limit`: every builder group also
contains the Builder. Then lift the throttle: the same `qm set` without `rate=5`.

**Log in once from a terminal before anything else uses the account.** The `workstation` role
creates each dev user with a starting password equal to its user name, already expired, so the
console works when the network does not. The first login, even with a key, must set a new
password, and a login with no terminal (a script, `rsync`) fails until it has.

**Forward your SSH agent to it.** Plays run from the temporary builder reach other hosts with the
operator's key, which stays on the operator's own machine. The client must forward its agent to
the temporary builder by name, not only to the Builder: `ForwardAgent yes` for `dv02bld001v01` in
`~/.ssh/config` (on Windows, `C:\Users\<you>\.ssh\config`, with the OpenSSH Authentication
Agent service running). On the temporary builder, `ssh-add -l` lists the key when it works.

**Install the collections at the user level.** Plays in one collection use roles and plugins from
the others (the switch's connection plugin is `deevnet.net`'s), which each collection's
`make publish` installs under `~/.ansible/collections`. Run it in `ansible-collection-deevnet.net`
and `ansible-collection-deevnet.builder` on the temporary builder.

**Make `/srv/discovery` by hand.** `make discover` writes its report there, and only the update
watcher's role creates it, which runs on the Builder alone. On the temporary builder:
`sudo install -d -o <you> -g <you> -m 2750 /srv/discovery`.

Then carry off what the [table above](#before-you-start-what-the-install-destroys) lists, from
the Builder to the temporary builder over the management segment, and check that a play run from
the temporary builder reaches the Builder:

```bash
ansible-playbook playbooks/site.yml --check --limit dv00bld001p01 --tags operator-env
```

A whole `site.yml --check` does not finish yet: several roles read the output of commands that
check mode skips.

---

## Step 2: Point network boot at the temporary builder

In inventory:

1. **`host_vars/dv00bld001p01.yml`**, `env.interfaces.eth0`:
   - `pxe_boot.tftp_server: "10.20.99.97"`
   - `pxe_boot.boot_file: "grubx64.efi"`. The kickstart only lays out a UEFI system (`/boot/efi`,
     no `biosboot`), so the Builder must network-boot in UEFI mode. Inventory's usual value,
     `pxelinux.0`, is the legacy BIOS loader.
   - Move the `artifacts` and `pxe` entries of `dns.cnames` to `dv02bld001v01`. The kickstart and
     the install tree are fetched through `artifacts.mobile.deevnet.net`.
2. **`group_vars/bootstrap_nodes.yml`**: add a `bootstrap_grub_mac_configs` entry for
   `dv00bld001p01`. Copy the existing entry, with the MAC taken from
   `hostvars['dv00bld001p01'].infrastructure.interfaces.eth0.mac`.

Apply it:

```bash
cd ansible-collection-deevnet.net
make dns
make dhcp

cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit dv02bld001v01 --tags grub-mac
```

Moving the `pxe` CNAME also moves the management subnet's `next_server`: `make dhcp` sets it to
the address of whichever host carries `pxe`, here `10.20.99.97`. UEFI firmware reads it rather than
option 66 ([Bootstrap Role → Subnet-Level Settings](/docs/platforms/management-plane/builder-node/bootstrap-role/#subnet-level-settings)). The run reports
`management: ["next_server: '10.20.99.95' -> '10.20.99.97'"]`; if it does not, the CNAME did not move.

Check before booting anything: `dig +short artifacts.mobile.deevnet.net` resolves to
`dv02bld001v01`, and `curl -I http://artifacts.mobile.deevnet.net/kickstart/` answers from it.

---

## Step 3: Network-boot the Builder

On the Builder's console, choose a **UEFI** network boot from `enp4s0`, the management NIC. Watch
the boot chain on the temporary builder, as in
[The boot chain](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/#the-boot-chain).
The install is unattended and ends with the host fetching `keys/ssh/a_autoprov_rsa.pub`.

**Stop it reinstalling.** The MAC-pinned GRUB config boots straight into the install, so before the
Builder's next network boot, either set its firmware to boot from disk first, or remove its
`bootstrap_grub_mac_configs` entry, re-run the `grub-mac` tag and delete its leftover `grub.cfg-*`
files on both builders (Step 5)
([After the install](/docs/runbook/substrate/building-recovery/build-management-hypervisor-vm/#after-the-install)).

The installed host comes up on its DHCP reservation, `10.20.99.95`, with the hostname
`builder-node`. Confirm `ssh a_autoprov@10.20.99.95` works; a failed key fetch leaves a host that
looks healthy and cannot be reached.

---

## Step 4: Apply the full builder configuration

From the temporary builder:

```bash
cd ansible-collection-deevnet.builder
ansible-playbook playbooks/site.yml --limit dv00bld001p01
```

This applies `base` (identity, static address), `site_trust` and `ssh_known_hosts` (the site's root
CA and every host's SSH keys, from inventory: [SSH Host Keys](/docs/runbook/substrate/lifecycle/host-keys/)),
`workstation` (operator accounts and tools),
`artifacts` (stages everything again, from the internet over its upstream NIC) and `bootstrap`
(TFTP only; dnsmasq stays off).

**`bootstrap` writes the Builder's own reinstall config onto the Builder.** Its
`bootstrap_grub_mac_configs` entry is still in inventory until Step 5, and the role renders a file
for every entry, on every builder it runs on. Step 5 deletes it. Left behind, it reinstalls the
Builder the next time the Builder network-boots while it serves network boot itself.

It does **not** recreate the Omada cold fallback: the Builder is not
in `network_controllers` unless it has been put back there for a recovery.

---

## Step 5: Hand network boot back

1. Revert the Step 2 inventory edits: `pxe_boot` back to `10.20.99.95` and its previous boot file,
   the `artifacts` and `pxe` CNAMEs back on `dv00bld001p01`, and the `grub-mac` entry removed.
2. Apply them with `make dns` and `make dhcp` in `deevnet.net`.
3. Check that the `make dhcp` run reported the management subnet's `next_server` moving back to
   `10.20.99.95`. It follows the `pxe` CNAME; nothing is set by hand.
4. **Delete the Builder's boot files on both builders.** `bootstrap` never deletes them, and both
   builders hold them: the temporary builder from Step 2, the Builder from Step 4. Delete every
   case and separator variant, for both of the Builder's MACs (`eth0` and `eth1` in its host vars),
   on each:

   ```bash
   # On dv00bld001p01, then on dv02bld001v01
   sudo find /srv/tftp -maxdepth 2 -iname 'grub.cfg-c8?ff?bf?06?5a?5[9a]' -print -delete
   ```
5. **Prove nothing is left:** `make discover` in `deevnet.mgmt`. Its **Network drift** section reads
   both builders' TFTP roots and must report `0 network drift`. It also catches a reservation or DNS
   record the Step 2 edits left behind.
6. Clone the repositories into `/srv/dvnt` on the Builder, and put back anything carried off.
7. Leave `dv02bld001v01` running as the standby builder
   ([Keeping it ready](/docs/runbook/substrate/lifecycle/standby-builder/#keeping-it-ready)).
   Clean up what the repave left on it: carried-off copies of the Builder's work, and any change it
   took for this repave alone.

### The watchers and Claude's patch tools

**Install the collections at the user level on the Builder too.** The temporary builder had them
for this repave; the new Builder needs them for every play that uses another collection's roles or
plugins, `make discover` among them.

**Step 4 brought them back on the Builder, with the same key.** The update and health watchers'
SSH key comes from the vault (`vault_update_watch_private_key`), so every host's pin still holds
and nothing is pushed out again. `site.yml` also registered `deevnet-patch` and the `patch-status`
skill in each operator's Claude Code. On the Builder:

```bash
cd /srv/dvnt/ansible-collection-deevnet.net && make publish       # the switch's connection plugin, for make discover
cd /srv/dvnt/ansible-collection-deevnet.builder && make publish   # the roles deevnet.mgmt's plays use
make update-watch-now    # every host answers
make update-watch-ack    # clear any "did not answer" news from before
```

Then start a Claude Code session and ask "what needs patching?" (`make patch-mcp-test` checks the
server alone). [Patch Tools for Claude](/docs/runbook/substrate/lifecycle/patch-tools-for-claude/)
has the rest.

**Without the key in the vault,** the Builder makes a new one and every host still trusts the old
one, so all of them show as not answering. Pin the new key with `make update-watch` here and
`ansible-playbook playbooks/site.yml --tags update_check` in `deevnet.mgmt` (after `make publish`
here, so `deevnet.mgmt` finds the role).

---

## Verify

- `ssh a_autoprov@dv00bld001p01.mobile.deevnet.net` works.
- From the new Builder, `ssh -o BatchMode=yes a_autoprov@dv02prv001v01.mobile.deevnet.net true`
  works with no prompt: it trusts every host from the inventory's record.
- The **Artifact server** row and the **PXE infrastructure** checks in
  [Verify Site](/docs/runbook/substrate/building-recovery/build-verification/) pass against the
  Builder.
- `dig +short artifacts.mobile.deevnet.net` resolves to `dv00bld001p01` again.
