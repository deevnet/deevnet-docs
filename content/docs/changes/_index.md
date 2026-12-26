---
title: "🔀 Change Records"
weight: 6
bookCollapseSection: true
aliases:
  - /docs/migrations/
---

# Change Records

One record per significant change to a site: what was changed and why, the end state it
aimed for, the procedure, how to undo it, and what actually happened.

The [runbook](/docs/runbook/) and these records hold different kinds of information. The
runbook is **maintained**: procedures and templates, kept current, and edited whenever
reality changes. A change record is **retained**: evidence of a change made on a given day.
It is written once and then left alone, apart from follow-ups closing. Incidents are kept
the same way, under [Incident Records](/docs/incidents/).

New records start from the [change record template](/docs/runbook/substrate/change-management/change-record-template/).
[Change Management](/docs/policies/change-management/) says when a change needs one.

---

## Records

| ID | Date | Change | Type | Site | Status |
|---|---|---|---|---|---|
| CHG-0131 | 2026-12-26 | [The API's VM Starts Without the Backup Drive](2026/0131-api-vm-starts-without-backup-drive/) | Configuration | mobile | In progress |
| CHG-0130 | 2026-12-24 | [The Slack Agent and the Session Broker on the Builder](2026/0130-slack-agent/) | Deployment | mobile | In progress |
| CHG-0129 | 2026-12-23 | [Tenant Guests Moved to dv02hyp004p01](2026/0129-tenant-guests-to-hyp004/) | Migration | mobile | Complete |
| CHG-0128 | 2026-12-22 | [Management Guests Moved to dv02hyp003p01](2026/0128-management-guests-to-hyp003/) | Migration | mobile | Complete |
| CHG-0127 | 2026-12-21 | [All Four Hypervisors Patched (Debian Point Updates, Kernel 7.0.14-35)](2026/0127-hypervisors-debian-point-kernel-7-0-14-35/) | Upgrade | mobile | Complete |
| CHG-0126 | 2026-12-21 | [Metrics Store, vmauth and vmalert Patched to v1.158.0](2026/0126-victoriametrics-1-158-0/) | Upgrade | mobile | Complete |
| CHG-0125 | 2026-12-20 | [OpenBao Patched to 2.7.4](2026/0125-openbao-2-7-4/) | Upgrade | mobile | Complete |
| CHG-0124 | 2026-12-18 | [The Core Router Prefers the GPS Time Server](2026/0124-router-prefers-gps-time-server/) | Configuration | mobile | Planned |
| CHG-0123 | 2026-12-15 | [The Core Router as the Site's Time Source](2026/0123-ntp-from-core-router/) | Configuration | mobile | Complete |
| CHG-0122 | 2026-12-13 | [Core Router Moved to the VNOPN F12](2026/0122-core-router-f12/) | Deployment · Migration | mobile | Planned |
| CHG-0121 | 2026-12-12 | [Gateway Ping and Controller Network Cleanup](2026/0121-gateway-ping-and-controller-cleanup/) | Configuration | mobile | Complete |
| CHG-0120 | 2026-12-12 | [Core Router Updated to OPNsense 26.7.11](2026/0120-core-router-26-7-11/) | Upgrade | mobile | Complete |
| CHG-0119 | 2026-12-12 | [Wireless AP Firmware 1.3.13](2026/0119-ap-firmware-1-3-13/) | Upgrade | mobile | Complete |
| CHG-0118 | 2026-12-12 | [Omada Controller Patched to 6.3.0.112](2026/0118-omada-controller-6-3-0-112/) | Upgrade | mobile | Complete |
| CHG-0117 | 2026-12-10 | [A Project Scaffold in the Setup Bundle](2026/0117-project-scaffold/) | Deployment | mobile | Planned |
| CHG-0116 | 2026-12-09 | [Setup Bundle v2, a Skeleton Project and Tools on the Card](2026/0116-setup-bundle-v2/) | Deployment | mobile | In Progress |
| CHG-0115 | 2026-12-09 | [Tenant Setup Bundle at Admission](2026/0115-tenant-setup-bundle/) | Deployment | mobile | Complete |
| CHG-0114 | 2026-12-06 | [Hardware Discovery Deployed, and Its First Run](2026/0114-hardware-discovery/) | Deployment | mobile | Complete |
| CHG-0113 | 2026-12-05 | [The Core Router Updated to OPNsense 26.7.10p2](2026/0113-core-router-26-7-10p2/) | Upgrade | mobile | Complete |
| CHG-0112 | 2026-12-05 | [Management and Tenant Hypervisors Patched (OpenSSL Security Fix, Point Updates)](2026/0112-hypervisors-openssl-point-updates/) | Upgrade | mobile | Complete |
| CHG-0111 | 2026-12-05 | [Test-Bench Hypervisors Brought to Proxmox VE 9.3.1](2026/0111-test-bench-proxmox-9-3/) | Upgrade | mobile | Complete |
| CHG-0110 | 2026-12-05 | [Two Hypervisors Built Hands-Free over PXE](2026/0110-hypervisors-hands-free/) | Deployment | mobile | Complete |
| CHG-0109 | 2026-12-02 | [nginx Moved off 1.29 to the 1.30 Stable Line](2026/0109-nginx-1-30/) | Upgrade | mobile | Complete |
| CHG-0108 | 2026-12-01 | [The Backup Restores the Database or the State Alone](2026/0108-restore-one-part/) | Configuration | mobile | Complete |
| CHG-0107 | 2026-12-01 | [A Concurrency Cap on Each Tenant's Ingest User](2026/0107-ingest-concurrency-cap/) | Configuration | mobile | Complete |
| CHG-0106 | 2026-12-01 | [Tenant Downloads Restaged on the Builder, and Guarded](2026/0106-tenant-downloads-guard/) | Configuration | mobile | Complete |
| CHG-0105 | 2026-11-30 | [Log Store Upgraded, VictoriaLogs v1.55.0 and vmauth v1.156.0](2026/0105-log-store-upgrade/) | Upgrade | mobile | Complete |
| CHG-0104 | 2026-11-29 | [OpenBao Upgraded to 2.7.3](2026/0104-openbao-2-7-3/) | Upgrade | mobile | Complete |
| CHG-0103 | 2026-11-28 | [The Upstream Watch](2026/0103-upstream-watch/) | Deployment | mobile | In Progress |
| CHG-0102 | 2026-11-28 | [The Site Link to Home](2026/0102-home-site-link/) | Configuration | mobile | Complete |
| CHG-0101 | 2026-11-27 | [The VM Hardware Profile Verified at Build and Watched](2026/0101-vm-profile-verified-and-watched/) | Configuration | mobile | Complete |
| CHG-0100 | 2026-11-27 | [The Tenant Workloads on the VM Hardware Profile](2026/0100-tenant-vms-vm-profile/) | Configuration | mobile | Complete |
| CHG-0099 | 2026-11-27 | [The Site's SSH Host Keys Recorded in Git](2026/0099-host-keys-in-git/) | Configuration | mobile | Complete |
| CHG-0098 | 2026-11-27 | [Every VM Builder Applies the VM Hardware Profile](2026/0098-vm-builders-apply-profile/) | Configuration | mobile | Complete |
| CHG-0097 | 2026-11-27 | [The Standby Builder on the VM Hardware Profile](2026/0097-standby-builder-vm-profile/) | Configuration | mobile | Complete |
| CHG-0096 | 2026-11-27 | [The Core Router Updated to OPNsense 26.7.10](2026/0096-core-router-26-7-10/) | Upgrade | mobile | Complete |
| CHG-0095 | 2026-11-27 | [Both Hypervisors Updated to Proxmox VE 9.3](2026/0095-hypervisors-proxmox-9-3/) | Upgrade | mobile | Complete |
| CHG-0094 | 2026-11-26 | [The Builder and Six Service VMs Patched Within Fedora 44](2026/0094-patch-builder-service-vms/) | Upgrade | mobile | Complete |
| CHG-0093 | 2026-11-26 | [Service VMs Moved Off the LSI Disk Controller](2026/0093-service-vms-virtio-scsi/) | Configuration | mobile | Complete |
| CHG-0092 | 2026-11-25 | [The Builder Repaved on Fedora 44](2026/0092-builder-repave-f44/) | Deployment | mobile | Complete |
| CHG-0091 | 2026-11-25 | [Temporary Builder Rebuilt on Fedora 44](2026/0091-temporary-builder-f44/) | Deployment | mobile | Complete |
| CHG-0090 | 2026-11-24 | [A Fresh Patch Scan on Demand](2026/0090-patch-refresh-on-demand/) | Deployment | mobile | Complete |
| CHG-0089 | 2026-11-24 | [Patch Tools for Claude](2026/0089-patch-tools-for-claude/) | Deployment | mobile | Complete |
| CHG-0088 | 2026-11-24 | [The Builder VMs Made Inactive](2026/0088-builder-vms-inactive/) | Decommission | mobile | Complete |
| CHG-0087 | 2026-11-24 | [The Update Scoreboard](2026/0087-update-scoreboard/) | Configuration | mobile | Complete |
| CHG-0086 | 2026-11-24 | [The Health Watcher](2026/0086-health-watcher/) | Deployment | mobile | Complete |
| CHG-0085 | 2026-11-24 | [The Egress Agent Says What the API Answered](2026/0085-egress-agent-says-what-api-answered/) | Configuration | mobile | Complete |
| CHG-0084 | 2026-11-23 | [The API's Egress List Without OpenBao](2026/0084-api-egress-without-openbao/) | Upgrade | mobile | Complete |
| CHG-0083 | 2026-11-23 | [A First Patch Pass, Small and Careful](2026/0083-patch-pilot/) | Upgrade | mobile | Complete |
| CHG-0082 | 2026-11-23 | [The Update Watcher](2026/0082-update-watcher/) | Deployment | mobile | Complete |
| CHG-0081 | 2026-11-22 | [The Core Router Updated to OPNsense 26.7.9_3](2026/0081-core-router-26-7-9/) | Upgrade | mobile | Complete |
| CHG-0080 | 2026-11-22 | [The Tenant Hypervisor Brought Up to Proxmox VE 9.2.32](2026/0080-hyp002-proxmox-9-2-32/) | Upgrade | mobile | Complete |
| CHG-0079 | 2026-11-21 | [The Hypervisors' Notifications From Inventory](2026/0079-proxmox-notifications/) | Configuration | mobile | Complete |
| CHG-0078 | 2026-11-19 | [The Take-Home Tool Renamed tenant2backend](2026/0078-take-home-tenant2backend/) | Deployment | mobile | Complete |
| CHG-0077 | 2026-11-18 | [A Take-Home Image for UTM on Apple Silicon](2026/0077-take-home-utm/) | Deployment | mobile | Complete |
| CHG-0076 | 2026-11-18 | [Take-Home Images for VirtualBox and Hyper-V](2026/0076-take-home-virtualbox-hyper-v/) | Deployment | mobile | Complete |
| CHG-0075 | 2026-11-17 | [A Take-Home Installer ISO](2026/0075-take-home-installer-iso/) | Deployment | mobile | Complete |
| CHG-0074 | 2026-11-17 | [A Take-Home Virtual Machine Image](2026/0074-take-home-vm-image/) | Deployment | mobile | Complete |
| CHG-0073 | 2026-11-15 | [Buckets on the Take-Home Pi](2026/0073-pi-buckets/) | Deployment | mobile | Complete |
| CHG-0072 | 2026-11-15 | [Metrics and Alerting on the Take-Home Pi](2026/0072-pi-metrics-and-alerting/) | Deployment | mobile | Complete |
| CHG-0071 | 2026-11-14 | [Tenant Alerting](2026/0071-tenant-alerting/) | Deployment | mobile | Complete |
| CHG-0070 | 2026-11-14 | [Tenant Metrics Store](2026/0070-tenant-metrics-store/) | Deployment | mobile | Complete |
| CHG-0069 | 2026-11-14 | [Tenant Buckets](2026/0069-tenant-buckets/) | Deployment | mobile | Complete |
| CHG-0068 | 2026-11-14 | [The Object Store Moves to a VM of Its Own, on Silo](2026/0068-object-store-vm/) | Deployment · Migration | mobile | Complete |
| CHG-0067 | 2026-11-14 | [Tenant Secrets in Their Own OpenBao Namespace](2026/0067-tenant-secrets/) | Deployment · Configuration | mobile | Complete |
| CHG-0066 | 2026-11-22 | [The Management Hypervisor Moves to Proxmox VE 9](2026/0066-hyp001-proxmox-9/) | Upgrade | mobile | Complete |
| CHG-0065 | 2026-11-12 | [Removing a Tenant Leaves Nothing Behind](2026/0065-tenant-removal-leftovers/) | Deployment | mobile | Complete |
| CHG-0064 | 2026-11-12 | [The Inventory Vault Under a New Password](2026/0064-vault-rekey/) | Configuration | mobile | Complete |
| CHG-0063 | 2026-11-12 | [The Core Router's Untagged LAN Loses Its Flat-Network Address](2026/0063-retire-flat-lan-address/) | Decommission | mobile | Complete |
| CHG-0062 | 2026-11-11 | [Router and Wi-Fi Controller Backed Up After Every Change](2026/0062-device-backups-after-change/) | Deployment · Configuration | mobile | Complete |
| CHG-0061 | 2026-11-11 | [The Core Router Restored From Its Vaulted Backup](2026/0061-core-router-restore-rehearsal/) | Configuration | mobile | Complete |
| CHG-0060 | 2026-11-09 | [An Operator Reissue of a Tenant's State Secret](2026/0060-state-secret-reissue/) | Deployment | mobile | Complete |
| CHG-0059 | 2026-11-07 | [The Secret Store Refuses Reserved Names](2026/0059-cel-signing-role/) | Configuration · Deployment | mobile | Complete |
| CHG-0058 | 2026-11-04 | [Windows Tenant Laptops](2026/0058-windows-tenant-laptops/) | Deployment · Configuration | mobile | Complete |
| CHG-0057 | Unscheduled | [Build the Home Site](2026/0057-build-the-home-site/) | Deployment · Configuration | home | Planned |
| CHG-0056 | 2026-10-25 | [A Deevnet Pi by Default, With a Starter PKI Kit](2026/0056-kit-deevnet-or-own-pki/) | Deployment | mobile | Complete |
| CHG-0055 | 2026-11-01 | [Existing Tenants Reissued Under Site-Less Names](2026/0055-reissue-tenants-site-less/) | Configuration · Migration | mobile | Complete |
| CHG-0054 | 2026-10-25 | [Tenant Names Without a Site](2026/0054-site-less-tenant-names/) | Deployment · Configuration | mobile | Complete |
| CHG-0053 | 2026-11-08 | [OpenBao Sealed by Shamir Shares](2026/0053-openbao-shamir-seal/) | Configuration | mobile | Complete |
| CHG-0052 | 2026-10-25 | [A Sealed OpenBao Is Unavailable, Not a Lost Secret](2026/0052-sealed-openbao-is-unavailable/) | Deployment | mobile | Complete |
| CHG-0051 | 2026-10-18 | [The Take-Home Image on deevnet-kit 0.12.0](2026/0051-pi-backend-on-kit-0-12/) | Deployment | mobile | Complete |
| CHG-0050 | 2026-10-18 | [Extra Names on a Pi's Certificate (deevnet-kit 0.12.0)](2026/0050-kit-extra-names/) | Deployment | mobile | Complete |
| CHG-0049 | 2026-10-18 | [The Take-Home Image on deevnet-kit v0.11.0](2026/0049-pi-backend-on-kit-0-11/) | Deployment | mobile | Complete |
| CHG-0048 | 2026-10-18 | [A Switch Port for dv02rpi003p01](2026/0048-rpi003-switch-port/) | Configuration | mobile | Complete |
| CHG-0047 | 2026-10-11 | [Server Certificates for Tenants' Services](2026/0047-tenant-service-certificates/) | Deployment · Configuration | mobile | Complete |
| CHG-0046 | 2026-10-10 | [Tenant-Facing Services on 443](2026/0046-service-proxy/) | Deployment · Configuration | mobile | Complete |
| CHG-0045 | 2026-10-10 | [A Service Name for Grafana](2026/0045-grafana-service-name/) | Configuration | mobile | Complete |
| CHG-0044 | 2026-10-06 | [Fixed Addresses for Tenants' Devices](2026/0044-tenant-device-addresses/) | Deployment · Configuration · Migration | mobile | Complete |
| CHG-0043 | Unscheduled | [A Local Package Mirror](2026/0043-local-package-mirror/) | Deployment · Configuration | mobile | Planned |
| CHG-0042 | 2026-11-20 | [Two Undeclared VMs Moved Off the Management Hypervisor](2026/0042-rehome-stray-vms/) | Migration | mobile | Complete |
| CHG-0041 | Unscheduled | [The Artifact Server Over HTTPS](2026/0041-artifact-server-https/) | Configuration | mobile | Planned |
| CHG-0040 | Unscheduled | [Device Secrets in Tenant Code](2026/0040-device-secrets-in-tenant-code/) | Deployment · Migration | mobile | Planned |
| CHG-0039 | 2026-10-07 | [Backup to an Attached USB Drive](2026/0039-backup-to-an-attached-ssd/) | Deployment | mobile | In Progress |
| CHG-0038 | Unscheduled | [The Reconcile Restores Everything](2026/0038-reconcile-restores-everything/) | Deployment · Configuration | mobile | Planned |
| CHG-0037 | 2026-11-08 | [Substrate Builds Off OpenBao](2026/0037-builds-off-openbao/) | Configuration | mobile | Complete |
| CHG-0036 | 2026-10-25 | [OpenBao's Keys From the Vault](2026/0036-openbao-keys-from-the-vault/) | Configuration | mobile | Complete |
| CHG-0035 | 2026-10-06 | [Previously Exposed Credentials Checked and Rotated](2026/0035-exposed-credentials/) | Configuration | mobile | Complete |
| CHG-0034 | Unscheduled | [Device Certificates Through the Deevnet API](2026/0034-device-certificates/) | Deployment · Configuration | mobile | Planned |
| CHG-0033 | 2026-10-03 | [The Deevnet PKI](2026/0033-deevnet-pki/) | Configuration | mobile | Complete |
| CHG-0032 | 2026-10-02 | [The Appliances on Site Certificates](2026/0032-appliance-certificates/) | Configuration | mobile | Complete |
| CHG-0031 | 2026-10-02 | [The Site Root and Its Intermediate](2026/0031-site-root-ca/) | Configuration | mobile | Superseded |
| CHG-0030 | 2026-09-27 | [The State Store Over TLS](2026/0030-state-store-tls/) | Configuration | mobile | Complete |
| CHG-0029 | 2026-09-27 | [One Key per Tenant on DVNTM-TD](2026/0029-tenant-developer-network-keys/) | Configuration | mobile | Complete |
| CHG-0028 | 2026-09-27 | [Tenants Log In to Their Own Workloads](2026/0028-tenant-workload-login/) | Deployment | mobile | Complete |
| CHG-0027 | 2026-09-25 | [A Switch Port for dv02rpi004p01](2026/0027-rpi004-switch-port/) | Configuration | mobile | Complete |
| CHG-0026 | 2026-09-25 | [Build Secrets Off the Disk](2026/0026-build-secrets/) | Configuration | mobile | Complete |
| CHG-0025 | 2026-09-24 | [Tenant Downloads](2026/0025-tenant-downloads/) | Deployment · Configuration | mobile | Complete |
| CHG-0024 | 2026-09-24 | [Tenant Dashboards](2026/0024-tenant-dashboards/) | Deployment · Configuration | mobile | Complete |
| CHG-0023 | 2026-09-23 | [Internet Means Internet](2026/0023-internet-means-internet/) | Configuration | mobile | Complete |
| CHG-0022 | 2026-09-23 | [The Tenant Dev Network](2026/0022-tenant-dev-network/) | Configuration | mobile | Complete |
| CHG-0021 | 2026-09-22 | [The MQTT Log Bridge](2026/0021-mqtt-log-bridge/) | Deployment | mobile | Complete |
| CHG-0020 | 2026-09-22 | [The API Issues Tenant Log Tokens](2026/0020-tenant-log-tokens/) | Deployment · Configuration | mobile | Complete |
| CHG-0019 | 2026-09-22 | [Strip the Log Store to Tenant Scope](2026/0019-log-store-tenant-scope/) | Configuration · Decommission | mobile | Complete |
| CHG-0018 | 2026-09-21 | [The Central Log Store](2026/0018-central-log-store/) | Deployment · Configuration | mobile | Complete |
| CHG-0017 | 2026-09-20 | [Retire Mosquitto](2026/0017-retire-mosquitto/) | Configuration · Cleanup | mobile | Complete |
| CHG-0016 | 2026-09-20 | [The API Writes Broker Accounts](2026/0016-broker-accounts/) | Deployment · Configuration | mobile | Complete |
| CHG-0015 | 2026-09-20 | [The VerneMQ Broker](2026/0015-vernemq-broker/) | Deployment | mobile | Complete |
| CHG-0014 | 2026-09-20 | [The Tenant Device Registry](2026/0014-tenant-device-registry/) | Deployment | mobile | Complete |
| CHG-0013 | 2026-09-18 | [Tenant Wi-Fi PPSK Keys](2026/0013-tenant-wifi-ppsk-keys/) | Deployment | mobile | Complete |
| CHG-0012 | 2026-09-18 | [Operator Access to Tenant Workloads](2026/0012-operator-access-to-tenants/) | Configuration | mobile | Complete |
| CHG-0011 | 2026-09-17 | [Tenant Workloads Get a Resolver](2026/0011-tenant-workload-resolver/) | Configuration · Deployment | mobile | Complete |
| CHG-0010 | 2026-09-17 | [Deploy the Deevnet API and Cut Tenants Over](2026/0010-tenant-api-cutover/) | Build-out and migration | mobile | Complete |
| CHG-0009 | 2026-12-12 | [Access Switch Omada Adoption](2026/0009-access-switch-adoption/) | Migration | mobile | Abandoned |
| CHG-0008 | 2026-09-15 | [Management Domain VMs, First Build](2026/0008-domain-vms-build-out/) | Deployment · Decommission | mobile | Complete |
| CHG-0007 | 2026-09-19 | [Core Router Zone Policy, First Application](2026/0007-core-router-zone-policy/) | Configuration | mobile | Complete |
| CHG-0006 | 2026-09-16 | [Access Switch Firmware Upgrade](2026/0006-access-switch-firmware-upgrade/) | Upgrade | mobile | Complete |
| CHG-0005 | 2026-09-15 | [Wireless AP Firmware and Omada Adoption](2026/0005-wireless-ap-firmware-and-adoption/) | Migration | mobile | Complete |
| CHG-0004 | 2026-09-10 | [Omada Controller Upgrade](2026/0004-omada-controller-upgrade/) | Upgrade | mobile | Complete |
| CHG-0003 | 2026-09-05 | [Host Rename (ADR-0008)](2026/0003-host-rename/) | Migration | mobile | Complete |
| CHG-0002 | 2026-03-26 | [Authority Transition Rework](2026/0002-authority-transition-rework/) | Configuration | mobile | Complete |
| CHG-0001 | 2026-03-21 | [Flat Network → VLANs](2026/0001-flat-network-to-vlans/) | Migration | mobile | Complete |

Records are numbered `CHG-NNNN` in the order they are opened, like
[ADRs](/docs/architecture/decisions/): the number is global, never reused, and is how a record
is cited. They are grouped by year, and each carries the date execution started.

## Retrospective records

Changes made before this section existed are written up **retrospectively**. Each one is
rebuilt from the plan that drove the change, the automation logs, and git history, and says
so at the top. A retrospective record reshapes what was captured at the time. Where the
original material is silent, the record says so rather than filling the gap.
