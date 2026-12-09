---
title: "Tenant Operations"
weight: 3
bookCollapseSection: true
aliases:
  - /docs/runbook/building-recovery/build-tenants/
  - /docs/runbook/substrate/building-recovery/build-tenants/
---

# Tenant Operations

**Bring a microcontroller; Deevnet supplies the network, the Wi-Fi and the services to talk to,
so you can go from idea to working prototype in one sitting.** You set up your tenant in a little
Terraform. When you're ready, you can [take your whole tenant home](take-it-home/): flash your
tenant services onto a microSD card or a USB stick, boot them on a Pi or a server of your own, and
copy your app over. Your devices keep talking to it unchanged.

Picture the mobile kit set up at a meetup of a local microcontroller and edge-compute group
([CARPE](https://carpe-tech.org/), for example), with a Pico W or an ESP32 on your bench. Your
device should do what it's good at and hand the heavier work to an app of your own. Deevnet gives
you the pieces for that: Wi-Fi for the device, a TLS-secured MQTT account that only reaches your
own topics, a VM for your app, and logs and dashboards to watch it all. You spend your time on the
device and the app, not on wiring them together and keeping that wiring running. This section takes
you from "I have an idea" to that.

---

## What a tenant is

A **tenant** is your own isolated slice of the platform, declared in your own Terraform and created
through the Deevnet API. It gets its own network, its own DNS zone, its own Wi-Fi key for devices,
its own MQTT topic space and its own log partitions. Other tenants cannot reach any of it, and you
cannot reach theirs.

You hold **one credential**: a Deevnet API token. You never touch the hypervisor, the router, the
switch or anyone's vault — you declare resources with the `deevnet/deevnet` provider and the
substrate builds them. Everything you get is rebuilt from your repository and your Terraform state,
so the repository *is* the tenant.

The design behind this is in [Tenant architecture](/docs/architecture/tenant/); you do not need to
read it to use this guide.

---

## The service catalog

| Service | What you get | Status |
|---|---|---|
| [Network & workloads](services/network-and-workloads/) | A private `/24`, an anycast gateway, outbound internet, and Fedora VMs | {{< status-badge "active" "Available" >}} |
| [DNS](services/dns/) | `<tenant>.mobile.deevnet.net` and its reverse zone, written by you | {{< status-badge "active" "Available" >}} |
| [Wi-Fi keys](services/wifi-keys/) | A per-tenant key on the IoT SSID, landing your devices on the IoT network | {{< status-badge "active" "Available" >}} |
| [Devices & MQTT](services/devices-and-mqtt/) | A device registry, TLS MQTT accounts confined to your own topics, and a fixed address for a device that needs one | {{< status-badge "active" "Available" >}} |
| [Service certificates](services/certificates/) | TLS certificates for your workloads' services, issued by the site | {{< status-badge "active" "Available" >}} |
| [Logs](services/logs/) | Your own log partitions: workload logs, and device logs arriving over MQTT | {{< status-badge "active" "Available" >}} |
| [Metrics](services/metrics/) | A Prometheus-compatible store of your own, pushed and read with your log tokens | {{< status-badge "active" "Available" >}} |
| [Alerting](services/alerting/) | Your own rules over your metrics and logs, sent to your phone on site | {{< status-badge "active" "Available" >}} |
| [Dashboards](services/dashboards/) | A Grafana organization of your own with your logs wired in; dashboards as code | {{< status-badge "active" "Available" >}} |
| [State store](services/state-store/) | An S3 backend for your Terraform state | {{< status-badge "active" "Available" >}} |
| [Runtime secrets](services/secrets/) | An OpenBao namespace of your own, read by each workload under its own login | {{< status-badge "active" "Available" >}} |
| [Object storage](services/object-storage/) | S3 buckets with a quota you declare, keys that reach one bucket each, and optional keyless reads on the site | {{< status-badge "active" "Available" >}} |

---

## Reading path

1. **Getting started** — [Before you start](getting-started/before-you-start/) →
   [Admission](getting-started/admission/) → [First apply](getting-started/first-apply/)
2. **[Walkthrough: a Pico W or ESP32 talking to a backend](walkthrough-mqtt-device/)** — the whole
   thing end to end, in one Terraform file and two short firmware sketches
3. **[Deploy your app to a workload](deploy-your-app/)** — your code from your computer onto your
   own VM, as a container over SSH
4. **Services** — one page per service, when you need the details
5. **[Recovery](recovery/)** — when your tenant, or the site under it, loses something
6. **[Connect device to Wi-Fi](connect-a-device/)** — your tenant's Wi-Fi key onto a Pico W, an
   ESP32 or a borrowed kit
7. **[Take your tenant home](take-it-home/)** — your app and the services it uses move onto a
   Raspberry Pi, a virtual machine or a computer of your own, and your devices keep talking to it
   with the same topics and tokens, with no Deevnet behind it
8. **[Pi Lab](pi-lab/)** — the site's own bank of Pis, when your project needs a Pi at the site
   rather than a VM. Not a Pi of your own
9. **[Troubleshooting](troubleshooting/)** — when something doesn't work

The operator's side of all this — admitting your name — is
[Tenant Admission](/docs/runbook/substrate/tenant-admission/).
