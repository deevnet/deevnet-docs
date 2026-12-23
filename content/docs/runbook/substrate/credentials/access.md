---
title: "Host Access"
weight: 1
---

# Host Access

Rotating the keys and passwords that log in to hosts and to the switch. Every procedure here follows
[the common steps](/docs/runbook/substrate/credentials/#the-common-steps).

---

## The automation SSH key

**The `a_autoprov` key is replaced by adding the new key to every host first, and changing the
inventory only once the new key logs in everywhere.** The inventory holds one public key,
`deevnet_autoprov_ssh_key`, and the hypervisors' role installs it as the *only* key. Changing the
variable first would lock out the old key while the new one is on no other host.

**Changes together:**

- the core router, every hypervisor, every management VM, the Builder and every Pi with the account
- `deevnet_autoprov_ssh_key` in the inventory's `group_vars/all/main.yml`
- the artifact server's published copy, `keys/ssh/a_autoprov_rsa.pub`, and the kickstarts and
  hypervisor bootstrap script rendered beside it
- the Fedora VM templates and the Pi images, which have the public key built in
- every SSH agent and key file that supplies the private half, and the known-good copy
  [Build the Builder](/docs/runbook/substrate/building-recovery/build-the-builder/) starts from

Tenants' templates and workloads don't carry this key.

**Before starting,** have console access to the core router and one hypervisor, and list the hosts.
A host that is off now keeps the old key, so note each one. The
travel router, `dv02edg001p01`, is in the inventory but has no automation account, so it is left out:

```bash
ansible 'all:!dv02edg001p01:!switches:!aps:!inactive' -m ping
```

**Steps:**

1. Make the new pair with a passphrase, as an RSA key: the published file's name and its readers
   expect one.
   ```bash
   ssh-keygen -t rsa -b 4096 -C a_autoprov -f <new key>
   ```
2. Add the new public key beside the old one, everywhere but the router:
   ```bash
   ansible 'all:!routers:!switches:!aps:!inactive' -b -m ansible.posix.authorized_key \
     -a "user=a_autoprov key='{{ lookup('file', '<new key>.pub') }}' state=present"
   ```
3. On the core router, add it in the web UI: **System → Access → Users → `a_autoprov` → Authorized
   keys**. OPNsense writes that file from its own configuration, so a key added over SSH does not
   last.
4. **Prove the new key alone, on every host.** Nothing after this step is safe until it passes:
   ```bash
   ANSIBLE_SSH_ARGS='-o IdentityAgent=none -o IdentitiesOnly=yes -o ControlPath=none' \
     ansible 'all:!dv02edg001p01:!switches:!aps:!inactive' -m ping --private-key <new key>
   ```
   With no agent, the key's passphrase is asked for on every connection; add `--forks 1` to answer
   them one at a time.
5. Change `deevnet_autoprov_ssh_key`, and merge.
6. Publish it and apply it to the hypervisors, in `ansible-collection-deevnet.builder`:
   ```bash
   ansible-playbook playbooks/site.yml --limit dv00bld001p01 --skip-tags fetched-artifacts,container-images
   ansible-playbook playbooks/site.yml --limit hypervisors
   ```
   The second run removes the old key from the hypervisors.
7. Rebuild the Fedora templates and the Pi images in use, in `deevnet-image-factory`, after deleting
   its saved copy of the old key, `build/keys/a_autoprov_rsa.pub`.
8. Load the new private key wherever the old one was loaded, and remove the old one.
9. Remove the old key from everything else, then from the router in its web UI:
   ```bash
   ansible 'all:!routers:!switches:!aps:!inactive' -b -m ansible.posix.authorized_key \
     -a "user=a_autoprov key='{{ lookup('file', '<old key>.pub') }}' state=absent"
   ```
10. Do steps 2 and 9 on each host that was off, before it is relied on.

**Verify:** step 4 passes again with the new key, and fails on every host with the old one. The
published copy matches the inventory:

```bash
curl -s http://artifacts.mobile.deevnet.net/keys/ssh/a_autoprov_rsa.pub | ssh-keygen -lf -
```

**Meanwhile:** nothing stops. A VM built from an old template, or a Pi from an old image, trusts the
old key until it is replaced.

---

## Proxmox root passwords

**A hypervisor's root password is set from a hash in that node's vault.** Automation does not use the
password.

**Changes together:** `vault_pve_root_password_hash` in `host_vars/<node>/vault.yml`, and the node.

1. In the inventory, with the vault decrypted, name every node that is to share the new password:
   ```bash
   scripts/set-root-password-hash.sh <node> [<node>...]
   ```
2. Lock it in, then apply it in `ansible-collection-deevnet.builder`:
   ```bash
   ansible-playbook playbooks/site.yml --limit <node> --tags root-password
   ```

**Verify:** the web UI takes the new password for `root@pam` and refuses the old one.

**Meanwhile:** nothing stops.

---

## The watchers' SSH key

**The update watcher and the health watcher share one key, and it can only run a fixed check on each
host, from the Builder's address.**

**Changes together:** the private key on the Builder, and the public half pinned on the Builder, every
hypervisor and every management VM.

1. If the vault holds `vault_update_watch_private_key`, replace it with a new key
   (`ssh-keygen -t ed25519 -N ''`) and lock it in. If it doesn't, the Builder made its own: delete the
   watcher's key and its `.pub` on the Builder (`update_watch_key` in the `update_watch` role), and the
   next step makes a new pair.
2. Install it, and pin it on the Builder and the hypervisors, in
   `ansible-collection-deevnet.builder`:
   ```bash
   make update-watch
   ```
3. Pin it on the management VMs, in `ansible-collection-deevnet.mgmt`:
   ```bash
   ansible-playbook playbooks/site.yml --tags update_check
   ```

Each host's file is written whole, so the old key goes as the new one arrives.

**Verify:** `make update-watch-dry-run` and `make health-watch-dry-run`, in the builder collection,
report no host they could not reach.

**Meanwhile:** between steps 2 and 3 the watchers can't read the management VMs, and a health check
that runs then reports them.

---

## The factory maintenance key

**The maintenance key is on machines the factory does not configure, so each opted-in tenant makes
the change on its own machines**
([ADR-0057](/docs/architecture/decisions/tenant-model/0057-factory-maintains-first-party-tenants/)).

**Changes together:** `vault_factory_maintenance_private_key`, `factory_maintenance_public_key` in
`group_vars/all/main.yml`, and `authorized_keys` on every machine that opted in.

1. Make the new pair: `ssh-keygen -t ed25519 -N '' -C deevnet-factory-maintenance`.
2. Put both halves in the inventory in one pull request, and lock it in.
3. Give each opted-in tenant the new public key. The tenant adds it to its machines.
4. Log in to each machine with the new key.
5. Each tenant removes the old key. **If the old key was exposed, this comes first**, and the factory
   goes without access until step 3 is done.

**Verify:** the old key is refused on every machine that opted in.

**Meanwhile:** the tenants' services are not affected.

---

## The access switch login

**The switch's password is changed on the switch, then in the vault.** Ansible logs in with it, so it
can't be left to a role.

**Changes together:** the switch's admin user, and `vault_switch_user` / `vault_switch_password` in
`group_vars/switches/vault.yml`.

1. Have the [switch's console](/docs/runbook/substrate/recovery/console-recovery/access-switch/)
   ready.
2. Put the new password in the vault and lock it in.
3. Change the user's password in the switch's web UI, and **save the configuration**: an unsaved change
   is lost at the next reboot, and the vault is then wrong.

**Verify:** SSH to the switch takes the new password and refuses the old one, and `make switch` in
`ansible-collection-deevnet.net` reports no changes.

**Meanwhile:** the network keeps forwarding. Only automation against the switch fails.
