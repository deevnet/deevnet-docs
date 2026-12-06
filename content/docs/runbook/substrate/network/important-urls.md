---
title: "Important URLs"
weight: 1
aliases:
  - /docs/runbook/network/important-urls/
---

# Important URLs

Every management interface and service endpoint on the mobile site, by DNS name and by IP.

- **Names** are in the `mobile.deevnet.net` zone and resolve through the core router,
  `10.20.99.1`.
- **Use the IP** when DNS is the thing that is broken, or when you are not using the site's
  resolver.
- **Where to reach them from:** the management segment (VLAN 99) — the builder, or a laptop on
  the operator port `gi1/0/2`, which gets an address from `10.20.99.200–230`. From the travel
  router's network, tunnel through the builder instead: see
  [Operator Access](/docs/runbook/substrate/network/operator-access/).

**Checked from the builder:** every URL below answered by name, except where the Notes say otherwise.
The network and compute rows were checked on 2026-09-11, by name and by IP; the platform service rows
on 2026-11-30, by name and by IP. A service proxy refuses a connection on 443 that does not name a
service ([ADR-0036](/docs/architecture/decisions/platform-services/0036-service-proxy/)), so by IP a
proxied service answers only on its older port, and one without such a port only by name.

---

## Network

| Service | By name | By IP | Notes |
|---|---|---|---|
| **OPNsense** (core router) | `https://dv02cor002p01.mobile.deevnet.net` | `https://10.20.99.1` | Also `dns.`, `dhcp.`, `gateway.`. Automation uses an API key (`vault_opnsense_api_key`); no web UI login is kept in the vault. |
| **Omada controller** | `https://omada.mobile.deevnet.net:8043/independent/index.html#login` | `https://10.20.99.40:8043/independent/index.html#login` | On `dv02nms001v01` ([ADR-0013](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/)). 6.3 moved the login from `/login`. The Owner login is `vault_omada_owner_*`; automation uses `vault_omada_admin_*` and the Open API client `vault_omada_openapi_client_*`. |
| Omada API docs | `https://omada.mobile.deevnet.net:8043/swagger-ui/index.html` | `https://10.20.99.40:8043/swagger-ui/index.html` | The spec the running controller publishes: `/v3/api-docs/00%20All` ([ADR-0009](/docs/architecture/decisions/substrate/0009-network-device-config-ownership/)) |
| Omada controller — cold spare | `https://dv00bld001p01.mobile.deevnet.net:8043/` | `https://10.20.99.95:8043/` | On the builder. **Deliberately stopped and disabled** (`omada-controller.service`), data kept. Nothing is adopted into it. Do not start it as a substitute — a second controller is something a device can adopt into by mistake. |
| **Access switch** | `https://dv02acc001p01.mobile.deevnet.net` | `https://10.20.99.10` | Login `vault_switch_*`. A factory-reset switch is at `192.168.0.1` if nothing hands it an address. |
| **Wireless AP** | `https://dv02wap001p01.mobile.deevnet.net` | `https://10.20.99.9` | Standalone web UI while not adopted. A factory-reset AP is at `192.168.0.254`. |
| Travel router | `http://dv02edg001p01.mobile.deevnet.net` | `http://192.168.8.1` | The WAN side, not on a site VLAN |

## Compute

| Service | By name | By IP | Notes |
|---|---|---|---|
| **Proxmox — management hypervisor** | `https://dv02hyp001p01.mobile.deevnet.net:8006` | `https://10.20.99.21:8006` | Also `pve.`. Automation uses an API token (`vault_proxmox_token_*`). |
| **Proxmox — tenant hypervisor** | `https://dv02hyp002p02.mobile.deevnet.net:8006` | `https://10.20.99.22:8006` | Also `pve2.` |

## Management-plane services

