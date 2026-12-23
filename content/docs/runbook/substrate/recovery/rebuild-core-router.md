---
title: "Rebuild the Core Router"
weight: 4
---

# Rebuild the Core Router

Bringing `dv02cor002p01` back after a fresh OPNsense install: a failed disk, replaced hardware, or a
configuration beyond [console recovery](/docs/runbook/substrate/recovery/console-recovery/core-router/).
OPNsense is installed by hand from USB, and in normal service it is upgraded in place
([Patching](/docs/runbook/substrate/lifecycle/patching/)), so this is the path for when the box
itself is lost.

Everything the router does is declared in inventory and applied over its API by the `deevnet.net`
collection, from the control host. The one thing automation cannot create is its own way in: an
API key. That is what decides the route below.

| You have | Route |
|---|---|
| A saved `config.xml` and a second box to build while the router keeps running: new hardware, or a hot spare | [Build a spare on the bench](#build-a-spare-on-the-bench), then swap the cables. The fastest way back, and the one to use for replaced hardware |
| A saved `config.xml` from this router | [Restore it](#restore-a-saved-configuration), then reconcile. The API key, interface assignments and everything else come back with it |
| Nothing saved | [Build from nothing](#build-from-nothing): a new API key, then every role in order |

Saved configurations live in two places:

- **On the router**, in `/conf/backup`: one per change. Gone if the disk is.
- **In the inventory**, at `backups/mobile/dv02cor002p01/config.xml.vault`: the whole configuration,
  encrypted with the inventory vault password. Every `make` target in `ansible-collection-deevnet.net`
  that writes to the router writes it at the end of the run; `make backup-router` writes it on
  demand, after a change made by hand. Each backup replaces the file, and git history holds the
  earlier ones. It is in the repository, so it survives a
  [Builder repave](/docs/runbook/substrate/building-recovery/repave-builder/).

---

## Build a spare on the bench

The router has no PXE, so a new box is installed from USB. Done this way, the whole build happens
off the network while the router in service keeps running. The outage is only the cable swap.

The box is built as `dv02cor002p01` itself, not as a second router: same addresses, same API key,
same certificate. **Only one of the two may be on the site's network at a time**, because both
answer on `10.20.99.1`.

The configuration names the box's network ports, `re0` (LAN trunk) and `re1` (WAN) on the
ZimaBoard. A box whose ports have other names would boot into the console's interface assignment
prompt, so `make router-spare-config` renames them on the way: an Intel box's ports are `igc0`,
`igc1` and so on.

You need two USB sticks, one for the installer and one for the configuration, plus a monitor and
keyboard for the box.

1. **Installer stick.** Write the current release's `vga` image from
   [pkg.opnsense.org/releases](https://pkg.opnsense.org/releases/) to the first stick. Check it
   against the release's `checksums` file and its `.sig` with the release's public key. The
   download crosses the core router, so throttle it
   ([A download across the router](#a-download-across-the-router)).
2. **Configuration stick.** Take a fresh backup and merge its pull request: the next command reads
   the inventory's `origin/main`. Then, with the second stick in the Builder:

   ```bash
   cd ansible-collection-deevnet.net
   make backup-router                                            # then merge its inventory PR
   make router-spare-config DEV=/dev/sdX                         # IFMAP='re0=igc0 re1=igc1' is the default
   ```

   It asks for the vault password and prints how many port names it renamed and the interface
   assignments the box will boot with: WAN on the new WAN port, LAN on `<new>_vlan99`. It checks
   that the device is a USB disk, asks for its name to be typed back, erases it, and writes
   `conf/config.xml` to a FAT32 partition labelled `OPNCONF`. The plaintext goes only to the
   stick.
3. **Install.** Both sticks in the box, boot from the installer stick (the firmware boot menu, or
   set USB first). At *"Press any key to start the configuration importer"*, press a key and pick
   the configuration stick's disk (`da1` or similar; the importer lists them). Let the live system
   finish booting: its console banner shows the router's own assignments. Log in as `installer`
   (password `opnsense`), or, if the imported configuration refuses that, as `root` with the
   router's password and run `opnsense-installer`. Install to the internal disk; this erases
   whatever OS it shipped with. Remove both sticks, reboot.
4. **Wipe the configuration stick** in the Builder: `make router-spare-wipe DEV=/dev/sdX`. It
   holds the router's private keys.
5. **Bring it level with the router in service, still off the site's network.** Cable only its
   WAN port, to a LAN port on the edge router: it takes an address there and reaches the
   internet, without touching the site. From the console: option 12 to update to the version the
   router in service runs, then option 8 (shell) and `pkg install -y` each plugin the router in
   service has (`os-wol` at least). Check with `pkg info | grep ^os-` against the router in
   service.
6. **Label the ports.** Work out which physical port is which name: with the box running, plug a
   cable into one port at a time and see which reports `status: active` in `ifconfig`. Label the
   LAN and WAN ports on the case.
7. **Swap.** Under a change record, as it takes the site down: shut the old router down, move its
   WAN cable and its LAN trunk cable to the labelled ports, power the new one up. Then
   [reconcile to inventory](#restore-a-saved-configuration) (Step 4 and Step 5 there) and
   [verify](#verify). The way back is the same cable move in reverse; the old box was not changed.

After a swap to hardware with new MAC addresses, update `host_vars/dv02cor002p01.yml` in the
inventory. The edge router sees a new DHCP client on its LAN, and the site's hosts relearn the
gateway's MAC address within a minute or two.

### A download across the router

Bulk transfers across the core router have hung it
([INC-0005](/docs/incidents/2026/0005-core-router-hang-during-rebuild/)), even throttled. Until
the Intel box is in service, fetch an image of several hundred megabytes in ranged chunks
(`curl -r START-END --limit-rate 4M`) of about 40 MB, pausing between them, and check the router
answers (`curl -k https://10.20.99.1`) after each. Or fetch it on a computer that does not route
through the core router.

---

## Restore a saved configuration

1. **Install OPNsense from USB** on the router
   ([Build Network → Core Router](/docs/runbook/substrate/building-recovery/build-network/#core-router)).
   Use the same hardware or the same NIC names (`re0` LAN, `re1` WAN): the configuration refers to
   interfaces by name. On hardware with other names, use
   [Build a spare on the bench](#build-a-spare-on-the-bench) instead, which renames them.
2. **Decrypt the inventory's copy**, on the laptop or any machine with the inventory and the vault
   password. The plaintext holds the router's private keys: delete it once the router has taken it.

   ```bash
   cd ansible-inventory-deevnet.mobile
   ansible-vault decrypt --output config.xml backups/mobile/dv02cor002p01/config.xml.vault
   ```

3. **Reach the web UI** on the installer's default LAN (a laptop cabled to `re0`), and restore the
   saved `config.xml` from the configuration backup page. The router reboots into the restored
   configuration, on `10.20.99.1` and every VLAN.
4. **Reconcile to inventory.** The file is as old as its last save, so bring the router forward to
   declared state, reading each report rather than trusting `changed=0`:

   ```bash
   cd ansible-collection-deevnet.net
   make opnsense                                                  # reports firewall drift, writes the rest
   ansible-playbook playbooks/opnsense.yml -e firewall_apply=true # only if the report shows drift
   ansible-playbook playbooks/wol.yml
   ```

5. **Reconcile each tenant**, so the router's resolver forwards every tenant zone the API holds
   ([Tenant Admission → Operator-only calls](/docs/runbook/substrate/tenant-admission/#operator-only-calls)).

The vault needs no change: the restored configuration carries the API key the vault already holds.

---

## Build from nothing

This path has not been run: the router in service was built in
[CHG-0001](/docs/changes/2026/0001-flat-network-to-vlans/) and has been carried forward since. What a
fresh router needs, in order:

1. **Install OPNsense from USB**, and at the console assign `re1` as WAN (DHCP from the edge router)
   and a VLAN 99 interface on `re0` as LAN, at `10.20.99.1/24`. The switch trunk's native VLAN is the
   unrouted blackhole VLAN, so an untagged LAN on `re0` would be unreachable.
2. **Create an API key** in the web UI for the automation user. OPNsense generates it; it cannot be
   supplied. Put the key and secret into `group_vars/routers/vault.yml` as `vault_opnsense_api_key`
   and `vault_opnsense_api_secret`, then `make vault`, commit and **push** before going on.
3. **Install the `os-wol` plugin.** No role installs plugins.
4. **Apply every role:** `make opnsense` in `deevnet.net`. It creates the VLAN interfaces and pauses
   while you set their addresses in the GUI (there is no API for it), then configures DNS, DHCP,
   gateways and routes. The firewall role reports only.
5. **Apply the zone policy:** `ansible-playbook playbooks/opnsense.yml -e firewall_apply=true`.
   Then remove, by hand, the stock allow rules a fresh install puts on LAN. They sit outside
   automation, and the policy is not enforced while they remain.
6. **Check the management subnet's `next_server`** is the Builder, `10.20.99.95`. The DHCP role in
   Step 4 set it from the host that carries the `pxe` CNAME
   ([Bootstrap Role](/docs/platforms/management-plane/builder-node/bootstrap-role/#subnet-level-settings)); if it is empty, no host in inventory carries `pxe`.
7. **Register Wake-on-LAN hosts:** `ansible-playbook playbooks/wol.yml`.
8. **Give the Deevnet API the new key:** in `deevnet.mgmt`,
   `ansible-playbook playbooks/site.yml --limit deevnet_api`, then reconcile each tenant.

---

## Verify

- [Segment Check](/docs/runbook/substrate/network/segment-check/) passes from each client segment.
- The **Network** checks in [Verify Site](/docs/runbook/substrate/building-recovery/build-verification/)
  pass, including a tenant zone resolving through `10.20.99.1`.
- `pfctl -sr | grep -c .` at the console shows the managed rule count the last firewall run
  reported.
