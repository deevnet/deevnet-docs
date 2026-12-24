---
title: "Decisions"
weight: 8
bookCollapseSection: true
---

# Architecture Decision Records

This section records **significant architectural decisions** — the design forks where more
than one option was viable, the reasoning that selected one, and the consequences accepted
in doing so. Each record is a durable answer to "why is it built this way, and what did we
turn down?"

Decision records are **point-in-time**. They capture what was decided and why *at the time
the decision was made*. When a later decision supersedes an earlier one, the earlier record
is marked `Superseded` and linked forward — records are never rewritten to hide the history.
The descriptive architecture, platform, and roadmap pages are kept current; the decision log
is kept honest.

These are the **Mobile Factory's** decisions. The architecture pages above them describe any Deevnet
site; a record here decides how this instance is built, and may not hold for another.

Not every follow-on decision is a reversal. A record is often found to be **correct but
incomplete** — it settled the question it asked and left an adjacent one unanswered, usually
because building the thing is what exposed the gap. That case gets its own record, which
**extends** the earlier one: the earlier record keeps its `Accepted` status, because nothing
it decided has stopped being true, and gains a forward link. Superseding it instead would
retire a sound decision and force a near-duplicate rewrite, and appending the new reasoning
into the old record would date-stamp a decision to a day it was not made.

The test is whether the earlier record is still safe to act on. If yes, extend it. If acting
on it would now be a mistake, supersede it.

---

## Format

Each record follows a lightweight ADR structure:

| Field | Purpose |
|-------|---------|
| **Status** | `Proposed`, `Accepted`, `Superseded`, or `Deprecated` |
| **Extends** / **Extended by** | Set when one record answers a question another left open, without invalidating it. Both records stay `Accepted`. |
| **Context** | The situation and the goals that forced a choice |
| **Options considered** | The viable alternatives, each with its trade-offs |
| **Decision** | What was chosen |
| **Consequences** | What the decision commits us to — good and bad |
| **To accept** | While `Proposed`: a checklist of what is left before it is accepted, one line an item. The [Open Records](/docs/roadmap/records/) page counts it |
| **State when accepted** | Optional: what was built when the record was accepted (*State when written* for one never accepted). Written once and then frozen, never updated: what runs now is in [Implementation & Tooling](/docs/platforms/) |

Records are numbered in the order they are **opened** (`0001`, `0002`, …) and never renumbered.
A record may sit at `Proposed` for a while before it is accepted; the number is claimed when the
question is written down, not when it is answered.

