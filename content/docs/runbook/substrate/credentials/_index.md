---
title: "Credentials"
weight: 7
bookCollapseSection: true
---

# Credentials

Every long-lived credential the substrate uses, what each one reaches, everything that reads it, and
how to replace it. When a credential must be replaced is policy
([Exposed Credentials](/docs/policies/risk-management/exposed-credentials/)); this section is how.

**A rotation that updates the issuer and misses a consumer is an outage**, so each procedure starts
with what changes together.

---

## The common steps

**Every rotation follows these steps, and each procedure gives only what is particular to its
credential.**

1. **Open a change record** ([Change Management](/docs/runbook/substrate/change-management/)). Name
   the credential, never its value.
2. **Make the new value** without displaying it, in the operator's own terminal. The comment beside
   each key in the inventory's `vault.example.yml` files says how it is generated.
3. **Lock it in:** write it into the vault, encrypt, commit, push, and merge
   ([Secrets a change produces](/docs/runbook/substrate/building-recovery/vault-operations/#secrets-a-change-produces)).
4. **Deploy it to everything in *Changes together***, in the order given. A deploy of the Deevnet API
   needs OpenBao open, in a
   [work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session).
5. **Verify both halves:** the new value works, and the old one is refused.
6. **Update the *Last exercised* column below**, and correct the procedure where it was wrong.

**Where the issuer accepts two values at once, the new one is proved before the old one is
removed.** SSH keys, Proxmox tokens, OPNsense keys, Omada clients and AppRole secret IDs allow this.
Passwords and shared tokens don't, so their consumers fail from the first deploy until the last.

**Commands run on the Builder.** Unless a procedure says otherwise, they run in
`ansible-collection-deevnet.mgmt`, with `ANSIBLE_ASK_VAULT_PASS=true` set so that the vault stays
encrypted on disk. "Deploy the API" means:

```bash
ansible-playbook playbooks/site.yml --tags deevnet-api --limit deevnet_api
```

---

## The credentials

**Ordered by what losing control of each would reach.** **Reissue** is *alone* when every consumer is
deployed by the substrate's own automation, and *both sides* when someone or something outside it
must change too. **Last exercised** is the last rotation on record: a procedure marked *Not yet* was
written from the code and has not been run.

| Credential | Reaches | Used by | Reissue | Procedure | Last exercised |
|---|---|---|---|---|---|
| The ansible-vault password | every secret in the vault, including OpenBao's unseal share 1 | Every Ansible run against the inventory, the image factory's and the fabric's builds, and the sealed device backups; the session broker's kit | Alone, but every copy changes | [Vault Operations](/docs/runbook/substrate/building-recovery/vault-operations/#changing-the-vault-password) | 2026-11-12 ([CHG-0064](/docs/changes/2026/0064-vault-rekey/)) |
| The `a_autoprov` SSH key | root on every substrate host | Every collection's `ansible.cfg`; the core router; the artifact server, which publishes the public half; the VM templates and Pi images | Alone, with an overlap | [Host Access](access/#the-automation-ssh-key) | Not yet |
| The work-session SSH key | root on every Linux substrate host, as `a_autoprov` | The session broker's SSH agent, in a work session; the `session_key` role and the artifact server, which publishes the public half; the builds that set up `a_autoprov` | Alone, with an overlap | [Slack Agent](/docs/runbook/substrate/slack-agent/#rotating) | Not yet |
| OpenBao's unseal shares | every secret OpenBao holds | `make bao-open`; the session broker's kit (share 2) | Alone | [OpenBao's Keys](/docs/runbook/substrate/building-recovery/openbao-keys/#rotating-the-shares) | 2026-11-08 ([CHG-0053](/docs/changes/2026/0053-openbao-shamir-seal/)) |
| Ansible's OpenBao AppRole | every OpenBao policy, so everything in it | `openbao` and `deevnet_api` roles | Alone, with an overlap | [Services](services/#ansibles-openbao-approle) | Not yet |
| The backup age identity | every backup | `make backup-verify` and `make backup-restore`; its public half, the `backup` role | Alone, for new backups only | [Services](services/#the-backup-key) | Not yet |
| The Deevnet API operator token | every API route, every tenant | `deevnet_api` role; the tenant scripts, which read it from the running container | Alone | [Services](services/#the-apis-operator-token) | Not yet |
| The API's tenant-token signing key | could forge any tenant's token | `deevnet_api` role | Both sides | [Tenant Credentials](tenant/#the-tenant-token-signing-key) | Not yet |
| The Transit key | the tenant secrets in the API's database | `openbao` and `deevnet_api` roles | Alone, with an overlap | [OpenBao's Keys](/docs/runbook/substrate/building-recovery/openbao-keys/#the-transit-key) | Not recorded |
| The Substrate CA key | any substrate server certificate | `deevnet.builder` `substrate_cert` role | Alone, with an offline ceremony | [Rotating](/docs/runbook/substrate/certificates/rotating/#rotate-the-substrate-ca-with-a-new-key-and-an-issuing-ca-ceremony) | Not recorded |
| The tenant service and device CA keys | any tenant service or device certificate | `openbao` role; the `tenant-service-ca.yml` and `tenant-device-ca.yml` playbooks | Both sides, with an offline ceremony | [Rotating](/docs/runbook/substrate/certificates/rotating/#rotate-a-tenant-ca-with-a-new-key-from-the-vault) | Not recorded |
| OPNsense API key | the whole core router | `deevnet.net` `opnsense_*` roles and service playbooks; the Deevnet API | Alone, with an overlap | [Network](network/#the-opnsense-api-key) | Not yet |
| Proxmox build tokens, one a node | each hypervisor | `deevnet.mgmt` VM roles and `shutdown.yml`, `deevnet.net` `proxmox_node_network`, the image factory, the tenant fabric's Terraform | Alone, with an overlap | [Build-Time Secrets](/docs/runbook/substrate/building-recovery/build-secrets/#rotating-a-proxmox-token) | Not recorded |
| The API's Proxmox token | the tenant hypervisor's guests and networks | The Deevnet API | Alone, with an overlap | [Services](services/#the-apis-proxmox-token) | Not yet |
| Proxmox root passwords | each hypervisor's console and web UI | People | Alone | [Host Access](access/#proxmox-root-passwords) | Not yet |
| Omada Owner | the controller, everything in it | People; `omada-automation-user.yml` | Alone, by hand | [Network](network/#the-omada-owner) | Not yet |
| Omada automation user | its site's configuration | No role found reading it today | Alone | [Network](network/#the-omada-automation-user) | Not recorded |
| Omada Open API clients (Ansible's, the API's, the watcher's) | the controller's configuration; the watcher's is view-only | `omada-wireless.yml`, `omada-radio-tune.yml`, `omada_backup`, `discover.yml`; the Deevnet API; `update_watch` | Alone, with an overlap | [Network](network/#the-omada-open-api-clients) | Not yet |
| MinIO root | the state store and the bucket store | `minio` role on both stores; the `backup` job | Alone | [Services](services/#minio-root) | Not yet |
| The API's MinIO admin secret | users, policies and buckets on both stores | `minio` role on both stores; the Deevnet API | Alone | [Services](services/#the-apis-minio-admin) | Not yet |
| PowerDNS API key | every tenant zone | `powerdns` role; the Deevnet API | Alone | [Services](services/#the-powerdns-api-key) | Not yet |
| Grafana admin password | every tenant's dashboards | `grafana` role; the Deevnet API | Alone | [Services](services/#grafana) | Not yet |
| Grafana secret key | the data-source secrets in Grafana's database | `grafana` role | Alone | [Services](services/#grafana) | Not yet |
| VerneMQ's database passwords (admin, reader, writer) | the broker's accounts | `vernemq` role, its broker and its account writer | Alone | [Services](services/#the-brokers-database-passwords) | Not yet |
| VerneMQ cookie | control of the broker's node | `vernemq` role | Alone | [Services](services/#the-broker-cookie) | Not yet |
| The broker-writer and log-writer keys | the broker's accounts; the log store's users | The Deevnet API; the `vernemq` and `victorialogs` roles, which pin the public halves | Alone | [Services](services/#the-writer-keys) | Not yet |
| The log bridge's store token and broker password | writing any tenant's device logs; reading every tenant's log topic | `victorialogs`, `vernemq` and `log_bridge` roles | Alone | [Services](services/#the-log-bridge) | Not yet |
| The log store's operator token | reading the substrate's logs | `victorialogs` role; the operator | Alone | [Services](services/#the-log-stores-operator-token) | Not yet |
| The API's database password | the API's records | `deevnet_api` role, its database and the API | Alone | [Services](services/#the-apis-database-password) | Not yet |
| The API's own AppRole secret ID | what the API's OpenBao policy grants | The Deevnet API | Alone, renewed by a deploy | [Services](services/#the-apis-own-approle) | Not yet |
| The egress agent's token | the fabric's egress list, read only | `deevnet_api` and `tenant_egress_agent` roles | Alone | [Services](services/#the-egress-agents-token) | Not yet |
| The factory maintenance key | every first-party tenant machine that opted in | People; each opted-in machine | Both sides | [Host Access](access/#the-factory-maintenance-key) | Not yet |
| The watchers' SSH key | a fixed read-only check on each host | `update_watch` and `health_watch`; `update_check` pins it | Alone | [Host Access](access/#the-watchers-ssh-key) | Not yet |
| The watcher's GitHub token | public data only | `update_watch` | Alone, with an overlap | [Services](services/#the-watchers-github-token) | Not yet |
| The access switch's login | the switch | `deevnet.net` `switch_vlans`, over SSH | Alone | [Host Access](access/#the-access-switch-login) | Not yet |
| The AP's standalone login | the AP, only until it is adopted | `omada-wireless.yml` with `ADOPT=1` | Alone | [Wireless AP](/docs/runbook/substrate/recovery/console-recovery/wireless-ap/) | 2026-10-06 ([CHG-0035](/docs/changes/2026/0035-exposed-credentials/)) |
| Shared Wi-Fi keys | each shared-key SSID | `omada-wireless.yml`; every device that joins | Both sides | [Network](network/#shared-wi-fi-keys) | Not yet |
| The hardware ID key | links a drive's published ID to its serial number | `discover.yml`, for every site | Alone, but every drive's ID changes | [Services](services/#the-hardware-id-key) | Not yet |
| Per-tenant credentials | that tenant | The tenant's repository, state and devices | Both sides | [Tenant Credentials](tenant/) | Varies |
| The work-session authenticator secret | with access to the Builder as the operator, a work session: OpenBao open, the vault password and the session key in use | The session broker's kit; the operator's authenticator app | Alone | [Slack Agent](/docs/runbook/substrate/slack-agent/#rotating) | Not yet |
| The Slack Agent's Claude token | the operator's Claude subscription | The Slack Agent, a user credential on the Builder from the inventory vault | Both sides | [Slack Agent](/docs/runbook/substrate/slack-agent/#rotating) | Not yet |
| The Slack Agent's Slack tokens (app and bot) | the agent's private channel: its history, and posting as the bot | The Slack Agent, user credentials on the Builder from the inventory vault | Both sides | [Slack Agent](/docs/runbook/substrate/slack-agent/#rotating) | Not yet |

The `vault_proxmox_notify_email` value in the vault is an address, not a credential. The travel router's
admin login is not in the vault and no automation uses it: change it in the router's own web UI.

---

## Known gaps

**Four rotations need a manual step or have no supported route, because the automation does not
cover them.** Each is stated in its procedure:

- No role puts a second `a_autoprov` key on hosts, or updates the key on an existing VM or Pi.
- The `deevnet_api` role does not change its database's password.
- The `vernemq` role does not change the broker database's admin password.
- The Deevnet API cannot reissue a live tenant's API token, DNS update key, log tokens or dashboard
  password.
