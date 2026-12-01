---
title: "Broker"
weight: 9
---

# Broker

Fills the [device messaging](/docs/architecture/substrate/control-plane/#device-messaging) role: the
MQTT broker tenant devices and workloads publish to, each account confined to its tenant's topics. It
is **VerneMQ**, authenticating from a PostgreSQL database of its own, on the messaging VM
`dv02msg001v01` on IoT Backend
([ADR-0012](/docs/architecture/decisions/tenant-model/0012-iot-platform-api/) §8 and §10, built by
[CHG-0015](/docs/changes/2026/0015-vernemq-broker/)).

---

## What runs where

| | |
|---|---|
| **Broker** | VerneMQ, container `vernemq`, on `0.0.0.0:8883`, TLS only; there is no plaintext listener |
| **Auth database** | PostgreSQL, container `vernemq-db`, published on `127.0.0.1` only |
| **Account writer** | `deevnet-broker-account`, a program from the Deevnet API repository, run by the API over a forced SSH command |
| **Names** | `dv02msg001v01.<site>` and `mqtt.<site>`, both on its certificate from the Substrate CA; devices are flashed with `mqtt.<site>` |
| **Data** | `/srv/vernemq`, on the VM's OS disk |
| **Also on the VM** | The [log bridge](/docs/platforms/deevnet-software/log-bridge/) |
| **Provisioned by** | `deevnet.mgmt`, role `vernemq`; host group `mqtt_brokers` |
| **Versions** | [Software Catalog → Substrate Service VMs](/docs/platforms/software-catalog/#substrate-service-vms) |

**The image is built from source by `deevnet-container-image-factory`.** From 2.2.0, VerneMQ's binary
packages and Docker images are under the VerneMQ EULA, while the source is Apache-2.0.

## Accounts and topics

**The Deevnet API is never in a device's path.** It writes accounts into the auth database when a
tenant applies; the broker authenticates each connection from that database. An API outage stops
provisioning, never devices.

**Every account's topics are confined to its tenant's prefix, `<tenant>/…`.** The API writes each
account's publish and subscribe lists itself and refuses any pattern outside the prefix. A device
account needs trust class `iot`; a workload account has no device.

**Passwords are checked in PostgreSQL, not in the broker.** The API sends a bcrypt hash and the
database stores it; at each connect the broker asks PostgreSQL to compare with pgcrypto's `crypt()`,
so the broker does not spend a core on bcrypt. No plaintext password reaches this host.

| Database role | May |
|---|---|
| `vernemq` | Read the accounts table: the broker's own credential, so a compromised broker cannot grant itself anything |
| `deevnet_api` | Write accounts, used only by the account writer on this host |
| `postgres` | Create the schema and the two roles above |

**Nothing off the VM can reach the auth database.** It is published on loopback, so there is no
address to filter. A port on the segment address was tried and withdrawn: a firewalld rule does not
filter a published Podman port ([CHG-0016](/docs/changes/2026/0016-broker-accounts/)).

**The account writer is usable only by the API's key, from the provisioning VM's address.** Nothing is
installed until that key is declared in the inventory (`vernemq_writer_public_key`). SSH to the VM
is allowed only from the Management and Trusted segments and the provisioning VM.

## The log bridge's account

**One account is the substrate's, not a tenant's: `substrate-log-bridge`.** It subscribes to
`+/log/#`, every tenant's log level and nothing else, publishes nothing, and is pinned to the client
ID `deevnet-log-bridge`. The role makes it from `vault_vernemq_bridge_password`; the API's writer
refuses it, because it lies under no tenant's prefix
([ADR-0027](/docs/architecture/decisions/platform-services/0027-tenant-log-store/) §4).

## How it is rebuilt

**The broker's accounts are not backed up on this VM, and a rebuild does not bring them back yet.**
The Deevnet API's registry holds each account's hash and topics; a
[reconcile](/docs/runbook/substrate/recovery/) is planned to write them back
([CHG-0038](/docs/changes/2026/0038-reconcile-restores-everything/), Planned). A rebuilt VM has a new
host key, which the API pins: redeploy the API after it.
