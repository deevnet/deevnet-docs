---
title: "Services"
weight: 3
---

# Services

Rotating the credentials the management plane's services use with each other. Every procedure here
follows [the common steps](/docs/runbook/substrate/credentials/#the-common-steps), and *deploy the API*
means the command given there, in a
[work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session).

**A deploy of the API with OpenBao sealed changes nothing**, so open it before changing the other side of
a shared credential, not after.

---

## The API's operator token

**The operator token changes with one deploy.** The tenant scripts read it from the running container, so
they follow by themselves.

**Changes together:** `vault_deevnet_api_token` and the API.

1. Put the new token in the vault and lock it in.
2. Deploy the API.

**Verify:** `make reconcile NAME=<tenant>` works, and a request with the old token answers 401.

---

## The API's database password

**The database takes its password from the environment only when it is first created, so the password is
changed inside the database as well as in the vault.** A deploy alone gives the API a password the
database refuses, and takes it down.

**Changes together:** `vault_deevnet_api_db_password`, the `deevnet_api` role in PostgreSQL, and the API.

1. Put the new password in the vault and lock it in.
2. On `dv02prv001v01`, set it in the database. `\password` asks for it without echo and sends only a hash:
   ```bash
   sudo podman exec -it deevnet-api-db psql -U deevnet_api -d deevnet_api
   \password deevnet_api
   \q
   ```
3. Deploy the API at once. New connections fail between steps 2 and 3.

**Verify:** `/readyz` answers 200. The old password, typed at this prompt, is refused:

```bash
sudo podman exec -it deevnet-api-db \
  psql -h deevnet-api-db -U deevnet_api -d deevnet_api -W -c 'select 1'
```

Use that host name, not `127.0.0.1`: the database trusts its own loopback address without a password, so
any password would pass.

---

## The API's Proxmox token

**The API's token on the tenant hypervisor is its own, and Proxmox accepts two at once.** Do this as for
[a build token](/docs/runbook/substrate/building-recovery/build-secrets/#rotating-a-proxmox-token), with
these differences.

**Changes together:** the token on the node, its entries in `proxmox_node_access`
(`host_vars/<node>/vars.yml`), `vault_deevnet_api_proxmox_token_id` and
`vault_deevnet_api_proxmox_token_secret`, and the API.

1. On the node, add a token for the API's user. Note the secret; Proxmox shows it once:
   ```bash
   pveum user token add deevnet-api@pve <new-name> --privsep 1
   ```
2. Put its ID and secret in the vault and lock them in. If the vault has a
   `vault_deevnet_api_proxmox_token_secret_<node>` for the tenant hypervisor, change that one: it wins over
   the unsuffixed variable.
3. Rename the token in `proxmox_node_access`, merge, and give it its roles, in
   `ansible-collection-deevnet.builder`:
   ```bash
   make hypervisor-access LIMIT=<node>
   ```
4. Deploy the API, and run `make reconcile NAME=<tenant>`.
5. Delete the old token: `pveum user token remove deevnet-api@pve <old-name>`.

**Verify:** the reconcile passes again after step 5. **Without step 3 the new token logs in and may do
nothing**, because a separated token starts with no roles.

---

## The API's own AppRole

**A deploy renews the API's OpenBao secret ID by itself when it nears expiry, and can be told to do it
now.** The role issues a new one, starts the API on it, then destroys the old one.

```bash
ansible-playbook playbooks/site.yml --tags deevnet-api --limit deevnet_api \
  -e deevnet_api_secret_id_renew_days=400
```

The secret ID lasts 365 days, so a threshold of 400 always renews it. Nothing goes in the vault.

**Verify:** the run reports *Issue a secret ID for the API* and *Destroy the secret ID it replaces* as
changed, and `/readyz` answers 200.

---

## Ansible's OpenBao AppRole

**This login can write every OpenBao policy, its secret ID never expires, and no play replaces it.** A new
secret ID does not cancel the old one, so the old one must be destroyed.

**Changes together:** the secret ID in OpenBao, and `vault_openbao_ansible_secret_id` in
`group_vars/openbao/vault.yml`, read by the `openbao` and `deevnet_api` roles. The role ID stays.

Run this in the operator's own terminal, in the inventory repository, in a work session. The values are
read from prompts and are never on a command line:

1. Log in with the current pair, and write a new secret ID to a private file:
   ```bash
   B=https://dv02idn001v01.mobile.deevnet.net:8200/v1/auth/approle
   CA=pki/deevnet-root-ca.pem
   read -rsp 'role ID: ' R; echo; read -rsp 'current secret ID: ' OLD; echo
   T=$(printf '{"role_id":"%s","secret_id":"%s"}' "$R" "$OLD" \
     | curl -s --cacert $CA -d @- $B/login | jq -r .auth.client_token)
   F=$(umask 077; mktemp)
   curl -s --cacert $CA -X POST -H @<(printf 'X-Vault-Token: %s' "$T") \
     $B/role/ansible/secret-id | jq -r .data.secret_id > "$F"
   test "$(wc -c < "$F")" -gt 30 && echo issued
   ```
2. Put the value in the vault with `ansible-vault edit`, and lock it in.
3. Prove it, in `ansible-collection-deevnet.mgmt`: `ansible-playbook playbooks/openbao.yml`.
4. In the first terminal, destroy the old one and the file. The login lasts 30 minutes; if it has expired,
   log in again as in step 1, with the new secret ID:
   ```bash
   printf '{"secret_id":"%s"}' "$OLD" | curl -s -o /dev/null -w '%{http_code}\n' --cacert $CA \
     -H @<(printf 'X-Vault-Token: %s' "$T") -d @- $B/role/ansible/secret-id/destroy   # 204
   shred -u "$F"
   ```

**Verify:** the login in step 1 with the old secret ID gives no token, and `openbao.yml` still passes. Then
`unset R OLD T`.

**Losing both secret IDs means rebuilding OpenBao**, so don't destroy the old one until step 3 passes.

---

## The egress agent's token

**The API and the tenant hypervisor hold the same token.**

**Changes together:** `vault_deevnet_egress_agent_token`, the API, and the egress agent.

1. Put the new token in the vault and lock it in.
2. Deploy the API.
3. Deploy the agent, in `ansible-collection-deevnet.net`:
   ```bash
   ansible-playbook playbooks/tenant-egress-agent.yml
   ```

**Verify:** the agent's next run on the tenant hypervisor succeeds. With the wrong token it fails and says
*the API refused this agent's token*.

**Meanwhile:** tenants keep the egress they have. A tenant created between steps 2 and 3 gets none until the
agent's next good run.

---

## The PowerDNS API key

**Changes together:** `vault_powerdns_api_key`, PowerDNS, and the API.

1. Put the new key in the vault and lock it in.
2. Deploy PowerDNS. Its play has no tag of its own, and this selects it alone:
   ```bash
   ansible-playbook playbooks/site.yml --limit tenant_dns --tags untagged
   ```
3. Deploy the API.

**Verify:** `make reconcile NAME=<tenant>` passes.

**Meanwhile:** from step 2 to step 3 the API can't change tenants' zones. Names keep resolving, and tenants'
own DNS updates keep working: they use the tenant's key, not this one.

---

## MinIO root

**The state store and the bucket store share one root login, and the backup job uses it too.** The backup
job is the consumer that is easy to miss: it fails at its next run, not during the rotation.

**Changes together:** `vault_minio_root_user` and `vault_minio_root_password`, both stores, and the backup
job on `dv02prv001v01`.

1. Put the new value in the vault and lock it in.
2. Deploy both stores and the backup job. Each store restarts:
   ```bash
   ansible-playbook playbooks/site.yml --tags tenant-state,tenant-buckets,backup
   ```
3. Take a backup, with the drive attached: `make backup-now`.

**Verify:** `make backup-verify` passes, `make reconcile NAME=--all` passes, and a tenant can still read its
state: its keys and the API's user must have survived the change of root.

---

## The API's MinIO admin

**The same secret is the API's user on both stores.**

**Changes together:** `vault_minio_deevnet_api_secret`, both stores, and the API.

1. Put the new secret in the vault and lock it in.
2. Set it on both stores, which the role does on every run:
   ```bash
   ansible-playbook playbooks/site.yml --tags tenant-state,tenant-buckets
   ```
3. Deploy the API.

**Verify:** `make reconcile NAME=<tenant>` passes.

**Meanwhile:** from step 2 to step 3 the API can't administer state keys or buckets. Tenants' own keys keep
working.

---

## The broker's database passwords

**The role sets the reader's and the writer's passwords on every run, but never the admin's.** PostgreSQL
reads the admin password from its environment only when the database is first created. A vault edit and a
deploy report success and leave the old password in force.

**Changes together:**

| Password | Vault variable | Held by |
|---|---|---|
| Reader | `vault_vernemq_db_reader_password` | The broker's configuration |
| Writer | `vault_vernemq_db_writer_password` | The account writer on the messaging VM. The Deevnet API does not hold it |
| Admin | `vault_vernemq_db_admin_password` | The database only; the role connects over the container's local socket, which needs none |

1. Put the new values in the vault and lock them in.
2. **For the admin password only,** set it in the database, on `dv02msg001v01`:
   ```bash
   sudo podman exec -it vernemq-db psql -U postgres -d vernemq
   \password postgres
   \q
   ```
3. Deploy the broker:
   ```bash
   ansible-playbook playbooks/site.yml --tags mqtt-broker
   ```

**Verify:** the play's own check of the account writer passes, and a device reconnects. For the admin
password, `sudo podman exec -it vernemq-db psql -h 127.0.0.1 -U postgres -W -c 'select 1'` takes the new one
and refuses the old.

**Meanwhile:** the broker restarts, and every device reconnects.

---

## The broker cookie

**The cookie matters only between clustered brokers, and this site runs one.** It is a line in the broker's
configuration, but changing it on a broker that already holds state has not been tried here.

**Changes together:** `vault_vernemq_cookie`, and every broker in the cluster.

1. Prefer the messaging VM's next rebuild: change the vault value before it.
2. If it can't wait, change it, lock it in, and run `site.yml --tags mqtt-broker`.

**Verify:** the broker starts, devices reconnect, and the log bridge holds its subscription: `ok` from
`curl -s 127.0.0.1:9099/healthz` on `dv02msg001v01`.

---

## The writer keys

**Each is an SSH key pair with its halves in two places, and replacing only one leaves the API unable to
write.** The API uses one to write broker accounts and the other to write log users.

| Key | Private half (vault) | Public half (inventory) | Pinned by |
|---|---|---|---|
| Broker writer | `vault_deevnet_api_broker_writer_key` | `vernemq_writer_public_key` (`group_vars/mqtt_brokers/vars.yml`) | `--tags mqtt-broker` |
| Log writer | `vault_deevnet_api_log_writer_key` | `victorialogs_writer_public_key` (`group_vars/observability_store/vars.yml`) | `--tags log-store` |

1. Make a new pair: `ssh-keygen -t ed25519 -N ''`. Never use one pair for both writers.
2. Put both halves in the inventory in one pull request, and lock it in.
3. Pin the public half, with that key's tag:
   ```bash
   ansible-playbook playbooks/site.yml --tags <tag>
   ```
4. Deploy the API.

**Verify:** `make reconcile NAME=<tenant>` passes for a tenant with broker accounts. The pinned file holds
only the new key, because the role removes any other.

**Meanwhile:** from step 3 to step 4, accounts can't be created or changed. Those that exist keep working.

---

## The log bridge

**The bridge holds two credentials, each shared with one other service.**

| Credential | Vault variable | Shared with |
|---|---|---|
| Store token | `vault_victorialogs_bridge_token` | The log store's proxy on `dv02obs001v01` |
| Broker password | `vault_vernemq_bridge_password` | The broker's account table on `dv02msg001v01` |

1. Put the new values in the vault and lock them in. The broker password may hold only letters, digits, `.`,
   `_` and `-`.
2. Deploy the other side, then the bridge:
   ```bash
   ansible-playbook playbooks/site.yml --tags log-store     # for the store token
   ansible-playbook playbooks/site.yml --tags mqtt-broker   # for the broker password
   ansible-playbook playbooks/site.yml --tags log-bridge
   ```

**Verify:** the bridge's play confirms it holds its subscription, which proves the broker password only. For
the store token, find a device's new log line in the tenant's dashboard.

**Meanwhile:** device logs are refused until the bridge is deployed, and some may be lost. Devices are not
affected.

---

## The log store's operator token

**Changes together:** `vault_victorialogs_operator_read_token`, the log store's proxy, and wherever the
operator has saved it.

1. Put the new token in the vault and lock it in.
2. Run `ansible-playbook playbooks/site.yml --tags log-store`.

**Verify:** a query with the new token answers, and one with the old token is refused.

---

## Grafana

**The admin password is shared with the API; the secret key is Grafana's alone, but changing it breaks every
stored data source until the API writes them again.**

**The admin password** (`vault_grafana_admin_password`). The role checks it on every run and resets it when it
no longer works:

1. Put the new password in the vault and lock it in.
2. Deploy Grafana: `ansible-playbook playbooks/site.yml --tags dashboards`.
3. Deploy the API.

**Verify:** `make reconcile NAME=<tenant>` passes, and Grafana refuses the old password. From step 2 to step 3
the API can't create or repair tenants' dashboards; people stay logged in.

**The secret key** (`vault_grafana_secret_key`):

1. Put the new key in the vault and lock it in.
2. Deploy Grafana, as above.
3. At once, in a work session, have the API write every tenant's data sources again:
   ```bash
   make reconcile NAME=--all
   ```

**Verify:** a panel in each tenant's organization shows data. Until step 3, tenants' dashboards can't read
their logs or metrics.

---

## The backup key

**A new key protects new backups only: every existing archive still opens with the old key, and with nothing
else.**

**Changes together:** `vault_backup_age_identity`, the private half, and `backup_age_recipient` in
`group_vars/backup/vars.yml`, the public half. Change them in one pull request: a mismatched pair makes
backups that can't be restored, and nothing reports it until a verify.

1. Make the pair with `age-keygen`.
2. **Keep the old identity**, in the vault under another name, for as long as any archive made with it is kept.
3. Put both new halves in the inventory and lock them in.
4. Install the new public half and take a backup, with the drive attached:
   ```bash
   ansible-playbook playbooks/site.yml --tags backup
   make backup-now
   make backup-verify
   ```
5. If the old key was exposed, destroy the old archives once step 4 passes, then the old identity.

**Verify:** `make backup-verify` opens the newest archive.

**To restore an older archive,** decrypt it by hand with the old identity
([Backup and Restore](/docs/runbook/substrate/recovery/backup-and-restore/)). `make backup-restore` tries only
the current one.

---

## The watcher's GitHub token

**The token has no permissions and reads public data only, so losing it exposes nothing.** It expires on the
date set when it was made.

**Changes together:** `vault_update_watch_github_token`, and the update watcher on the Builder.

1. Make a new fine-grained token with no permissions. Put it in the vault and lock it in.
2. In `ansible-collection-deevnet.builder`, run `make update-watch`, then `make update-watch-dry-run`.
3. Revoke the old token on GitHub.

**Verify:** the dry run reads the advisories. With no token at all the watcher still runs, on GitHub's smaller
unauthenticated allowance.

---

## The hardware ID key

**Changing this key gives every drive a new ID, so it is replaced only if it was exposed.** It is not a login:
with it, someone who guesses a drive's model and serial number can confirm the guess against its published ID.

**Changes together:** `vault_hardware_id_key` in every site's inventory, and every drive ID already recorded
in the docs' [Hardware Register](/docs/platforms/hardware/register/).

1. Put the new key in the vault and lock it in.
2. Run `make discover`, and match each drive to its old ID by its host and position.
3. Replace the recorded IDs in one docs pull request.

**Verify:** a second `make discover` reports no unknown drive.
