---
title: "Tenant Admission"
weight: 8
aliases:
  - /docs/runbook/tenant-provisioning/
  - /docs/runbook/tenant/legacy-provisioning/
---

# Tenant Admission

The operator's half of creating a tenant. The operator **admits a name**; the tenant then declares
everything else itself, through the Deevnet API
([ADR-0015](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/)). The tenant's half
is [Tenant Operations](/docs/runbook/tenant/).

Admission is the only substrate act a new tenant needs. The operator never edits an inventory file
to make a tenant, and the tenant never holds a Proxmox credential, a vault password or an index.

---

## Before you start

| | |
|---|---|
| The API | `https://api.mobile.deevnet.net`, reachable from the Builder |
| A work session | OpenBao open: `ANSIBLE_ASK_VAULT_PASS=true make bao-open` from `ansible-collection-deevnet.mgmt` ([A work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session)). Admission, a Wi-Fi key rotation and every operator-only call below need it. While it is sealed the API answers 503, *OpenBao is sealed or unreachable; tenant work waits until it is opened*, and changes nothing |
| The operator token | nothing to fetch: `make admit` reads it from the running API container over SSH, and never prints it. It is also `vault_deevnet_api_token`, in the inventory's `deevnet_api` group vault, for calling the API by hand |
| The Deevnet Root CA | `ansible-inventory-deevnet.mobile/pki/deevnet-root-ca.pem`: the one trust anchor for every Deevnet site, the same for every tenant ([ADR-0031](/docs/architecture/decisions/substrate/0031-deevnet-pki/)). Tenants download it under the same name |
| The provider | the tenant installs `deevnet/deevnet` 0.5.x itself with `install-provider.sh` (on Windows, `install-provider.ps1`) from the tenant downloads ([Before You Start](/docs/runbook/tenant/getting-started/before-you-start/#getting-the-provider)). No role installs it. Before tenants will be downloading from the site, check the downloads tree is current: `deevnet.builder site.yml --tags fetched-artifacts`, the provider repo's `make stage`, the image factory's `make pi-backend-publish`, then `deevnet.mgmt site.yml --tags tenant-downloads` |

---

## 1. Admit the name

From `ansible-collection-deevnet.mgmt` on the Builder:

```bash
make admit NAME=mabell                          # or bind the Wi-Fi key to one laptop:
make admit NAME=mabell MAC=AA-BB-CC-00-11-22
```

```
admitted mabell: expires 2026-09-26T…Z, Wi-Fi DVNTM-TD
handover details: /home/<you>/mabell-admission.txt (mode 0600)
setup bundle:     /home/<you>/mabell-setup-bundle.zip (mode 0600); make bundle-copy NAME=mabell puts it on a card or stick
```

The terminal shows nothing secret. `~/<name>-admission.txt` holds everything the tenant is handed:
the enrollment token and its expiry, the API endpoint, the `DVNTM-TD` Wi-Fi key, the Deevnet Root CA's URL
and fingerprint, and the tenant's first three steps. It is written to be read and passed on by a
person.

**`~/<name>-setup-bundle.zip` is the same handover, packed for the tenant.** It holds
`<name>-setup-bundle/` with `setup-walkthrough.txt` (a welcome, the tenant's details from the
admission file, and the tenant's first steps, linking these docs), `deevnet-root-ca.pem` (the
Root CA itself, so the tenant's first download on site is verified without `-k`), and `<name>/`, a
starting point for the tenant's project laid out as [First
Apply](/docs/runbook/tenant/getting-started/first-apply/#lay-out-a-repository) suggests:
a `Makefile` (and `project.ps1` for Windows) whose `make help` says where each part runs, `firmware/`
with a starter Pico W program that `make flash` puts on the board with its Wi-Fi and broker login,
`app/` with a starter app that `make deploy` puts on the tenant's backend workload, and `infra/`,
the reference tenant [tdemo](https://github.com/deevnet/deevnet-tenant-tdemo) made the tenant's as
`make new` would, with the Root CA beside it and a line in `terraform.tfvars` for the tenant's SSH
key. The starter firmware and app talk to each other as they are: the device sends its temperature,
the app answers with a command for its LED. The project's files come from `scripts/skeleton/` in
`deevnet.mgmt`. `make admit` takes tdemo from the checkout beside `deevnet.mgmt`, and checks
it is there before it admits anyone. It is a plain zip: it is handed over in person, and the token
in it works once, for 72 hours.

The Wi-Fi key is the tenant's own `DVNTM-TD` key
([ADR-0029](/docs/architecture/decisions/tenant-networking/0029-tenant-developer-network-keys/)): a
tenant needs that network to reach the API at all, so its first key comes with the admission. `MAC=`
binds it to one laptop. When the tenant creates itself, the key becomes its own Wi-Fi key
`admission`.

| | |
|---|---|
| The name | `^[a-z][a-z0-9]{0,7}$` — it becomes a PVE SDN zone ID, a DNS label and a state-store user |
| A reserved name | refused with `400`: `home`, `mobile`, `mgmt`, `dvnt`, `dvntm`, `device`, `mqtt` and `artifacts`. A tenant's name is the second label of its site-less names, `<service>.<tenant>.deevnet.net`, so a tenant named for a site or a global alias would hold that site's or alias's names ([ADR-0040](/docs/architecture/decisions/naming-and-dns/0040-tenant-names-without-a-site/) §4). The list grows with the sites and aliases |
| The token | single-use, expires after `DEEVNET_ENROLLMENT_TTL` (72h by default) |
| A name already registered | answers `409`. Admission creates nothing but that key; it only authorizes |
| Admitting the name again | issues a new key; the one handed over before stops working. `make admit` refuses while `~/<name>-admission.txt` exists; `FORCE=1` admits anyway |
| An admission never used | `make unadmit NAME=<name>` revokes its key (`DELETE /v1/admissions/<name>`) and deletes the handover file and the setup bundle. The token itself just expires |

## 2. Hand over four things

The tenant needs exactly these, and nothing else from the substrate. All four are in
`~/<name>-admission.txt` and in the setup bundle:

1. the **enrollment token**
2. the **API endpoint**, `https://api.mobile.deevnet.net`
3. the **`DVNTM-TD` Wi-Fi key** ([§3](#3-where-the-tenant-applies-from))
4. the **Deevnet Root CA**, at `https://downloads.mobile.deevnet.net/deevnet-root-ca.pem`,
   with its fingerprint; the setup bundle carries the certificate itself

The token is bound to the name. Presenting it for a different name **spends** it and answers `401`,
so a mistyped name costs a new admission.

**The setup bundle goes over on a card or stick.** Plug the tenant's own card or USB stick into the
Builder, or one of the site's handover cards, the 4 GB microSD cards
[0E and 0F](/docs/platforms/hardware/microsd-registry/) (two USB sticks will join them once USB
sticks are inventoried), and run:

```bash
make bundle-copy NAME=<name>              # DEV=sdb if more than one card or stick is plugged in
```

It shows the card or stick and asks before it writes. It writes only to a FAT or exFAT filesystem
on a removable or USB disk of 256 GB at most that is not mounted. It labels the filesystem with the
tenant's name in capitals (`MABELL`), so the card says whose it is, adds the one zip, checks the copy
and unmounts it; it never formats.

**Beside the zip, `bundle-copy` keeps a `tools/` folder, so the tenant installs without
downloading.** It holds the versions the [tenant
downloads](/docs/runbook/tenant/getting-started/before-you-start/#tenant-downloads) serve, taken from
the Builder's tree: Terraform, the deevnet provider and its install scripts, for macOS, Linux and
Windows on amd64 and arm64, about 250 MB, laid out like the downloads site with a
`README.txt` saying how to install from it. Only what changed is written, and every file is then
checked against its checksums on the card. `TOOLS=0` leaves it out, for a small card or a tenant who
has the tools already. The tools are not secret, so `bundle-clear` leaves them for the next tenant.

**A tenant's own card or stick is theirs to keep; a site card comes back and is cleaned.**

| Whose card or stick | After the copy |
|---|---|
| **The tenant's own** | It goes with them and does not come back. What is on it is theirs to look after |
| **The site's** (0E, 0F, and the USB sticks to come) | The tenant copies the bundle off and hands it back. Run `make bundle-clear`: it deletes every setup bundle on it, zipped or unzipped, with the files and index macOS leaves beside them, and removes the label. Then it goes back in its case |

Deleted files on a FAT card can still be recovered, so wipe a site card before it leaves the site
for good.

{{< hint warning >}}
**Delivery is by hand today.** ADR-0012 §9 says the token is delivered age-encrypted to the
tenant's own key; that tooling is not built. Until it is, hand the token over on a channel you would
trust with a password, and admit close to when the tenant will apply — an unspent token is a
credential for 72 hours. Delete `~/<name>-admission.txt` and `~/<name>-setup-bundle.zip` once
they are handed over: after the first
apply the Wi-Fi key in it is the tenant's to keep, not yours.
{{< /hint >}}

## 3. Where the tenant applies from

**A tenant's applies need OpenBao open too, so they run inside a work session.** While it is sealed,
every call with the tenant's token answers 503, *OpenBao is sealed or unreachable; tenant work waits until it is opened*, and nothing changes; the tenant applies again once
the session is open.

Every apply has to reach the API, and after the first one the state store too. Give the tenant the
**`DVNTM-TD`** key, the one in the admission's `wifi`, not a shared one: that segment reaches the API, the state store,
the broker, the log store, Grafana and SSH on tenant workloads, and nothing else
([CHG-0022](/docs/changes/2026/0022-tenant-dev-network/), [CHG-0024](/docs/changes/2026/0024-tenant-dashboards/)). Guest is
internet-only and IoT cannot reach the API. A trusted seat still works, but it reaches the
management plane, so don't offer it to a visitor. See
[Before You Start](/docs/runbook/tenant/getting-started/before-you-start/) for how the tenant side
reads this.

**You have no standing access to a tenant's workloads**
([ADR-0028](/docs/architecture/decisions/tenant-model/0028-tenant-workload-login/)). They clone the
`fedora-tenant-*` template, which carries no `a_autoprov`, and trust only the keys in the tenant's
`ssh_keys`. To help on one, the tenant adds your public key and replaces the workload.

---

## Rotating a tenant's Wi-Fi key

A tenant's `DVNTM-TD` password is handed over once: the API never returns a key's password again,
so a lost one is replaced, not recovered. Rotate the key to give it a new password — after a loss, a
possible leak, or on a schedule:

```bash
make rotate-wifi-key NAME=<tenant>                 # the admission key
make rotate-wifi-key NAME=<tenant> KEY=<key>       # any other key
```

It shows the key's trust class, SSID and MAC binding, asks for the tenant's name, then deletes the key
and creates it again under the same name and settings. The new password goes to
`~/<tenant>-wifi-<key>.txt` (mode 0600), to hand over like an admission. The old password stops
working on every device that used it; each one forgets the network and joins again.

Only the `admission` key is the operator's to rotate. It came with the admission and the tenant's
Terraform does not declare it. A key the tenant declares, such as its devices' key, lives in the
tenant's state, and rotating it here would leave that state holding the old password: the tenant
rotates its own with `terraform apply -replace=<the key's resource>`.

---

## Reissuing a state secret

**A tenant that has lost the keys to its own state gets a new state secret from the operator.** The
keys live inside the state they unlock, and the site never hands back the stored secret, so a new
one is the only way back in. OpenBao must be open, in a work session:

```bash
make reissue-state-secret NAME=<tenant>
```

It asks for the tenant's name, then has the API mint a new secret and set it on the state store. The
old secret stops working for everyone who holds it, CI included. The new one goes to
`~/<tenant>-state-secret.txt` (mode 0600), as the two lines of the tenant's `.backend.env`, to hand
over like an admission.

**The tenant's state takes up the new secret on its next restore.** Its Terraform state still
holds the old secret, but a restore over the registry keeps the reissued one and hands it back, so
the old secret is never put back.

## What the substrate does on the first apply

| | |
|---|---|
| Network | an EVPN zone and VRF on the tenant hypervisor, one VNet, a `/24` from `10.20.128.0/18`, anycast `.1`, SNAT at the exit node |
| DNS | `<tenant>.<site>.deevnet.net` and its reverse, delegated, with a TSIG key the tenant writes records with. The Mobile Factory serves no site-less zone: a tenant's `<tenant>.deevnet.net` names resolve only at a production site ([ADR-0040](/docs/architecture/decisions/naming-and-dns/0040-tenant-names-without-a-site/) §1) |
| State | a bucket prefix and keys in the state store |
| Logs and metrics | log partitions `(index, 0..2)` and metrics partitions `(index, 0..1)`, an ingest and a read token for both, and the vmauth routes that separate them from every other tenant ([ADR-0027](/docs/architecture/decisions/platform-services/0027-tenant-log-store/), [ADR-0023](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/)) |
| Alerting | a phone login on ntfy; a vmalert of its own once it declares alert rules |
| Dashboards | a Grafana organization named for the tenant, one Editor login, and four data sources carrying its read token (three log, one metrics), with fixed UIDs ([ADR-0024](/docs/architecture/decisions/platform-services/0024-dashboards/)). A delete renames the emptied organization `deleted-<tenant>-<id>`, because Grafana 13 cannot delete one |
| Devices, if declared | a PPSK per trust class, registry entries, and MQTT accounts confined to the tenant's own topic prefix |

The index is the tenant's number in all of it — subnet, VXLAN VNI, log account — so it is allocated
once, against both the registry **and** the live fabric, and never by hand.

To confirm the fabric side, `pvesh get /cluster/sdn/zones` on the tenant hypervisor shows
`vrf_<tenant>` with its own VNI.

---

## Operator-only calls

| Call | Use |
|---|---|
| `GET /v1/tenants` | every tenant, by index, without secrets. The list is lean — ask `GET /v1/tenants/{name}` before concluding something is missing |
| `DELETE /v1/tenants/{name}` | take a tenant out of service, after its workloads (the tenant can call it too, with its own token). Use `make remove-tenant`, which deletes the workloads first: [Tenant Removal](/docs/runbook/substrate/tenant-removal/) |
| `POST /v1/tenants/{name}/reconcile` | re-ensure every backend with the secrets the registry holds. The repair after a backend is rebuilt, and how a tenant created before a service existed is handed that service's credentials |

---

## When it goes wrong

| Symptom | What it means |
|---|---|
| `409` on admission | the name is already registered. The tenant uses its own token, not a new admission |
| `401` on the tenant's first apply | the enrollment token was issued for a different name, and is now spent. Admit again |
| `501` on every tenant route | the API has no site configured, or no OpenBao |
| A tenant lists with no log store | the list endpoint returns lean records. Ask the detail endpoint |
