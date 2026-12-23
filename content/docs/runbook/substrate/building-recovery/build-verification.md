---
title: "Verify Site"
weight: 14
aliases:
  - /docs/runbook/building-recovery/build-verification/
---

# Verify Site

Validation after the site is built or rebuilt, once every component is up.

---

## Overview

Each build phase checks itself: the Ansible roles assert what they deployed, and each change record
carries its own verification. This page is the end-to-end pass: a short list of checks that, together,
say the site is up.

- **Run it from the Builder**, on the management segment, which reaches every zone. Tenant-facing
  segments are checked from a real client instead: see [From the client segments](#from-the-client-segments).
- **Use the Deevnet Root CA** for every TLS check. The Builder trusts it at the OS level, so `--cacert` is
  optional there; naming it keeps the check honest on any other machine. The inventory's copy is
  `ansible-inventory-deevnet.mobile/pki/deevnet-root-ca.pem`:

  ```bash
  CA=/srv/dvnt/ansible-inventory-deevnet.mobile/pki/deevnet-root-ca.pem
  ```

  OpenBao's listener is no exception: its certificate comes from the Substrate CA like every other
  (ADR-0031 §4).

- **Addresses** are from inventory. Names are in the `mobile.deevnet.net` zone and resolve through the
  core router, `10.20.99.1`.

*Rewritten 2026-09-26 from inventory and the change records, for the domain-VM layout of
[ADR-0013](/docs/architecture/decisions/substrate/0013-management-services-domain-vms/). Expected results marked
"recorded" were measured in the change record named. The others are the service's standard health
endpoint and have not yet been run as part of this page.*

---

## Network

```bash
# Core router answers on management. Not ping: management reaches the router itself on 443 and 22 only
curl -sk -o /dev/null -w '%{http_code}\n' https://10.20.99.1/   # 200

# DNS: the router answers for site names, and forwards tenant zones
dig +short @10.20.99.1 dv02hyp001p01.mobile.deevnet.net      # 10.20.99.21
dig +short @10.20.99.1 api.mobile.deevnet.net                # 10.20.25.20
dig +short @10.20.99.1 backend.tdemo.mobile.deevnet.net     # 10.20.129.10, if tdemo is applied
```

- **DHCP** is checked from a client: a lease in the right subnet is the first thing
  [Segment Check](/docs/runbook/substrate/network/segment-check/) tests.
- **Zone policy** is checked by the firewall role's own plan (no drift), and from clients by Segment
  Check. Pinging across segments from the Builder proves little, since management reaches every zone.

---

## Hypervisors

```bash
ping -c 3 dv02hyp001p01.mobile.deevnet.net    # management hypervisor, 10.20.99.21
ping -c 3 dv02hyp002p02.mobile.deevnet.net    # tenant hypervisor, 10.20.99.22

# Proxmox answers, verified against the Deevnet Root CA (401: no token, which is expected)
curl --cacert $CA -s -o /dev/null -w '%{http_code}\n' https://dv02hyp001p01.mobile.deevnet.net:8006/api2/json/version
curl --cacert $CA -s -o /dev/null -w '%{http_code}\n' https://dv02hyp002p02.mobile.deevnet.net:8006/api2/json/version

# SSH as the automation user
ssh a_autoprov@dv02hyp001p01.mobile.deevnet.net hostname
```

A `401` from `/api2/json/version` means the API is up and wants a token: that passes. A timeout
fails.

---

## Management-plane services

The substrate service VMs, and one check each.

| Service | Host | Check | Expected |
|---|---|---|---|
| Deevnet API | `dv02prv001v01`, 10.20.25.20 | `curl --cacert $CA https://api.mobile.deevnet.net/readyz` | `200` (recorded: the `deevnet_api` role asserts it) |
| | | `curl --cacert $CA https://api.mobile.deevnet.net/version` | the deployed tag |
| Terraform state store | `dv02obj001v01`, 10.20.25.23 | `curl --cacert $CA -I https://tfstate.mobile.deevnet.net/minio/health/live` | `200` |
| Tenant bucket store | `dv02obj001v01`, 10.20.25.23 | `curl --cacert $CA -I https://s3.mobile.deevnet.net/minio/health/live` | `200` |
| OpenBao | `dv02idn001v01`, 10.20.25.21 | `curl --cacert $CA https://dv02idn001v01.mobile.deevnet.net:8200/v1/sys/health` | `200`: initialized, unsealed, active |
| Tenant DNS (PowerDNS) | `dv02idn001v01`, 10.20.25.21 | `dig @10.20.25.21 tdemo.mobile.deevnet.net SOA` | an answer for each admitted tenant's zone |
| MQTT broker (VerneMQ) | `dv02msg001v01`, 10.20.35.20 | `openssl s_client -connect mqtt.mobile.deevnet.net:8883 -CAfile $CA </dev/null` | `Verify return code: 0` (recorded: [CHG-0022](/docs/changes/2026/0022-tenant-dev-network/)) |
| Log store (vmauth) | `dv02obs001v01`, 10.20.25.22 | `curl --cacert $CA -o /dev/null -w '%{http_code}\n' https://logs.mobile.deevnet.net/select/logsql/query` | `401`: vmauth is up and refuses a request with no token (recorded: [CHG-0018](/docs/changes/2026/0018-central-log-store/)) |
| Metrics store (through vmauth) | `dv02obs001v01`, 10.20.25.22 | `curl --cacert $CA -o /dev/null -w '%{http_code}\n' https://metrics.mobile.deevnet.net/api/v1/query` | `401`: the metrics route is there and refuses a request with no token |
| Metrics store (the cluster) | `dv02obs001v01`, 10.20.25.22 | `ssh a_autoprov@dv02obs001v01.mobile.deevnet.net 'for p in 8480 8481 8482; do curl -s 127.0.0.1:$p/health; echo; done'` | `OK` three times: vminsert, vmselect, vmstorage |
| Alertmanager | `dv02obs001v01`, 10.20.25.22 | `ssh a_autoprov@dv02obs001v01.mobile.deevnet.net curl -s 127.0.0.1:9093/-/healthy` | `OK` |
| Tenant alert notifications (ntfy) | `dv02obs001v01`, 10.20.25.22 | `curl --cacert $CA https://ntfy.mobile.deevnet.net/v1/health` | `{"healthy":true,...}` |
| Tenant rule evaluation (vmalert) | `dv02obs001v01`, 10.20.25.22 | `ssh a_autoprov@dv02obs001v01.mobile.deevnet.net systemctl is-active 'vmalert@*'` | `active` for each tenant with alert rules; nothing when no tenant has any |
| MQTT log bridge | `dv02msg001v01`, 10.20.35.20 | `ssh a_autoprov@dv02msg001v01.mobile.deevnet.net curl -s 127.0.0.1:9099/healthz` | `ok` |
| Grafana | `dv02obs001v01`, 10.20.25.22 | `curl --cacert $CA https://grafana.mobile.deevnet.net/api/health` | `200`, `"database": "ok"` (recorded: the `grafana` role checks it, [CHG-0024](/docs/changes/2026/0024-tenant-dashboards/)) |
| Tenant downloads | `dv02obs001v01`, 10.20.25.22 | `curl --cacert $CA -I https://downloads.mobile.deevnet.net/` | `200` |
| Omada controller | `dv02nms001v01`, 10.20.99.40 | `curl --cacert $CA -I https://omada.mobile.deevnet.net:8043/` | an answer (the login page, or a redirect to it) |
| Artifact server | Builder, 10.20.99.95 | `curl -I http://artifacts.mobile.deevnet.net/fedora/44/mirror/` | `200` |

Then **reconcile one tenant**. It exercises the backends a reconcile re-ensures (DNS and its
forwarding, the state store, the tenant network, the log store and Grafana) in one call, and a
failing backend is named in the response. Broker accounts, Wi-Fi keys and workloads are not part of a
reconcile:

```bash
# OPERATOR_TOKEN is vault_deevnet_api_token, in the deevnet_api group vault
curl --cacert $CA -X POST -H "Authorization: Bearer $OPERATOR_TOKEN" \
  https://api.mobile.deevnet.net/v1/tenants/tdemo/reconcile
```

The tenant ends `ready`, and every step succeeded. A `502` names the backend that is down
(recorded: [CHG-0020](/docs/changes/2026/0020-tenant-log-tokens/)).

### Tenant DNS

The table row above proves the server answers. To look further:

```bash
# through the resolver, which is what clients actually do
dig @10.20.99.1 tdemo.mobile.deevnet.net SOA

# the apex names the server, never a.misconfigured.dns.server.invalid
dig +short @10.20.25.21 tdemo.mobile.deevnet.net NS

# what the server actually holds (on dv02idn001v01)
sudo podman exec pdns-auth pdnsutil list-all-zones
sudo podman exec pdns-auth pdnsutil list-zone tdemo.mobile.deevnet.net
```

The namespace boundary is worth testing rather than assuming: an update signed with one tenant's key
and aimed at another tenant's zone must be REFUSED by the server.

---

## PXE infrastructure

Only while the Builder is serving PXE, in bootstrap mode
([Authority Transition](/docs/runbook/substrate/building-recovery/authority-transition/)). On the
Builder:

```bash
systemctl status tftp.socket
ls /srv/tftp/pxelinux.cfg/
```

---

## From the client segments

Run [Segment Check](/docs/runbook/substrate/network/segment-check/) from a laptop on each SSID. It
proves what the Builder can't: a lease in the right subnet, names answered by the segment's own
gateway, and that everything the zone policy denies is really dropped.

```bash
bash segment-check.sh DVNTM-TD     # tenant dev
bash segment-check.sh DVNTM-IOT    # IoT
```

Recorded results for comparison: `DVNTM-TD` 29/29 and `DVNTM-IOT` 15/15
([CHG-0024](/docs/changes/2026/0024-tenant-dashboards/), [CHG-0025](/docs/changes/2026/0025-tenant-downloads/)).

---

## Automated verification

Not built. One playbook that runs the checks above and produces a single pass/fail report is on the
[Extended Management Plane](/docs/roadmap/infrastructure/substrate/management-plane/) roadmap, under
Build Verification.