A new record goes in the topic folder it mainly belongs to (`content/docs/architecture/decisions/<topic>/<NNNN>-<slug>.md`),
with `weight: -NNNN` so the newest sorts first, and a bullet at the top of its topic under
[Records](#records). A record that spans topics is filed under its main one; its links name the rest.

---

## Records

Grouped by topic, newest first within each. Numbers are assigned in the order records are opened and never change.

### [Tenant Model](tenant-model/)

- [ADR-0057: The Factory Maintains Its Owner's Own Tenants](/docs/architecture/decisions/tenant-model/0057-factory-maintains-first-party-tenants/) —
  *Accepted (2026-12-06).* Answers ADR-0018's open question 1. A first-party tenant, one the owner
  also owns, may opt in by adding the factory's maintenance key, a key used for nothing else. The
  factory may then read and inspect its machines, renew its certificates and patch its operating
  system, at any site, never deliver its code. Each change is a factory change record.
- [ADR-0045: The Take-Home Tool's Name](/docs/architecture/decisions/tenant-model/0045-take-home-tool-owners-name/) —
  *Accepted (2026-12-13); built by CHG-0078.* The take-home backend's management tool is `tenant2backend`, and its
  files, units and group take the noun `backend`; the app contract keeps Deevnet's names, and
  `deevnet-kit` stays as an alias for one release.
- [ADR-0044: Take-Home Media](/docs/architecture/decisions/tenant-model/0044-take-home-media/) —
  *Accepted (2026-11-17); built by CHG-0074.* The take-home backend is one backend on several media, built by one play with the
  medium as a parameter, each from its vendor's dated image with what that image leaves open closed.
  A medium with no boot partition asks on its console (`deevnet-kit setup`); a VM is bridged only;
  every medium uses the same Debian release.
- [ADR-0043: The Terms of the Tenant Contract](/docs/architecture/decisions/tenant-model/0043-tenant-contract-terms/) —
  *Accepted* (2026-11-01). Every service is best effort, with no uptime figure and no promise of
  notice before an outage. What the first apply creates is every tenant's; the rest exists only if
  declared, so a tenant with only devices conforms. A breaking change gets a change record and a
  release note before it lands.
- [ADR-0041: Take-Home Pi PKI Lifecycle](/docs/architecture/decisions/tenant-model/0041-take-home-pi-pki-lifecycle/) —
  *Accepted (2026-11-08); built by CHG-0056.* One generic image. A card starts on its own CA and
  becomes a Deevnet Pi when a certificate from the Mobile Factory's tenant CAs is installed, renewed at
  a visit, with no CA key on the card. An owner who leaves runs `deevnet-kit pki init`, a starter kit
  built from the ceremony tools: a root on a USB stick, an issuing CA on the Pi. Leaving Deevnet is an
  ordered trust transition that keeps the Pi's tenant names and never hands over Deevnet's keys.
- [ADR-0034: Tenants Deliver Their Own Code](/docs/architecture/decisions/tenant-model/0034-tenants-deliver-their-own-code/) —
  *Accepted* (2026-10-05). A tenant pushes its own code to its workloads over SSH, from its own
  computer or CI, with whatever tools it likes; the guide's pattern is a container image, `kit.env`
  and a systemd unit. The substrate never delivers tenant code. A replaced or rebuilt workload comes
  back empty and the tenant pushes again, its deploy steps kept in its repository. There is no
  unattended delivery: no schema, no agent, no fetch at boot. Already how `eds` runs. Supersedes
  ADR-0017.
- [ADR-0033: Code Is the State](/docs/architecture/decisions/tenant-model/0033-code-is-the-state/) —
  *Proposed.* Code is the authoritative copy of everything: inventory and its vault for the
  substrate, each tenant's repository for the tenant. Recovery rebuilds from code, with no backup on
  the path. Device secrets move from tenant state into the tenant's repository (age-encrypted,
  passed write-only) until device-generated keys replace them, so a substrate rebuild still never
  costs a device visit. The API's audit log, tenant bucket contents and issued credentials are lost
  in a rebuild on purpose. Supersedes ADR-0014; amends ADR-0012 §4–§5 and ADR-0026 §3–§4.
- [ADR-0028: Tenant Workload Login](/docs/architecture/decisions/tenant-model/0028-tenant-workload-login/) —
  *Accepted* (2026-09-27). Answers ADR-0018's open question 3. A tenant logs in to its own workloads with a public
  key it supplies through `ssh_keys`; the private key never leaves the tenant, so the substrate holds
  nothing to leak or recover. Keys land on a tenant account the API reports as `login_user`, with
  passwordless sudo. Tenant workloads clone a separate `fedora-tenant-*` template whose build removes
  `a_autoprov` and fails if a trace remains, so the operator has no standing access and gets in only
  with a key the tenant adds. One zone-level rule lets `DVNTM-TD` reach the overlay on port 22; the key,
  not the network, keeps tenants out of each other's workloads. An OpenBao SSH CA stays the end state.
- [ADR-0021: Tenant Secrets](/docs/architecture/decisions/tenant-model/0021-tenant-secrets/) —
  *Accepted* (2026-11-14). Answers ADR-0016 §8, which left tenant namespaces for their own record. Each tenant
  gets a namespace in the substrate's OpenBao, made by the API, and it holds a copy of the tenant's
  runtime secrets, never the only one. A secret is either one the tenant wrote, such as a third-party
  API key, or one the substrate issued. The tenant's repository or state keeps the authoritative copy
  and writes it through the Deevnet API, so a rebuild costs one apply and never a secret. Each
  workload reads directly under its own AppRole, delivered once through ADR-0017's channel, so the
  API stays out of the read path. OpenBao becomes something needed to *start* a tenant service, not
  to keep one running. Its blast radius now covers tenant secrets, and an audit device and a proven
  snapshot restore are preconditions for accepting this record. Extends ADR-0016. **Parked
  2026-10-06:** tenants keep secrets as code for now; this stays an optional service, its workload
  credential pushed by the tenant now that ADR-0017 is superseded.
- [ADR-0017: How Tenant Code Reaches a Tenant Workload](/docs/architecture/decisions/tenant-model/0017-tenant-code-delivery/) —
  *Superseded by ADR-0034; never accepted.* Separates the tenant-facing contract from the substrate-side mechanism. **The contract
  is settled:** a tenant declares its workload configuration to the Deevnet API in a Deevnet-owned
  schema, never Proxmox user-data, so a hypervisor detail stays out of the tenant contract and the
  mechanism can change. **Delivery is forced to be a pull** from inside the workload, because a
  tenant has no inbound path. **The mechanism is open:** an SMBIOS bootstrap pointer with
  configuration fetched from the API leads, because it is the only channel with an API-only path
  today and the only one where secrets never touch substrate storage; both halves were tested, and
  the channel's measured 512-character cap enforces a pointer rather than a payload. The workload
  fetches only when it has no cached configuration, not on every boot, which is what keeps ADR-0012
  provisioning-only rather than softening it. Extends ADR-0010, which said tenants own their code
  without saying how it arrives, and ADR-0015, which builds the empty workload this fills.
- [ADR-0015: Tenants Are Built Through the Deevnet API](/docs/architecture/decisions/tenant-model/0015-tenant-onboarding-through-api/) —
  *Accepted.* The Deevnet API creates and builds tenants: its database is the only registry, an
  index is allocated against that registry and the live fabric, and the API builds each tenant's DNS,
  state credential, network, workloads and workload names. Tenants are admitted with a single-use
  enrollment token and hold no substrate credential; tenant repositories use one provider and carry no
  index, so tdemo returns as the reference tenant, and the factory keeps only the fabric. Extends
  ADR-0012; supersedes the registry in ADR-0002 and ADR-0006 §1–§3.
- [ADR-0014: Tenant State Durability](/docs/architecture/decisions/tenant-model/0014-tenant-state-durability/) —
  *Superseded by ADR-0033; never accepted.* Once device secrets live in tenant state, that state is data that can't be
  re-derived. The store's data moves to a data disk and is copied on every write to separate on-site
  hardware, and the API's database is backed up on a schedule. It closes ADR-0012 §5's re-flash
  exception, which ADR-0013 had made a single-VM event. Extends ADR-0007 and ADR-0013.
- [ADR-0012: IoT Platform Services Through a Deevnet API and Terraform Provider](/docs/architecture/decisions/tenant-model/0012-iot-platform-api/) —
  *Accepted.* Where a backing service can't confine a tenant, as with the broker and the Wi-Fi
  controller, the substrate runs an API that holds its credentials and scopes every call to one
  tenant, and tenants use it through a Deevnet Terraform provider; v1 is a device registry, a
  Wi-Fi key binding and a broker account binding; extends ADR-0010 §3. Reviewed 2026-09-14:
  the API only provisions and the broker reads its own auth database, device secrets are restored
  from tenant state, providers come from an offline mirror, and tenant credentials are issued
  age-encrypted per consumer. Revised 2026-09-16: tenant workloads get broker accounts too, and
  the API confines topics by writing the tenant's prefix itself. Accepted 2026-09-18 at the close
  of CHG-0013, which built the Wi-Fi half and amended it: a key is per tenant per trust class, not
  per device. The device registry and broker accounts are decided but unbuilt — there is no broker.
- [ADR-0010: Tenants Consume Platform Services](/docs/architecture/decisions/tenant-model/0010-tenants-consume-platform-services/) —
  *Accepted.* A tenant may depend on the substrate, but the substrate must not come to contain the
  tenant: platform services are bound to a tenant once at onboarding, and nothing that recurs needs a
  substrate commit; extends ADR-0004 §5 from DNS to every platform service.
- [ADR-0007: Terraform State Custody](/docs/architecture/decisions/tenant-model/0007-terraform-state-custody/) —
  the substrate offers an S3-compatible state store that tenants may use or decline; locking and
  per-tenant isolation are server-enforced, and the opt-out is what makes the dependency acceptable.
- [ADR-0006: Tenant Code Boundary](/docs/architecture/decisions/tenant-model/0006-tenant-code-boundary/) —
  each tenant lives in its own repository, consuming the tenant module by tag and a fabric
  attachment the substrate issues at onboarding; extends ADR-0004's onboarding-versus-recurring
  line into where the code itself lives.

### [Tenant Networking](tenant-networking/)

- [ADR-0029: Tenant Developer Network Keys](/docs/architecture/decisions/tenant-networking/0029-tenant-developer-network-keys/) —
  *Accepted* (2026-09-27). Replaces `DVNTM-TD`'s shared key, which let one tenant decrypt another's traffic,
  including Terraform state over plain HTTP. Each tenant gets its own PPSK key: the first comes with
  its admission, because a laptop needs `DVNTM-TD` to reach the API at all, and it becomes the
  tenant's own key `admission` when the tenant creates itself. A tenant issues itself more as trust
  class `tenant_dev`, optionally bound to a laptop's MAC. Deleting a tenant revokes them. Two EAP ACLs
  isolate the laptops; that filters IP, not ARP, so every service on the segment must be TLS. Guest
  mode, a shared WPA3 key and a MAC allow-list were rejected.
- [ADR-0019: Tenant Layer 2 at the Access Edge](/docs/architecture/decisions/tenant-networking/0019-tenant-l2-at-the-access-edge/) —
  *Accepted.* Re-opens ADR-0011 Option B for a variation it never considered: a VLAN range reserved
  once, so tenant creation needs no switch change. The variation is real and defeats two of Option
  B's objections, but the answer holds — Proxmox generates a VNet bridge whose only port is its
  VXLAN interface, EVPN zones have no DHCP option, and Proxmox SDN has no EVPN multihoming, so the
  boundary would be unreproducible node-local state that cannot be made redundant. Attachment stays
  by trust class, not by owner. Its one open question — whether a hand-added bridge port survives an
  SDN apply — is closed by reasoning rather than experiment: the port modifies an object the
  generator owns and rewrites, which is an ownership conflict whatever the reconciliation does.
  The reconsideration trigger is corrected: Art-Net and sACN are routable and were the wrong
  examples; only link-local discovery is genuinely L2-bound, and a reflector answers that.
- [ADR-0018: Operator Access to Tenant Workloads](/docs/architecture/decisions/tenant-networking/0018-operator-access-to-tenants/) —
  *Accepted.* The core router carries one aggregate route to the tenant overlay so the substrate's
  management and trusted networks can reach tenant workloads, because the operator owns every tenant
  here and building, checking and debugging one otherwise means the hypervisor console. Supersedes,
  in part, ADR-0001 and ADR-0002 where they say the core router never learns tenant address space.
  Devices, other tenants and the outside world still have no path in, and this is explicitly not a
  delivery mechanism for tenant code — the tenant delivers its own (ADR-0034), now as a rule rather than a physical fact.
- [ADR-0003: Tenant Egress on a Single-Member Fabric](/docs/architecture/decisions/tenant-networking/0003-tenant-egress-single-member-fabric/) —
  tenant egress needs transit forwarding and a default route inside each tenant VRF; Proxmox's own
  exit-node behavior routes around the perimeter rather than through it.
- [ADR-0002: Tenant Fabric Numbering](/docs/architecture/decisions/tenant-networking/0002-tenant-fabric-numbering/) — every tenant
  identifier (VNI, VRF, subnet) derives from a single tenant index, allocated inside the existing
  site `/16` rather than a second aggregate.
- [ADR-0001: Tenant Network Fabric](/docs/architecture/decisions/tenant-networking/0001-tenant-network-fabric/) — tenant networking is an
  overlay fabric owned by the tenant compute domain, self-contained per hypervisor, built as
  a single-member fabric that expands to a cluster without redefinition.

### [Platform Services](platform-services/)

- [ADR-0053: nginx as the Service Proxy](/docs/architecture/decisions/platform-services/0053-nginx-service-proxy/) —
  *Accepted (2026-12-01), recorded after the fact; built by CHG-0046.* The service proxy ADR-0036
  decided on is nginx, because it was already running beside the services for the tenant downloads.
- [ADR-0036: A Service Proxy on Each Service VM](/docs/architecture/decisions/platform-services/0036-service-proxy/) —
  Tenant-facing HTTPS services answer on 443 at a service name, with no port to remember.
  Each service VM that serves tenants runs one proxy, which terminates TLS, routes by the name the
  client asked for, and forwards to the service on the host's loopback address. The proxy holds the
  host's one server certificate, named from the inventory's aliases; it routes and decides nothing
  else, so each service still authenticates its own callers. A new service is a loopback listener,
  an alias and a line in the proxy's list, not a new port. One proxy per host, never one for the
  site or per tenant. Old ports keep answering until retired. Extends ADR-0013; amends ADR-0022,
  ADR-0024 and ADR-0026 on where each service listens.
- [ADR-0027: Tenant Log Store](/docs/architecture/decisions/platform-services/0027-tenant-log-store/) —
  *Accepted (2026-11-08).* The central log store is for tenants only: their workloads' logs, and their edge devices'
  logs arriving over MQTT. The substrate's own logs are not centralized, and the syslog listener and
  the substrate's per-host tokens go. The API still writes each tenant's events into that tenant's
  `(index, 1)`. Device logs land in a new `(index, 2)`:
  - a device publishes under a reserved `<tenant>/log/<device>` topic
  - a substrate bridge beside the broker subscribes to `+/log/#` and routes each message by its
    broker-enforced tenant prefix, which is the reliable tenant identity a generic collector lacked
  - no new zone rule is needed, since `iot_backend -> platform` already exists

  The store stays on the management hypervisor for now. It moves to the tenant hypervisor, where
  tenant traffic would never cross the core router, only if the core router's NIC still times out
  after its driver change *and* logging proves a noticeable share of its traffic. Supersedes ADR-0022
  in part.
- [ADR-0026: Object Storage](/docs/architecture/decisions/platform-services/0026-object-storage/) —
  *Accepted* (2026-11-14). MinIO's community edition was archived on 2026-04-25. The state store is now defined
  by a contract any engine must pass on the site's own build. The contract requires:
  - a second `If-None-Match: *` write refused with 412, atomically, on a versioned bucket, which is
    what `use_lockfile` needs
  - keys confined by the server
  - enforced quotas
  - versioning and lifecycle rules
  - TLS
  - an admin API
  - offline operation
  - anonymous read of one bucket and nothing else

  pgsty/silo, a maintained MinIO fork, meets it, built from source by the container image factory.
  It runs on a VM of its own, `dv02obj001v01`, which holds every bucket on the site, as two stores on
  two disks: silo enforces a bucket quota about a minute behind, so Terraform state gets a store and
  a 5 GB disk no tenant can fill. The state moves there by copying MinIO's data directory, under the
  same `tfstate` name. SeaweedFS is next in line:
  its quotas are soft. Garage is ruled out, because it rejects conditional writes and has no
  versioning. Ceph RGW waits for a second box. One store holds two classes: Terraform state, as
  today, and tenant buckets through new `deevnet_bucket` and `deevnet_bucket_key` resources, each
  bucket with a required hard quota, optional versioning and lifecycle, and optional anonymous read
  from the site only. The substrate stores
  tenant buckets without backing them up. Extends ADR-0007.
- [ADR-0025: Identity Directory](/docs/architecture/decisions/platform-services/0025-identity-directory/) —
  *Proposed*, revised 2026-11-15 to the substrate only. Keycloak on the identity VM, with one realm,
  `deevnet`, for the operator and the substrate's UIs. The Omada controller's admin SSO accepts only
  SAML, which rules out the lighter providers. Host login uses short-lived SSH certificates from
  OpenBao, never a directory lookup, and the core router keeps local accounts. The rebuild path never
  waits on the directory, and every consumer keeps a break-glass account. Its database is not kept
  data: the operator enrolls again after a loss. Tenants keep their own logins; identity for tenants
  is set aside. Extends ADR-0013.
- [ADR-0024: Dashboards](/docs/architecture/decisions/platform-services/0024-dashboards/) —
  *Accepted* (2026-10-05). Grafana OSS on the tenant observability VM, with one organization per tenant, because
  free Grafana has no data-source permissions inside an organization. The API creates each tenant's
  organization, its four data sources, which carry the tenant's read token, and one login. A tenant
  is an Editor, never an Admin, so it can build dashboards but can't create a data source. A data
  source is a URL Grafana's server would request. Grafana's own alerting is off, since alerting is
  ADR-0023's. Tenants declare dashboards with the `grafana/grafana` Terraform provider, served from
  the offline mirror, using the same login. A password, unlike a service-account token, can be
  restored from tenant state after a rebuild. Dashboards are re-derivable from code, and ones built
  only by clicking are not kept. Perses was considered: it is pre-1.0 and has no Terraform provider.
  **Amended by [CHG-0024](/docs/changes/2026/0024-tenant-dashboards/)** (Complete 2026-10-05):
  three log data sources with fixed UIDs, the same on the take-home Pi; port 3000; the password is
  re-minted by the API like the log tokens; and three Grafana 13 behaviors the design now works
  around.
  Extends ADR-0023.
- [ADR-0023: Metrics and Alerting](/docs/architecture/decisions/platform-services/0023-metrics-and-alerting/) —
  *Accepted* (2026-11-15), revised 2026-11-14 to tenants only, as ADR-0027 made the logs. Tenants push metrics into
  a Prometheus-compatible store, a VictoriaMetrics cluster, on the observability VM behind the log
  store's vmauth, because tenancy exists only in its cluster version. The partitions and the two
  tenant tokens are the logs', and Grafana gains metrics data sources. The substrate never scrapes a
  tenant workload; it publishes each workload's resource use into the tenant's substrate partition.
  Tenants declare alert rules over metrics or logs through the Deevnet API. Each tenant's rules run in
  its own vmalert under its own read token, so the partition boundary is enforced by vmauth, not by
  the rule's text. One Alertmanager delivers through ntfy on site, where each tenant reads only its
  own topics. Built in three steps: the store (CHG-0070), alerting (CHG-0071), then resource use. Open: how the
  VMID map reaches the collector, and how an off-site phone is reached. Extends ADR-0022.
- [ADR-0022: Central Logging](/docs/architecture/decisions/platform-services/0022-central-logging/) —
  *Accepted* (2026-09-26), as narrowed by ADR-0027. One log store for the substrate and every tenant, on Platform, because every zone
  with something to log can already push there and management accepts traffic only from trusted.
  It supersedes, for logs only, ADR-0013 §5's split into two stores. VictoriaLogs runs behind vmauth
  on the tenant observability VM. It was chosen over Logstash with OpenSearch, which needs 4 GB or
  more per JVM, and over Loki, which needs a collector on every host. Partitions follow the tenant
  index: `(0, 0)` holds the substrate's logs, `(index, 0)` what a tenant ships, and `(index, 1)` the
  substrate events about that tenant. vmauth sets the partition from a bearer token the API issues,
  never from what the caller sends. A tenant sees substrate events because the substrate *publishes*
  them into its partition, not because a query filters the substrate's own log. v1 publishes only
  what the Deevnet API emits. *Superseded in part by ADR-0027:* its scope, which included substrate
  logs, and its substrate and network-device shipping.

### [Naming and DNS](naming-and-dns/)

- [ADR-0040: Tenant Names Without a Site](/docs/architecture/decisions/naming-and-dns/0040-tenant-names-without-a-site/) —
  *Accepted; built by CHG-0054.* A tenant service is named `<service>.<tenant>.deevnet.net` for life, in its
  certificate's CN and first SAN, and people and devices dial it; each site it runs on adds
  `<service>.<tenant>.<site>.deevnet.net` as a SAN. Site-less names resolve only at production
  sites; a device dials its own tenant's broker, and there is no platform-wide bus name. Reserved
  labels enforced by the API. Amends the
  naming standard §5, ADR-0004 §2, ADR-0015 §13 and ADR-0037 §3.
- [ADR-0008: Host Naming and Site Codes](/docs/architecture/decisions/naming-and-dns/0008-host-naming-site-codes/) —
  A fixed-width site code in every hostname, so the short name is unambiguous wherever
  it appears rather than only inside the inventory that loaded it; site zones renamed to say what
  the site is, and code `00` for the builder appliance that belongs to no site.
- [ADR-0005: Tenant Zone Apex Ownership](/docs/architecture/decisions/naming-and-dns/0005-tenant-zone-apex-ownership/) —
  a delegated zone's SOA and apex NS are substrate-owned and set at onboarding; extends ADR-0004,
  and records that this particular boundary is a convention rather than a server-enforced control.
- [ADR-0004: Tenant DNS Publication](/docs/architecture/decisions/naming-and-dns/0004-tenant-dns-publication/) —
  each tenant publishes into its own zone, delegated from the substrate zone and served by a
  substrate-run PowerDNS, written by the tenant over RFC 2136 with a TSIG key scoped to that zone.

### [Edge Devices](edge-devices/)

- [ADR-0038: Tenants Update Their Own Devices](/docs/architecture/decisions/edge-devices/0038-tenants-update-their-own-devices/) —
  *Accepted.* A device's firmware updates are its tenant's: the tenant decides how a build reaches its
  devices and carries it out, over services the device already reaches, such as the broker with
  grants in its tenant Terraform. The platform hosts no firmware and runs no OTA service, and no new
  network path is opened for updates. Answers ADR-0011's open question 6 on where images are hosted;
  amends ADR-0012 §3, which listed firmware release hosting and OTA as later platform layers. The
  device counterpart of ADR-0034. Already how `eds` updates its three devices.
- [ADR-0035: A Fixed Address for a Tenant's Device](/docs/architecture/decisions/edge-devices/0035-fixed-address-for-a-tenant-device/) —
  *Accepted.* A fixed address on the device network is a tenant service: a tenant asks the
  Deevnet API for one for a device it registered with a MAC, the API reserves it from a range set
  aside for tenants and publishes the device's name in the tenant's zone. The address is allocated
  and the tenant's state remembers it. Addressing only, never authorization. Amends ADR-0011 and
  ADR-0012, which had every device lease from the pool; only substrate-owned hardware stays an
  inventory host on a device network.
- [ADR-0032: Every Edge Device Belongs to a Tenant](/docs/architecture/decisions/edge-devices/0032-every-device-belongs-to-a-tenant/) —
  *Accepted.* An application owns its devices through its tenant, and a tenant may have devices and no
  workloads, as mabell does. Amends ADR-0011's ownership row ("may or may not be a tenant"): a second
  owner model would need its own registration, credentials, scoping and removal, for no device that
  needs one. Already how the API works; it is what lets device identity name the tenant (ADR-0031).
- [ADR-0020: Direct Device Access to Tenant Services](/docs/architecture/decisions/edge-devices/0020-direct-device-access-to-tenant-services/) —
  *Accepted.* Answers ADR-0011's open question 5, which an editing error had left orphaned and
  unnumbered: how a device reaches a service its application exposes directly, when publish/subscribe
  does not fit. It is the rendezvous shape ADR-0011 already named — a platform service on IoT
  Backend, over the `iot -> iot_backend` flow the standard already permits — so it needs no segment,
  no SSID and no new rule. What is accepted is the contract, not the mechanism: authorization is
  cryptographic and never rests on MAC or IP, direct access grants no tenant network membership,
  tenant workloads are never multi-homed onto device segments, and no zone-level path from devices
  into tenant space may be added. Records the invariant the shared segment depends on — every
  device-facing service authenticates its callers per device, because zone policy grants a whole
  zone — and accepts that peer devices on one VLAN are not separable with the current access point.
- [ADR-0011: Edge Devices Are Application-Owned and Platform-Attached](/docs/architecture/decisions/edge-devices/0011-edge-devices-application-owned/) —
  A physical device belongs to the application that gives it purpose (through its tenant, since
  ADR-0032), joins the access network of its trust class rather than its tenant's fabric, and reaches the tenant through scoped
  platform services; device secrets and signing keys never enter the substrate vault.

### [Substrate](substrate/)

- [ADR-0061: The Slack Agent's Authority](/docs/architecture/decisions/substrate/0061-slack-agent-authority/) —
  *Proposed (2026-12-23).* The Slack Agent runs as the operator and answers only them. A step the
  settings do not allow is put to the operator with Approve, Approve then auto, and Deny, and waits
  until answered. Becoming root is always asked. Merging a pull request, reading a vault or shares
  file, and touching the work-session kit are refused in code, even when approved and in auto mode.
  Approving a step is not approving a change. No secret is posted to Slack: codes go in forms, and a
  work session's transcript is checked for the kit, by names and counts only.
- [ADR-0060: Work Sessions Opened From Slack](/docs/architecture/decisions/substrate/0060-work-sessions-opened-from-slack/) —
  *Proposed (2026-12-23).* A session broker on the build server holds the vault password, a copy of
  unseal share 2 and an SSH key of its own, sealed to its TPM, and releases them only on an
  authenticator code, for a work session that closes itself after four hours. Claude asks for a
  session but never handles the secrets; Claude's settings and the approval gate, not the operating
  system, keep it from them. Tenant maintenance stays at the terminal. Amends ADR-0042 §1 and §5.
- [ADR-0059: The NTP Appliance Reports on Itself](/docs/architecture/decisions/substrate/0059-ntp-appliance-reports-on-itself/) —
  *Accepted (2026-12-18).* The GPS time server keeps 30 days of its own history in SQLite and serves a
  read-only HTTPS console and `/api/v1` on the LAN, from one Go program that can read chrony and gpsd
  but not change them. Its certificate is a site certificate laid down by `certs.yml`, with no
  fallback. Releases are fetched by the build server and installed by the image or an mgmt role.
- [ADR-0058: Collection Layering](/docs/architecture/decisions/substrate/0058-collection-layering/) —
  *Proposed (2026-12-15).* The three Ansible collections are layered, mgmt at the bottom, net above
  it, builder on top, and each uses only those below it. Roles many kinds of host share go in mgmt,
  only if they are a management concern; a playbook spanning collections lives in the highest one it
  uses; CI enforces the order.
- [ADR-0056: Hardware Discovery's Drive IDs and Data](/docs/architecture/decisions/substrate/0056-hardware-discovery-drive-ids/) —
  *Accepted (2026-12-06); built by CHG-0114.* Discovery names each drive by a keyed hash of its model
  and serial number, one key for every site, kept in the vault, so a drive is recognised when it
  moves and no serial number is published. What it reads goes in a file of its own,
  `data/hardware_observed.yaml`, joined to the register's hand-written rows.
- [ADR-0055: Hypervisor Storage Layout](/docs/architecture/decisions/substrate/0055-hypervisor-storage-layout/) —
  *Accepted (2026-12-05).* A hypervisor's guests go on both disks, and part of its fastest disk is
  reserved for a storage service.
- [ADR-0054: Backup to an Attached Drive](/docs/architecture/decisions/substrate/0054-backup-to-a-usb-drive/) —
  *Accepted (2026-12-01), recorded after the fact; built by CHG-0039.* The site backs up only the
  Deevnet API's database and the tenant state bucket, encrypted with age to a public key, to a USB
  drive that travels with the kit: offline, small and simple. Everything else rebuilds from code.
- [ADR-0052: Ansible Configures the Substrate](/docs/architecture/decisions/substrate/0052-ansible-configures-the-substrate/) —
  *Accepted (2026-12-01), recorded after the fact.* The substrate is configured by Ansible, not
  Terraform: its hardware is already there and is configured, never created, and the substrate keeps
  no state outside its code. Terraform is the tenant contract; the tenant fabric's base is the one
  part of the substrate in Terraform.
- [ADR-0051: Fedora as the Substrate OS](/docs/architecture/decisions/substrate/0051-fedora-substrate-os/) —
  *Accepted (2026-12-01), recorded after the fact.* The Builder and every service VM run Fedora, for
  kickstart and image builds and the Red Hat family, accepting a release move about once a year.
- [ADR-0050: TP-Link Omada for Switching and Wireless](/docs/architecture/decisions/substrate/0050-omada-network-devices/) —
  *Accepted (2026-12-01), recorded after the fact.* The switch, AP and controller are Omada: managed
  through an API, PPSK and a VLAN per SSID, sized and priced for a mobile kit, and a self-hosted
  controller that works offline.
- [ADR-0049: OPNsense on the Core Router](/docs/architecture/decisions/substrate/0049-opnsense-core-router/) —
  *Accepted (2026-12-01), recorded after the fact.* The core router runs OPNsense: free, FreeBSD and
  pf, mature automation through its API, chosen over pfSense for its licensing and openness and kept
  over VyOS, with a manual install accepted.
- [ADR-0048: Proxmox VE as the Hypervisor](/docs/architecture/decisions/substrate/0048-proxmox-ve-hypervisor/) —
  *Accepted (2026-12-01), recorded after the fact.* Both hypervisors run Proxmox VE, each a single
  node: free with no license gate, and a fit for small machines that are carried and powered off.
- [ADR-0047: Mobile-to-Home Site Link](/docs/architecture/decisions/substrate/0047-mobile-to-home-site-link/) —
  *Accepted (2026-11-28); built by CHG-0102.* The mobile site reaches the home site's block from the
  operator's seats only, by a declared one-way link with its own policy; home's own policy for what it
  accepts is home's to declare once it is built.
- [ADR-0046: One Hardware Profile for Every VM](/docs/architecture/decisions/substrate/0046-vm-hardware-profile/) —
  *Accepted (2026-11-27); built by CHG-0098 and CHG-0101.* Every VM Deevnet builds, service VM or tenant workload, has one declared
  virtual hardware profile: `virtio-scsi-single` with IO Thread and Discard, VirtIO network, host CPU,
  SeaBIOS, chosen deliberately. Inventory is its only source and every builder applies it; an
  exception is declared with its reason. The profile also says how each running VM is verified
  against it: when built, daily with an alert on drift, and on demand.
- [ADR-0042: OpenBao Sealed Outside Work Sessions](/docs/architecture/decisions/substrate/0042-openbao-sealed-outside-work-sessions/) —
  *Proposed.* One OpenBao, sealed by three Shamir shares with a threshold of two, one held in the
  vault; opened for a work session and sealed after; the API refuses tenant work while it is sealed,
  never treating that as a lost secret. Every key it uses is held in the vault and imported, so it is
  rebuilt with no snapshot. Amends ADR-0016 §2 and §6.
- [ADR-0039: The Mobile Factory's Tenant CAs Serve Every Site](/docs/architecture/decisions/substrate/0039-factory-tenant-cas-serve-every-site/) —
  *Proposed; rewritten 2026-10-25 in the [Tenant PKI review](/docs/architecture/reviews/2026-10-tenant-pki/).*
  Only the Mobile Factory creates tenants. A site has only its own Site and Substrate CAs; the
  Mobile Factory's Tenant Service and Device CAs issue for tenants at every site; every client,
  devices included, trusts the Deevnet Root. A device's certificate carries no site; a site's broker
  admits it by registration and by a key fingerprint recorded at issuance. A planned move changes no
  certificate: a service's sites are SANs, and a device needs only a registration. At another site a
  tenant is a Deevnet Pi, its devices' broker and registry. Extends ADR-0031; amends its §3, §5 and ADR-0037.
- [ADR-0037: Tenant Service Certificates](/docs/architecture/decisions/substrate/0037-tenant-service-certificates/) —
  *Accepted; built by CHG-0047.* Answers ADR-0031's open question 2. Each site gains a third
  issuing CA, the Tenant Service CA, its key inside OpenBao, which issues server certificates for
  names in a tenant's own zone through the Deevnet API. The tenant makes the key and sends a signing
  request, read for its public key alone; it sends labels, and the API appends the zone. The
  Substrate CA still issues nothing for a tenant. There is no revocation, and renewal is an apply.
  Extends ADR-0031; amends its §3 and §4 and the Certificates standard.
- [ADR-0031: Deevnet PKI](/docs/architecture/decisions/substrate/0031-deevnet-pki/) —
  *Accepted; built by CHG-0033, §6 (mTLS) still to build.* One Deevnet Root CA and a Site CA per site, both generated and held offline by the
  operator, so no online system can mint a CA. Under each Site CA, two issuing CAs separate server and
  device identity: the Substrate CA, whose key is in the site's ansible-vault, issues every substrate
  certificate through Ansible (OpenBao's own listener included, so a rebuild has no cycle), and the
  Tenant Device CA, inside OpenBao, issues tenant devices' client certificates through the API, the
  target for mTLS. Subjects carry O, OU and CN. Supersedes ADR-0030 §1–§4; amends ADR-0016 §3.
- [ADR-0030: Site Certificate Hierarchy](/docs/architecture/decisions/substrate/0030-site-certificate-hierarchy/) —
  *Accepted (2026-10-05) for §5–§8, built by CHG-0033; §1–§4 superseded by ADR-0031.* Answers ADR-0016's open question 1. Each site's root is
  generated once and kept offline in ansible-vault; OpenBao holds an intermediate under it and issues
  tenant certificates and those of every service built after it, so an OpenBao rebuild costs an
  intermediate rather than a new root. The core router and the hypervisors, which come up before
  OpenBao, are signed by a second, bootstrap intermediate kept in ansible-vault, so a from-scratch
  rebuild never waits on itself. The root, `deevnet-mobile-root-ca.pem`, is the only trust anchor,
  installed in the OS trust store of every substrate host, the Builder and the VM template, and on the
  operator's computer by hand. Leaves last a year and are laid down by the build and a `certs.yml`
  playbook, with no automatic renewal yet. Proxmox, the core router and the Omada controller get site
  certificates, and the clients that skip verification to reach them stop. Extends ADR-0016.
- [ADR-0016: Substrate Secrets in OpenBao](/docs/architecture/decisions/substrate/0016-substrate-secrets-openbao/) —
  *Accepted.* The substrate's runtime credentials, the encryption of tenant secrets at rest, the
  internal certificate authority and single-use enrollment tokens live in OpenBao, in the identity VM,
  unsealed by a static key from ansible-vault. Chosen over Vault Community Edition for its native
  static seal and free namespaces. Extends ADR-0015.
- [ADR-0013: Management-Hypervisor Services Run as Containers on Domain VMs](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/) —
  Services on the management hypervisor run as containers on VMs grouped by domain —
  network management, substrate and tenant observability, provisioning, identity, and device
  messaging — each on exactly one network segment, so no VM bridges two zones; the Omada controller
  moves off the roaming Builder into the network management VM, and tenant DNS and state fold into
  the identity and provisioning VMs; extends ADR-0009.
- [ADR-0009: Network Device Configuration Is Inventory-Owned and Controller-Applied](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/) —
  inventory is the only declaration of switch and AP configuration, and the Omada controller
  applies it through its documented Open API; undocumented calls are a marked, version-pinned
  fallback. The access switch stays standalone under the CLI role (amended 2026-12-12).