| Service | By name | By IP | Notes |
|---|---|---|---|
| **Artifact server** | `http://artifacts.mobile.deevnet.net` | `http://10.20.99.95` | On the builder; also `pxe.`. Firmware is under `/firmware/`, container images under `/container-images/`. |
| **Terraform state store (silo)**: S3 API | `https://tfstate.mobile.deevnet.net` | `https://10.20.25.23:9000` | On `dv02obj001v01`, through its service proxy. Root login `vault_minio_root_*`. The console is on the host's loopback only. |
| **Tenant bucket store (silo)**: S3 API | `https://s3.mobile.deevnet.net` | *by name only* | On `dv02obj001v01`, through its service proxy, 443 only. |
| **Tenant DNS (PowerDNS)** | `tdns.mobile.deevnet.net` port 53 | `10.20.25.21` port 53 | DNS only; no HTTP API is enabled. Tenants write over RFC 2136 ([ADR-0004](/docs/architecture/decisions/naming-and-dns/0004-tenant-dns-publication/)). |
| **MQTT broker (VerneMQ)** | `mqtts://mqtt.mobile.deevnet.net:8883` | `mqtts://10.20.35.20:8883` | On `dv02msg001v01`, IoT Backend. TLS only; there is no plaintext listener. Tenants' accounts are made by the Deevnet API. |
| **Deevnet API** | `https://api.mobile.deevnet.net` | `https://10.20.25.20:8080` | On `dv02prv001v01`, through its service proxy. The root answers 404; the API is under `/v1/`. |
| **OpenBao** | `https://bao.mobile.deevnet.net:8200` | `https://10.20.25.21:8200` | On `dv02idn001v01`. `/v1/sys/health` answers 503 while sealed, which is normal outside a [work session](/docs/runbook/substrate/building-recovery/openbao-keys/#a-work-session). |
| **Grafana** | `https://grafana.mobile.deevnet.net` | `https://10.20.25.22:3000` | On `dv02obs001v01`, through its service proxy. |
| **Log store** (vmauth in front of VictoriaLogs) | `https://logs.mobile.deevnet.net` | `https://10.20.25.22:8427` | On `dv02obs001v01`. Answers 401 without a token. |
| **Metrics store** (the same vmauth, in front of the VictoriaMetrics cluster) | `https://metrics.mobile.deevnet.net` | *by name only* | On `dv02obs001v01`, 443 only. Answers 401 without a token. |
| **Alert notifications (ntfy)** | `https://ntfy.mobile.deevnet.net` | *by name only* | On `dv02obs001v01`, 443 only. `/v1/health` answers without a login. |
| **Tenant downloads** | `https://downloads.mobile.deevnet.net` | `https://10.20.25.22:8443` | On `dv02obs001v01`. |

## Hosts without a web UI

Reach these by SSH as `a_autoprov`.

| Host | By name | By IP | What it is |
|---|---|---|---|
| Builder (roaming) | `dv00bld001p01.mobile.deevnet.net` | `10.20.99.95` | Control node: Ansible and the artifact server. Also holds the stopped cold-spare Omada controller. |
| SDR Pi | `dv00rpi001p02.mobile.deevnet.net` (also `sdr.`) | `10.20.30.15` | IoT; no HTTP answered on 2026-09-11 |
| Bell gateway | `ma-bell-gw-01.mabell.mobile.deevnet.net` | `10.20.30.25`, reserved by its tenant | IoT (ESP32); the `mabell` tenant's device |

## Documentation and code

| What | URL |
|---|---|
| This documentation | `https://deevnet.github.io/deevnet-docs/` |
| Repositories | `https://github.com/deevnet` |
| Omada controller downloads and release notes | `https://support.omadanetworks.com/us/product/omada-software-controller/?resourceType=download` |
| SG2218 (hardware 1.20) firmware | `https://support.omadanetworks.com/us/product/sg2218/v1.20/?resourceType=download` |

### Checkouts on the Builder

Every repository is checked out side by side under `/srv/dvnt/` on `dv00bld001p01`. Playbooks run from there reach the site the Builder is connected to, because the inventory is site-specific.

```
/srv/dvnt/
├── ansible-collection-deevnet.builder/   # Builder, PXE and artifact roles
├── ansible-collection-deevnet.mgmt/      # Management-plane and control-plane services
├── ansible-collection-deevnet.net/       # Network device configuration
├── ansible-inventory-deevnet/            # Host inventory (mobile)
├── deevnet-container-image-factory/      # Source-built service images
├── deevnet-image-factory/                # Packer OS image builds
├── deevnet-log-bridge/                   # MQTT-to-log-store bridge
├── deevnet-provisioning-api/             # The Deevnet API
├── deevnet-tenant-fabric/                # Tenant EVPN fabric (hypervisor readiness)
├── deevnet-tenant-tdemo/                 # The demo tenant
├── terraform-provider-deevnet/           # Tenant Terraform provider
└── deevnet-docs/                         # This documentation
```

---

VLANs, subnets and DHCP ranges are in [Network Reference](network-reference/). Names come from
inventory (`env.interfaces.*.dns` in `host_vars`), and the `dns` role publishes them. If a
declared name does not resolve, check whether the `dns` role has run since the host was added.
