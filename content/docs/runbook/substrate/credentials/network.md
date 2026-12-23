---
title: "Network"
weight: 2
---

# Network

Rotating the credentials of the core router, the Omada controller and the shared-key Wi-Fi networks.
Every procedure here follows
[the common steps](/docs/runbook/substrate/credentials/#the-common-steps).

---

## The OPNsense API key

**One key serves both Ansible and the Deevnet API, and OPNsense accepts the old and the new together,
so nothing stops while they change.**

**Changes together:** `vault_opnsense_api_key` and `vault_opnsense_api_secret` in
`group_vars/routers/vault.yml`, read by every OPNsense role and playbook in `deevnet.net` directly, and
by the Deevnet API from its copy in OpenBao.

1. In the router's web UI, under **System → Access → Users**, add a second API key to the user that
   holds the current one. OPNsense downloads the pair once and never shows the secret again.
2. Put the pair in the vault, lock it in, and delete the download.
3. Prove it, in `ansible-collection-deevnet.net`. This reads the router's configuration through the
   API:
   ```bash
   make backup-router
   ```
4. Deploy the API, in a work session, and reconcile a tenant: `make reconcile NAME=<tenant>`.
5. Delete the old key in the web UI.

**Verify:** steps 3 and 4 still pass after step 5.

**Missing step 4** leaves Ansible working and the API unable to change the resolver or device
reservations, which shows only when a tenant next needs one.

---

## The Omada Owner

**The Owner's password can be changed only by hand**, in the controller's UI or the vendor's cloud
account: the controller's local API refuses it.

**Changes together:** the Owner's account, and `vault_omada_owner_user` / `vault_omada_owner_password`
in `group_vars/network_controllers/vault.yml`.

1. Change it in the UI, and write the same value to the vault.
2. Lock it in.

**Verify:** the Owner logs in with the new password and not the old one. The only play that uses it is
the automation user's, below.

**Meanwhile:** nothing stops.

---

## The Omada automation user

**Running its play again issues a new password, proves it, and writes it to the vault.** It logs in as
the Owner to do so.

**Changes together:** the controller's `a_autoprov` user, and `vault_omada_admin_user` /
`vault_omada_admin_password`. No role reads them today: the wireless plays moved to the Open API
client.

1. With the vault decrypted, in `ansible-collection-deevnet.builder`:
   ```bash
   ansible-playbook playbooks/omada-automation-user.yml
   ```
2. Lock it in at once. The controller already has the new password, and the decrypted vault file is
   its only copy.

**Verify:** the play checks the new login itself. Try the old one in the UI: it is refused.

---

## The Omada Open API clients

**Three separate clients reach the controller, so each is replaced without touching the others.**
Only the Owner can make one: **Global View → Settings → Platform Integration → Open API**, grant type
*Client Credentials*.

| Client | Vault variables | Read by |
|---|---|---|
| Ansible's | `vault_omada_openapi_client_id`, `_secret` (`network_controllers`) | `omada-wireless.yml`, `omada-radio-tune.yml`, the `omada_backup` role, `discover.yml` |
| The Deevnet API's | `vault_omada_api_client_id`, `_secret` (`network_controllers`) | The API, from its copy in OpenBao |
| The update watcher's, view-only | `vault_omada_watch_client_id`, `_secret` (`all`) | The `update_watch` role on the Builder |

1. Make a new client with the same role as the old one. Put its ID and secret in the vault, and lock
   it in.
2. Deploy and prove it:

   | Client | Deploy | Prove |
   |---|---|---|
   | Ansible's | Nothing: it is read on each run | `make wireless` in `deevnet.net`, which without `APPLY=1` only plans |
   | The Deevnet API's | Deploy the API, in a work session | `make reconcile NAME=<tenant>` |
   | The watcher's | `make update-watch` in `deevnet.builder` | `make update-watch-dry-run` reads the device firmware |

3. Delete the old client in the UI, and prove the new one again.

**Meanwhile:** nothing stops, as both clients work until step 3.

---

## Shared Wi-Fi keys

**Changing a shared key drops every device on that SSID until each is given the new one.**

**Changes together:** the segment's entry in `deevnet_wifi_psk` (`group_vars/all/vault.yml`), the SSID on
the controller, and every device that joins it. Per-tenant keys are not these:
[Tenant Credentials](/docs/runbook/substrate/credentials/tenant/).

1. List the devices on the SSID from the controller's client list, and say when it will change. Work
   from a wired connection.
2. Put the new key in the vault and lock it in. WPA allows 8 to 63 characters.
3. Plan, in `ansible-collection-deevnet.net`, and read the report. **It must show drift on the intended
   SSID and no other**, because the next step corrects every shared key that differs:
   ```bash
   make wireless
   ```
4. Apply it. A plain `make wireless APPLY=1` reports a changed key and does not change it:
   ```bash
   ansible-playbook playbooks/omada-wireless.yml -e omada_apply=true -e omada_reconcile_psk=true
   make backup-wireless
   ```
5. Join each device again with the new key.

**Verify:** `make wireless` reports that every shared key matches, each listed device is back, and a
device still holding the old key can't join.
